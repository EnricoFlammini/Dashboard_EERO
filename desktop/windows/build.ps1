<#
.SYNOPSIS
  Builds the eero Dashboard Windows app and its installer on your own PC, and can sign them with your own certificate.

.DESCRIPTION
  Does what the "Desktop" workflow does on GitHub, in one go:
    1. a Python 3.12 environment (.venv) with the dependencies,
    2. the app (PyInstaller) into dist\eeroDashboard,
    3. signing of the app's programs, if you give a certificate,
    4. the app's own check (--self-test: backend, page in WebView2, tray icon),
    5. the installer (Inno Setup 6) as dist\eeroDashboard-Setup-<version>.exe,
    6. signing of the installer.

  Needs: Windows 10 or 11, Python 3.12 (the "py" launcher), Inno Setup 6, and for signing the Windows SDK (signtool.exe).

  Signing: Windows Smart App Control only accepts certificates from trusted providers (a certificate authority that
  Microsoft trusts). A self-signed certificate is NOT enough on those PCs, and an unsigned app does not start there.
  On a PC without Smart App Control, an app you built yourself does not show the download warning (SmartScreen) anyway.

.EXAMPLE
  .\desktop\windows\build.ps1
  Builds an unsigned app and installer.

.EXAMPLE
  .\desktop\windows\build.ps1 -CertificateThumbprint 0123456789ABCDEF0123456789ABCDEF01234567
  Signs with a code-signing certificate from your certificate store.

.EXAMPLE
  .\desktop\windows\build.ps1 -PfxPath C:\keys\mycert.pfx -PfxPassword (Read-Host -AsSecureString 'Password')
  Signs with a certificate file. The password is never written to the console or to a file.
#>
[CmdletBinding()]
param(
  # A code-signing certificate in your certificate store (Current User or Local Machine), by its thumbprint.
  [string]$CertificateThumbprint,
  # Or a certificate file (.pfx) and, if it has one, its password.
  [string]$PfxPath,
  [securestring]$PfxPassword,
  # The time stamp keeps the signature valid after the certificate expires. '' = no time stamp (for tests).
  [string]$TimestampUrl = 'http://timestamp.digicert.com',
  # Use this Python instead of creating .venv (it must already have the dependencies; CI does this).
  [string]$PythonExe,
  # Skip steps: the dependencies, the app's own check, the installer.
  [switch]$SkipDependencies,
  [switch]$SkipSelfTest,
  [switch]$SkipInstaller
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $root
$signing = [bool]($CertificateThumbprint -or $PfxPath)
if ($CertificateThumbprint -and $PfxPath) { throw 'Give either -CertificateThumbprint or -PfxPath, not both.' }

function Step([string]$text) { Write-Host "`n==> $text" -ForegroundColor Cyan }

function Find-SignTool {
  $found = Get-Command signtool.exe -ErrorAction SilentlyContinue
  if ($found) { return $found.Source }
  $kits = Join-Path ${env:ProgramFiles(x86)} 'Windows Kits\10\bin'
  $candidates = Get-ChildItem $kits -Recurse -Filter signtool.exe -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -match '\\x64\\' } | Sort-Object FullName -Descending
  if ($candidates) { return $candidates[0].FullName }
  throw 'signtool.exe not found. Install the Windows SDK (the "Windows SDK Signing Tools for Desktop Apps" part is enough).'
}

# signtool only takes the password as an argument, so other programs of your own account can see it for the moment
# signtool runs. It is never printed, logged or saved by this script. A certificate in the store needs no password.
function Sign-File([string[]]$paths) {
  $arguments = @('sign', '/fd', 'SHA256')
  if ($TimestampUrl) { $arguments += @('/tr', $TimestampUrl, '/td', 'SHA256') }
  if ($PfxPath) { $arguments += @('/f', $PfxPath) } else { $arguments += @('/sha1', $CertificateThumbprint) }
  if ($PfxPath -and $PfxPassword) {
    $plain = [System.Net.NetworkCredential]::new('', $PfxPassword).Password
    $arguments += @('/p', $plain)
  }
  $arguments += $paths
  & $script:signtool @arguments | Out-Null
  if ($LASTEXITCODE -ne 0) { throw "Signing failed for: $($paths -join ', ')" }
}

function Sign-Tree([string]$folder) {
  # Smart App Control looks at every program Windows loads, not only the .exe: sign what is not signed yet.
  $files = Get-ChildItem $folder -Recurse -Include *.exe, *.dll, *.pyd | Where-Object {
    (Get-AuthenticodeSignature $_.FullName).Status -eq 'NotSigned' }
  Write-Host "Signing $(@($files).Count) files..."
  # signtool takes many files at once: batches keep the command line short and the run fast.
  $names = @($files | ForEach-Object { $_.FullName })
  for ($i = 0; $i -lt $names.Count; $i += 40) { Sign-File $names[$i..([Math]::Min($i + 39, $names.Count - 1))] }
}

if ($signing) { $script:signtool = Find-SignTool; Write-Host "Signing with $script:signtool" }
else { Write-Host 'No certificate given: the app and installer will be unsigned (fine for your own PC unless Smart App Control is on).' }

# 1. Python environment
$python = if ($PythonExe) { $PythonExe } else { Join-Path $root '.venv\Scripts\python.exe' }
if (-not $SkipDependencies) {
  Step 'Python environment and dependencies'
  if (-not $PythonExe -and -not (Test-Path $python)) { & py -3.12 -m venv .venv; if ($LASTEXITCODE) { throw 'Python 3.12 not found (the "py" launcher).' } }
  & $python -m pip install --quiet -r requirements.txt -r desktop\windows\requirements.txt
  if ($LASTEXITCODE) { throw 'Installing the dependencies failed.' }
}
if (-not (Test-Path $python)) { throw 'No .venv yet: run once without -SkipDependencies.' }

# 2. The app
Step 'Building the app (PyInstaller)'
& $python -m PyInstaller --noconfirm desktop\windows\eero-dashboard.spec
if ($LASTEXITCODE) { throw 'PyInstaller failed.' }
$app = Join-Path $root 'dist\eeroDashboard\eeroDashboard.exe'
if (-not (Test-Path $app)) { throw "The build did not produce $app" }

# 3. Sign the app
if ($signing) { Step 'Signing the app'; Sign-Tree (Join-Path $root 'dist\eeroDashboard') }

# 4. The app checks itself
if (-not $SkipSelfTest) {
  Step 'Checking the built app (backend, page, tray icon)'
  $data = Join-Path ([IO.Path]::GetTempPath()) ('eero-build-check-' + [guid]::NewGuid())
  $report = Join-Path $data 'report.json'
  New-Item -ItemType Directory $data | Out-Null
  $env:DATA_DIR = $data; $env:DEMO_MODE = 'true'
  try {
    $process = Start-Process $app -ArgumentList '--self-test', $report -PassThru
    if (-not $process.WaitForExit(180000)) { $process.Kill(); throw 'The app did not finish its check.' }
    if (-not (Test-Path $report)) { throw 'The app wrote no report.' }
    Get-Content $report
    if (-not (Get-Content $report -Raw | ConvertFrom-Json).ok) { throw 'The app''s own check failed.' }
  } finally {
    Remove-Item Env:\DATA_DIR, Env:\DEMO_MODE -ErrorAction SilentlyContinue
    Remove-Item $data -Recurse -Force -ErrorAction SilentlyContinue
  }
}

# 5. The installer
if (-not $SkipInstaller) {
  Step 'Building the installer (Inno Setup)'
  $iscc = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
  if (-not (Test-Path $iscc)) { throw 'Inno Setup 6 not found. Install it from https://jrsoftware.org/isdl.php' }
  $version = & $python -c 'import app; print(app.__version__)'
  & $iscc "/DAppVersion=$version" desktop\windows\installer.iss
  if ($LASTEXITCODE) { throw 'Inno Setup failed.' }
  $setup = Get-Item (Join-Path $root "dist\eeroDashboard-Setup-$version.exe")
  # 6. Sign the installer
  if ($signing) { Step 'Signing the installer'; Sign-File $setup.FullName }
  Step 'Done'
  Write-Host "Installer: $($setup.FullName)"
  Write-Host "SHA-256:   $((Get-FileHash $setup.FullName -Algorithm SHA256).Hash)"
} else {
  Step 'Done'
  Write-Host "App: $app"
}
if ($signing) { Write-Host 'Signed. Smart App Control accepts it only if the certificate comes from a trusted provider.' }

//
//  BackendCommand.swift
//  DesktopCore · Dashboard_EERO
//
//  Works out how to start the backend: override, bundled binary, or a source checkout.
//

import Foundation

/// What to execute to start the dashboard backend.
public struct BackendCommand: Equatable, Sendable {
    /// The binary to run: the bundled backend, an override, or a Python interpreter.
    public var executable: URL
    /// Launcher arguments; always ends with ``launcherFlags``.
    public var arguments: [String]
    /// The checkout root for source runs, so relative paths in the backend resolve; `nil` otherwise.
    public var workingDirectory: URL?

    /// Why no backend could be found.
    public enum Failure: Error, LocalizedError, Equatable {
        case notFound

        public var errorDescription: String? {
            "Could not find the dashboard backend. Set EERO_BACKEND_EXECUTABLE, or run from a checkout with a .venv."
        }
    }

    public init(executable: URL, arguments: [String], workingDirectory: URL?) {
        self.executable = executable
        self.arguments = arguments
        self.workingDirectory = workingDirectory
    }

    /// Always asks the launcher to exit when our stdin closes, so a crashed shell leaves no orphan.
    static let launcherFlags = ["--exit-on-stdin-close"]

    /// Resolves the command, in order: `EERO_BACKEND_EXECUTABLE`, the binary bundled in the app,
    /// then `desktop/backend/launcher.py` of a source checkout run with its `.venv` Python.
    public static func resolve(
        environment: [String: String],
        bundleResourceURL: URL?,
        executablePath: String,
        fileManager: FileManager = .default
    ) throws -> BackendCommand {
        if let override = environment["EERO_BACKEND_EXECUTABLE"], !override.isEmpty {
            return BackendCommand(executable: URL(fileURLWithPath: override), arguments: launcherFlags, workingDirectory: nil)
        }

        if let resources = bundleResourceURL {
            let bundled = resources.appendingPathComponent("backend/eero-dashboard")
            if fileManager.isExecutableFile(atPath: bundled.path) {
                return BackendCommand(executable: bundled, arguments: launcherFlags, workingDirectory: nil)
            }
        }

        // A dev build (scripts/dev.sh install) records its checkout and Python, because it has no bundled backend yet.
        if let resources = bundleResourceURL, let dev = devBackend(in: resources, fileManager: fileManager) {
            return dev
        }

        guard let root = repositoryRoot(environment: environment, executablePath: executablePath, fileManager: fileManager) else {
            throw Failure.notFound
        }
        let venvPython = root.appendingPathComponent(".venv/bin/python")
        let python =
            environment["EERO_PYTHON"].flatMap { $0.isEmpty ? nil : URL(fileURLWithPath: $0) }
            ?? (fileManager.isExecutableFile(atPath: venvPython.path) ? venvPython : URL(fileURLWithPath: "/usr/bin/python3"))
        let launcher = root.appendingPathComponent("desktop/backend/launcher.py").path
        return BackendCommand(executable: python, arguments: [launcher] + launcherFlags, workingDirectory: root)
    }

    /// Reads `Resources/dev-backend.txt`: line 1 is the checkout, line 2 the Python to run it with.
    static func devBackend(in resources: URL, fileManager: FileManager) -> BackendCommand? {
        guard let text = try? String(contentsOf: resources.appendingPathComponent("dev-backend.txt"), encoding: .utf8) else {
            return nil
        }
        let lines = text.split(whereSeparator: \.isNewline).map { String($0).trimmingCharacters(in: .whitespaces) }
        guard lines.count >= 2,
            fileManager.isExecutableFile(atPath: lines[1]),
            fileManager.fileExists(atPath: lines[0] + "/desktop/backend/launcher.py")
        else { return nil }
        let root = URL(fileURLWithPath: lines[0])
        let launcher = root.appendingPathComponent("desktop/backend/launcher.py").path
        return BackendCommand(
            executable: URL(fileURLWithPath: lines[1]), arguments: [launcher] + launcherFlags, workingDirectory: root)
    }

    /// `EERO_REPO_ROOT`, else the nearest parent of the running binary that holds the launcher.
    static func repositoryRoot(environment: [String: String], executablePath: String, fileManager: FileManager) -> URL? {
        if let explicit = environment["EERO_REPO_ROOT"], !explicit.isEmpty {
            return URL(fileURLWithPath: explicit)
        }
        var directory = URL(fileURLWithPath: executablePath).deletingLastPathComponent()
        while directory.path != "/" {
            if fileManager.fileExists(atPath: directory.appendingPathComponent("desktop/backend/launcher.py").path) {
                return directory
            }
            directory = directory.deletingLastPathComponent()
        }
        return nil
    }
}

// swift-tools-version:6.0
//
// Package manifest for the macOS desktop shell (Issue #127).
// DesktopCore holds everything testable without a UI; EeroDesktop is the AppKit app on top.

import PackageDescription

let package = Package(
    name: "EeroDesktop",
    platforms: [.macOS(.v13)],  // SMAppService (login item) needs macOS 13
    targets: [
        .target(name: "DesktopCore"),
        .executableTarget(name: "EeroDesktop", dependencies: ["DesktopCore"]),
        .testTarget(name: "DesktopCoreTests", dependencies: ["DesktopCore"]),
    ]
)

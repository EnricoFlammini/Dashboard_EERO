//
//  DiagnosticsReport.swift
//  DesktopCore · Dashboard_EERO
//
//  The text "Copy Diagnostics" puts on the clipboard for a bug report.
//

import Foundation

/// A plain-text summary of this app and its backend, safe to paste into a public issue.
///
/// It never contains the per-launch token, passwords or network names, and it shortens the home folder to `~` so the
/// account name is not shared by accident.
public struct DiagnosticsReport: Equatable, Sendable {
    public var appName: String
    public var version: String
    public var build: String
    /// The image's `BUILD_NUMBER` for a release build; nil for a test build.
    public var releaseBuild: String?
    public var macOSVersion: String
    public var architecture: String
    /// The backend's port, or nil while it is not running.
    public var port: Int?
    public var dataFolder: String
    public var statusLevel: String
    /// The status sentences as the menu shows them, most important first.
    public var statusLines: [String]

    public init(
        appName: String, version: String, build: String, releaseBuild: String? = nil, macOSVersion: String,
        architecture: String, port: Int?, dataFolder: String, statusLevel: String, statusLines: [String]
    ) {
        self.appName = appName
        self.version = version
        self.build = build
        self.releaseBuild = releaseBuild
        self.macOSVersion = macOSVersion
        self.architecture = architecture
        self.port = port
        self.dataFolder = dataFolder
        self.statusLevel = statusLevel
        self.statusLines = statusLines
    }

    /// `path` with the home folder shortened to `~`.
    public static func shortened(_ path: String, home: String) -> String {
        guard !home.isEmpty, home != "/" else { return path }
        if path == home { return "~" }
        return path.hasPrefix(home + "/") ? "~" + path.dropFirst(home.count) : path
    }

    /// The message with anything that names the user's network removed, for a report that may be posted publicly.
    public static func redacted(_ message: StatusMessage) -> StatusMessage {
        switch message {
        case .connectedNamed: .connected
        case .noInternet: .noInternet(network: nil)
        default: message
        }
    }

    /// `text` with every occurrence of the home folder shortened to `~` (a system error can contain a full path).
    public static func scrubbed(_ text: String, home: String) -> String {
        guard !home.isEmpty, home != "/" else { return text }
        return text.replacingOccurrences(of: home + "/", with: "~/").replacingOccurrences(of: home, with: "~")
    }

    /// The level as a word for the report (not translated: bug reports are read by the developers).
    public static func word(for level: ConnectionLevel) -> String {
        switch level {
        case .unknown: "unknown"
        case .connected: "connected"
        case .issues: "issues"
        case .disconnected: "disconnected"
        }
    }

    /// "build 7, test build", or for a release "build 12, commit 774": the commit count is what decides which copy stays
    /// open, so a bug report about two copies closing each other needs it.
    private var versionBuildText: String {
        let label = BuildLabel(build: build, releaseBuild: releaseBuild)
        return label.isRelease ? "\(label.englishText), commit \(build)" : label.englishText
    }

    /// The report as pasted: one fact per line, status sentences indented, ending with a newline.
    public var text: String {
        var lines = [
            "\(appName) diagnostics",
            "Version: \(version) (\(versionBuildText))",
            "macOS: \(macOSVersion) (\(architecture))",
            "Backend: " + (port.map { "running on port \($0)" } ?? "not running"),
            "Data folder: \(dataFolder)",
            "Status: \(statusLevel)",
        ]
        lines += statusLines.map { "  - \($0)" }
        return lines.joined(separator: "\n") + "\n"
    }
}

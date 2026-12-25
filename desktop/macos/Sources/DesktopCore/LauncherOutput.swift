//
//  LauncherOutput.swift
//  DesktopCore · Dashboard_EERO
//
//  Parses the lines `desktop/backend/launcher.py` prints on stdout.
//

import Foundation

/// A fact the launcher announces on stdout before the server starts serving.
public enum LauncherEvent: Equatable, Sendable {
    /// The loopback port the backend will listen on.
    case port(Int)
    /// Announced before ``port(_:)``. The previously saved port was taken, so the UI's browser-side preferences were reset.
    case portChanged
}

/// Interprets launcher stdout. The format is part of the backend contract in `AGENTS.md`.
public enum LauncherOutput {
    /// Returns the event a line announces, or `nil` for ordinary log output.
    public static func parse(line: String) -> LauncherEvent? {
        let trimmed = line.trimmingCharacters(in: .whitespacesAndNewlines)
        if trimmed == "EERO_DESKTOP_PORT_CHANGED=1" { return .portChanged }
        let prefix = "EERO_DESKTOP_PORT="
        guard trimmed.hasPrefix(prefix),
            let port = Int(trimmed.dropFirst(prefix.count)),
            (1...65535).contains(port)
        else { return nil }
        return .port(port)
    }
}

/// Re-assembles complete lines from arbitrary chunks of pipe output.
public struct LineSplitter: Sendable {
    private var pending = Data()
    /// Longest partial line kept; a peer that never sends a newline cannot grow memory without bound.
    private let maxPendingBytes = 64 * 1024

    public init() {}

    /// Adds a chunk and returns every line it completed.
    public mutating func append(_ chunk: Data) -> [String] {
        pending.append(chunk)
        var lines: [String] = []
        while let newline = pending.firstIndex(of: 0x0A) {
            let lineData = pending[pending.startIndex..<newline]
            lines.append(String(decoding: lineData, as: UTF8.self))
            pending = Data(pending[pending.index(after: newline)...])
        }
        if pending.count > maxPendingBytes { pending.removeAll() }
        return lines
    }
}

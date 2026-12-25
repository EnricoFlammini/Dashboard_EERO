//
//  StagedDownload.swift
//  DesktopCore · Dashboard_EERO
//
//  Saves a download beside its destination first, so an existing file is only replaced by a complete one.
//

import Foundation

/// Where a download is written while in progress, and how it reaches the file the user chose.
///
/// `WKDownload` refuses to write over an existing file, and deleting that file up front would lose it
/// (a previous backup, say) if the download then failed.
public struct StagedDownload: Sendable {
    /// The file the user chose in the save panel.
    public let destination: URL
    /// The file to download into; it does not exist yet.
    public let temporary: URL

    /// Creates a temporary directory on the destination's volume.
    public init(destination: URL) throws {
        let directory = try FileManager.default.url(
            for: .itemReplacementDirectory, in: .userDomainMask, appropriateFor: destination, create: true)
        self.destination = destination
        self.temporary = directory.appendingPathComponent(destination.lastPathComponent)
    }

    /// Moves the finished download onto the destination, replacing what is there.
    public func commit() throws {
        defer { discard() }
        let fileManager = FileManager.default
        if fileManager.fileExists(atPath: destination.path) {
            _ = try fileManager.replaceItemAt(destination, withItemAt: temporary)
        } else {
            try fileManager.moveItem(at: temporary, to: destination)
        }
    }

    /// Removes the partial download; the destination is left as it was.
    public func discard() {
        try? FileManager.default.removeItem(at: temporary.deletingLastPathComponent())
    }
}

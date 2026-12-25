//
//  StagedDownloadTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests that a staged download replaces an existing file only once it has finished.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Staged download")
struct StagedDownloadTests {
    private func folder() throws -> URL {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent("eero-dl-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: url, withIntermediateDirectories: true)
        return url
    }

    @Test(arguments: [true, false]) func commitPutsTheDownloadAtTheDestination(existing: Bool) throws {
        let folder = try folder()
        defer { try? FileManager.default.removeItem(at: folder) }
        let destination = folder.appendingPathComponent("backup.json")
        if existing { try Data("old".utf8).write(to: destination) }

        let download = try StagedDownload(destination: destination)
        #expect(!FileManager.default.fileExists(atPath: download.temporary.path))
        try Data("new".utf8).write(to: download.temporary)
        try download.commit()

        #expect(try String(contentsOf: destination, encoding: .utf8) == "new")
        #expect(!FileManager.default.fileExists(atPath: download.temporary.path))
    }

    @Test func discardKeepsTheExistingFile() throws {
        let folder = try folder()
        defer { try? FileManager.default.removeItem(at: folder) }
        let destination = folder.appendingPathComponent("backup.json")
        try Data("old".utf8).write(to: destination)

        let download = try StagedDownload(destination: destination)
        try Data("partial".utf8).write(to: download.temporary)
        download.discard()

        #expect(try String(contentsOf: destination, encoding: .utf8) == "old")
        #expect(!FileManager.default.fileExists(atPath: download.temporary.path))
    }
}

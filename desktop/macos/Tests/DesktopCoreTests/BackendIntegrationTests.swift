//
//  BackendIntegrationTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Opt-in end-to-end test: starts the real Python backend and checks the shell's contract.
//

import Foundation
import Testing

@testable import DesktopCore

/// Runs only with `EERO_INTEGRATION=1` (and `EERO_PYTHON` pointing at an interpreter with the app
/// requirements installed). It starts a real server, so it is slow and never touches `./data`.
@Suite("Backend integration", .serialized, .enabled(if: ProcessInfo.processInfo.environment["EERO_INTEGRATION"] == "1"))
struct BackendIntegrationTests {
    private func fetch(_ url: URL, token: String? = nil) async throws -> Int {
        var request = URLRequest(url: url)
        if let token { request.setValue(token, forHTTPHeaderField: "X-Desktop-Token") }
        let (_, response) = try await URLSession.shared.data(for: request)
        return (response as? HTTPURLResponse)?.statusCode ?? -1
    }

    @Test func startsServesWithTokenAndStops() async throws {
        let dataDir = FileManager.default.temporaryDirectory.appendingPathComponent("eero-it-\(UUID().uuidString)")
        defer { try? FileManager.default.removeItem(at: dataDir) }

        let command = try BackendCommand.resolve(
            environment: ProcessInfo.processInfo.environment,
            bundleResourceURL: nil,
            executablePath: #filePath
        )
        let token = try LaunchToken.make()
        let controller = BackendController()
        let running = try await controller.start(
            command: command, token: token, extraEnvironment: ["DATA_DIR": dataDir.path])  // never the developer's real data

        #expect(try await fetch(running.baseURL.appendingPathComponent("api/health")) == 200)
        #expect(try await fetch(running.baseURL.appendingPathComponent("api/devices")) == 403)
        #expect(try await fetch(running.baseURL.appendingPathComponent("api/devices"), token: token) != 403)

        controller.stop()
        // Port closed: the request must now fail to connect.
        await #expect(throws: (any Error).self) {
            _ = try await fetch(running.baseURL.appendingPathComponent("api/health"))
        }
    }
}

//
//  BackendControllerTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Fast tests of BackendController against fake backends (shell scripts), no Python needed.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Backend controller", .serialized)
struct BackendControllerTests {
    /// Writes an executable /bin/sh script that stands in for the backend.
    private func fakeBackend(_ body: String) throws -> BackendCommand {
        let directory = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        let script = directory.appendingPathComponent("backend.sh")
        try Data("#!/bin/sh\n\(body)\n".utf8).write(to: script)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)
        return BackendCommand(executable: script, arguments: [], workingDirectory: directory)
    }

    /// A port nothing listens on, found by asking the OS and releasing it again.
    private func freePort() throws -> Int {
        let fd = socket(AF_INET, SOCK_STREAM, 0)
        defer { close(fd) }
        var address = sockaddr_in()
        address.sin_family = sa_family_t(AF_INET)
        address.sin_addr.s_addr = inet_addr("127.0.0.1")
        var length = socklen_t(MemoryLayout<sockaddr_in>.size)
        let bound = withUnsafeMutablePointer(to: &address) {
            $0.withMemoryRebound(to: sockaddr.self, capacity: 1) { bind(fd, $0, length) }
        }
        try #require(bound == 0)
        _ = withUnsafeMutablePointer(to: &address) {
            $0.withMemoryRebound(to: sockaddr.self, capacity: 1) { getsockname(fd, $0, &length) }
        }
        return Int(UInt16(bigEndian: address.sin_port))
    }

    @Test func reportsAnEarlyExitInsteadOfCrashing() async throws {
        // Closes stdout/stderr first: the stream ends while the process is still alive, the case that
        // used to raise "task still running" from terminationStatus.
        let command = try fakeBackend("exec >&- 2>&-; sleep 1; exit 3")
        let controller = BackendController()
        await #expect(throws: BackendController.Failure.self) {
            _ = try await controller.start(command: command, token: "t", startupTimeout: .seconds(10))
        }
    }

    @Test func timesOutWhenNoPortIsAnnounced() async throws {
        let command = try fakeBackend("sleep 30")
        let controller = BackendController()
        await #expect(throws: BackendController.Failure.timedOut(.portAnnouncement)) {
            _ = try await controller.start(command: command, token: "t", startupTimeout: .milliseconds(500))
        }
    }

    @Test func cancellationIsACancelNotAFailure() async throws {
        let command = try fakeBackend("sleep 30")
        let controller = BackendController()
        let task = Task { try await controller.start(command: command, token: "t", startupTimeout: .seconds(30)) }
        try await Task.sleep(for: .milliseconds(300))
        task.cancel()
        await #expect(throws: CancellationError.self) { _ = try await task.value }
    }

    @Test func startsReportsPortChangeRejectsASecondStartAndStops() async throws {
        let port = try freePort()
        let www = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: www.appendingPathComponent("api"), withIntermediateDirectories: true)
        try Data("{}".utf8).write(to: www.appendingPathComponent("api/health"))
        let pidFile = www.appendingPathComponent("backend.pid")
        let command = try fakeBackend(
            """
            echo $$ > '\(pidFile.path)'
            echo EERO_DESKTOP_PORT_CHANGED=1
            echo EERO_DESKTOP_PORT=\(port)
            exec python3 -m http.server \(port) --bind 127.0.0.1 --directory '\(www.path)'
            """)

        let controller = BackendController()
        let running = try await controller.start(command: command, token: "t")
        #expect(running.port == port)
        #expect(running.portChanged)

        await #expect(throws: BackendController.Failure.alreadyRunning) {
            _ = try await controller.start(command: command, token: "t")
        }

        await controller.stopAndWait()
        // The script `exec`s the server, so the recorded PID is the server's: it must be gone after a stop.
        // (Checking the process, not the port, avoids depending on how fast the OS releases a socket.)
        let pid = try #require(
            Int32(String(contentsOf: pidFile, encoding: .utf8).trimmingCharacters(in: .whitespacesAndNewlines)))
        var gone = false
        for _ in 0..<60 where !gone {
            gone = kill(pid, 0) == -1 && errno == ESRCH
            if !gone { try await Task.sleep(for: .milliseconds(50)) }
        }
        #expect(gone, "the backend process \(pid) was still alive after stopAndWait")
    }

    @Test func noticesABackendThatDiesOnItsOwnButNotOneThatWasStopped() async throws {
        let port = try freePort()
        let www = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: www.appendingPathComponent("api"), withIntermediateDirectories: true)
        try Data("{}".utf8).write(to: www.appendingPathComponent("api/health"))
        let pidFile = www.appendingPathComponent("backend.pid")
        let command = try fakeBackend(
            """
            echo $$ > '\(pidFile.path)'
            echo EERO_DESKTOP_PORT=\(port)
            exec python3 -m http.server \(port) --bind 127.0.0.1 --directory '\(www.path)'
            """)

        let controller = BackendController()
        #expect(controller.hasCrashed == false)  // nothing started yet
        _ = try await controller.start(command: command, token: "t")
        #expect(controller.hasCrashed == false)

        let pid = try #require(
            Int32(String(contentsOf: pidFile, encoding: .utf8).trimmingCharacters(in: .whitespacesAndNewlines)))
        kill(pid, SIGKILL)  // the backend dies without the app's say-so
        var crashed = false
        for _ in 0..<60 where !crashed {
            crashed = controller.hasCrashed
            if !crashed { try await Task.sleep(for: .milliseconds(50)) }
        }
        #expect(crashed)

        await controller.stopAndWait()  // a deliberate stop clears it
        #expect(controller.hasCrashed == false)
    }
}

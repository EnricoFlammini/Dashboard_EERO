//
//  BackendController.swift
//  DesktopCore · Dashboard_EERO
//
//  Starts the backend, waits until it is healthy, and stops it again.
//

import Foundation
import os

/// Owns the backend child process for the lifetime of the app.
public final class BackendController: Sendable {
    /// A backend that announced its port and answered `/api/health`.
    public struct Running: Sendable, Equatable {
        public let port: Int
        public let token: String
        /// True when the saved port was taken and a new one was chosen.
        public let portChanged: Bool

        /// The loopback origin; its port is stable across launches so `localStorage` survives.
        public var baseURL: URL { URL(string: "http://127.0.0.1:\(port)")! }

        /// The first page to load: the backend turns the token into a cookie and redirects.
        public var dashboardURL: URL { url(path: "") }

        /// A page of the dashboard, carrying the token so it loads even before the window has the cookie
        /// (the backend keeps the path, sets the cookie and redirects).
        public func url(path: String) -> URL {
            URL(string: "http://127.0.0.1:\(port)/\(path)?desktop_token=\(token)")!
        }
    }

    /// The step that did not finish in time.
    public enum StartupStep: Sendable, Equatable {
        case portAnnouncement
        case healthCheck
    }

    /// Why ``start(command:token:startupTimeout:extraEnvironment:)`` gave up; the backend has been stopped by then.
    public enum Failure: Error, LocalizedError, Equatable {
        /// The backend exited during startup; the status is nil when it could not be read.
        case exitedEarly(Int32?)
        case timedOut(StartupStep)
        case alreadyRunning

        public var errorDescription: String? {
            switch self {
            case .exitedEarly(let status?): "The dashboard backend stopped during startup (exit status \(status))."
            case .exitedEarly(nil): "The dashboard backend stopped during startup."
            case .timedOut(.portAnnouncement): "The dashboard backend did not become ready: no port announced."
            case .timedOut(.healthCheck): "The dashboard backend did not become ready: health check."
            case .alreadyRunning: "The dashboard backend is already running."
            }
        }
    }

    /// The child process and the pipe whose closing tells it to exit.
    private struct Handles {
        var process: Process
        var stdin: Pipe
    }

    private let handles = OSAllocatedUnfairLock<Handles?>(initialState: nil)
    private let log = Logger(subsystem: "app.eero-dashboard.desktop", category: "backend")

    public init() {}

    /// True when a backend was started and has since died on its own (not through ``stop(gracePeriod:)``).
    public var hasCrashed: Bool {
        // A process that has not been launched yet has no pid: that is "not started", not "died".
        handles.withLock { state in state.map { $0.process.processIdentifier != 0 && !$0.process.isRunning } ?? false }
    }

    /// Launches the backend and returns once `/api/health` answers.
    /// - Parameters:
    ///   - command: What to execute, from ``BackendCommand/resolve(environment:bundleResourceURL:executablePath:fileManager:)``.
    ///   - token: The per-launch secret, passed to the backend as `EERO_DESKTOP_TOKEN`.
    ///   - startupTimeout: How long to wait for the port announcement and for health, each.
    ///   - extraEnvironment: Added to the child's environment (tests use it to set `DATA_DIR`).
    /// - Throws: ``Failure``, or `CancellationError` if the calling task is cancelled meanwhile.
    public func start(
        command: BackendCommand,
        token: String,
        startupTimeout: Duration = .seconds(90),
        extraEnvironment: [String: String] = [:]
    ) async throws -> Running {
        let process = Process()
        process.executableURL = command.executable
        process.arguments = command.arguments
        process.currentDirectoryURL = command.workingDirectory
        var environment = ProcessInfo.processInfo.environment.merging(extraEnvironment) { _, new in new }
        environment["EERO_DESKTOP_TOKEN"] = token
        process.environment = environment

        let output = Pipe()
        let input = Pipe()
        process.standardOutput = output
        process.standardError = output
        process.standardInput = input

        let (events, continuation) = AsyncStream.makeStream(of: LauncherEvent.self)
        let splitter = OSAllocatedUnfairLock(initialState: LineSplitter())
        let log = self.log
        output.fileHandleForReading.readabilityHandler = { handle in
            let chunk = handle.availableData
            if chunk.isEmpty {
                handle.readabilityHandler = nil
                continuation.finish()
                return
            }
            for line in splitter.withLock({ $0.append(chunk) }) {
                log.debug("backend: \(line, privacy: .private)")
                if let event = LauncherOutput.parse(line: line) { continuation.yield(event) }
            }
        }
        process.terminationHandler = { _ in continuation.finish() }

        // Claim the slot before running, so a second start() cannot orphan this child.
        let claimed = handles.withLock { state -> Bool in
            guard state == nil else { return false }
            state = Handles(process: process, stdin: input)
            return true
        }
        guard claimed else { throw Failure.alreadyRunning }
        do {
            try process.run()
        } catch {
            handles.withLock { $0 = nil }
            throw error
        }

        do {
            let (port, changed) = try await announcedPort(from: events, process: process, timeout: startupTimeout)
            let running = Running(port: port, token: token, portChanged: changed)
            try await waitUntilHealthy(running.baseURL, process: process, timeout: startupTimeout)
            return running
        } catch {
            stop()
            throw error
        }
    }

    /// Stops the backend: closes its stdin (it exits on that), asks politely, then insists.
    ///
    /// Blocks the calling thread for up to `gracePeriod`; prefer ``stopAndWait(gracePeriod:)`` from UI code.
    /// Kept synchronous as the last resort in `applicationWillTerminate`.
    public func stop(gracePeriod: TimeInterval = 5) {
        guard let current = takeHandles() else { return }
        beginStopping(current)
        let deadline = Date().addingTimeInterval(gracePeriod)
        while current.process.isRunning, Date() < deadline { Thread.sleep(forTimeInterval: 0.05) }
        if current.process.isRunning { kill(current.process.processIdentifier, SIGKILL) }
    }

    /// Like ``stop(gracePeriod:)`` but waits without blocking the main thread, so the app does not beachball on quit.
    public func stopAndWait(gracePeriod: Duration = .seconds(5)) async {
        guard let current = takeHandles() else { return }
        beginStopping(current)
        let deadline = ContinuousClock.now + gracePeriod
        while current.process.isRunning, ContinuousClock.now < deadline {
            try? await Task.sleep(for: .milliseconds(50))  // cancellation only shortens the wait; SIGKILL below still runs
        }
        if current.process.isRunning { kill(current.process.processIdentifier, SIGKILL) }
    }

    // MARK: - Stopping

    private func takeHandles() -> Handles? {
        handles.withLock { state in
            defer { state = nil }
            return state
        }
    }

    private func beginStopping(_ current: Handles) {
        try? current.stdin.fileHandleForWriting.close()  // already closed if the process died; nothing to do
        if current.process.isRunning { current.process.terminate() }
    }

    // MARK: - Startup steps

    /// Waits for the launcher's port line, plus the optional "port changed" line that precedes it.
    private func announcedPort(
        from events: AsyncStream<LauncherEvent>,
        process: Process,
        timeout: Duration
    ) async throws -> (Int, Bool) {
        let result = try await withThrowingTaskGroup(of: (Int, Bool)?.self) { group in
            group.addTask {
                var changed = false
                for await event in events {
                    switch event {
                    case .portChanged: changed = true
                    case .port(let port): return (port, changed)
                    }
                }
                return nil  // stream ended: the backend closed stdout or exited
            }
            group.addTask {
                try await Task.sleep(for: timeout)
                throw Failure.timedOut(.portAnnouncement)
            }
            defer { group.cancelAll() }
            return try await group.next() ?? nil
        }
        try Task.checkCancellation()  // a quit during startup ends the loop above early: report it as a cancel, not a crash
        guard let result else { throw Failure.exitedEarly(await exitStatus(of: process)) }
        return result
    }

    private func waitUntilHealthy(_ baseURL: URL, process: Process, timeout: Duration) async throws {
        let health = baseURL.appendingPathComponent("api/health")
        let deadline = ContinuousClock.now + timeout
        while ContinuousClock.now < deadline {
            try Task.checkCancellation()
            if !process.isRunning { throw Failure.exitedEarly(exitStatus(ifExited: process)) }
            var request = URLRequest(url: health)
            request.timeoutInterval = 2
            if let (_, response) = try? await URLSession.shared.data(for: request),  // not up yet: retry
                (response as? HTTPURLResponse)?.statusCode == 200
            {
                return
            }
            try await Task.sleep(for: .milliseconds(250))
        }
        throw Failure.timedOut(.healthCheck)
    }

    /// The exit status, or nil while the process is still running (reading it then raises an Objective-C exception).
    private func exitStatus(ifExited process: Process) -> Int32? {
        process.isRunning ? nil : process.terminationStatus
    }

    /// Stdout can close a moment before the process is reaped: give it a short while before reporting.
    private func exitStatus(of process: Process) async -> Int32? {
        for _ in 0..<20 where process.isRunning { try? await Task.sleep(for: .milliseconds(100)) }
        return exitStatus(ifExited: process)
    }
}

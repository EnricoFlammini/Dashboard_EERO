//
//  InstanceGuard.swift
//  EeroDesktop · Dashboard_EERO
//
//  Finds other running copies of the app and closes them, or hands over to a newer one (see ``InstancePolicy``).
//

import AppKit
import DesktopCore
import os

/// macOS already keeps one process per app bundle; this covers a second copy of the app in another folder.
///
/// Copies are recognised by their bundle identifier, so `dev.sh` gives its throwaway builds one of their own.
@MainActor
struct InstanceGuard {
    private let log = Logger(subsystem: "app.eero-dashboard.desktop", category: "instance")

    /// Compares this copy with the others that are running for this user.
    func decide() -> InstancePolicy.Decision {
        guard let identifier = Bundle.main.bundleIdentifier else { return .takeOver(from: []) }  // nil from `swift run`
        let current = NSRunningApplication.current
        let others = NSRunningApplication.runningApplications(withBundleIdentifier: identifier)
            .filter { $0.processIdentifier != current.processIdentifier && !$0.isTerminated }
        return InstancePolicy.decide(mine: instance(current), others: others.map(instance))
    }

    /// Asks the other copies to quit and waits, so their backend has released the port and the data folder.
    ///
    /// Returns early only if the task is cancelled, which must mean that this copy is quitting itself.
    func close(_ instances: [AppInstance], timeout: Duration = .seconds(10)) async {
        let apps = instances.compactMap { NSRunningApplication(processIdentifier: $0.processIdentifier) }
        for app in apps {
            log.notice("Closing another copy, process \(app.processIdentifier)")
            app.terminate()
        }
        // The timeout is longer than the 5 seconds a copy gives its own backend.
        guard await !wait(for: timeout, until: { apps.allSatisfy(\.isTerminated) }), !Task.isCancelled else { return }

        for app in apps where !app.isTerminated {
            log.error("Process \(app.processIdentifier) does not quit: ending it")
            let backends = childProcesses(of: app.processIdentifier)
            app.forceTerminate()
            // A backend stops by itself once its app is gone; it gets the same 5 seconds as on a normal quit.
            if await !wait(for: .seconds(5), until: { backends.allSatisfy { kill($0, 0) != 0 } }), !Task.isCancelled {
                for backend in backends { kill(backend, SIGKILL) }
            }
        }
    }

    /// Brings the newer copy's window up.
    ///
    /// - Returns: whether that copy is still there a little later. If not, it was already quitting: decide again.
    func handOver(to instance: AppInstance) async -> Bool {
        log.notice("A newer copy is running, process \(instance.processIdentifier): handing over to it")
        guard let app = NSRunningApplication(processIdentifier: instance.processIdentifier), let url = app.bundleURL
        else { return false }
        // Opening an app that already runs sends it a "reopen", which shows its window.
        let log = self.log
        NSWorkspace.shared.openApplication(at: url, configuration: NSWorkspace.OpenConfiguration()) { _, error in
            if let error { log.error("Could not show the newer copy: \(error.localizedDescription, privacy: .public)") }
        }
        return await !wait(for: .seconds(6), until: { app.isTerminated })
    }

    // MARK: - Processes

    /// Polls until `condition` holds. False when the time is up or the task was cancelled.
    private func wait(for timeout: Duration, until condition: () -> Bool) async -> Bool {
        let deadline = ContinuousClock.now + timeout
        while !condition() {
            guard ContinuousClock.now < deadline, !Task.isCancelled else { return false }
            try? await Task.sleep(for: .milliseconds(100))  // cancellation is checked above
        }
        return true
    }

    private func childProcesses(of processIdentifier: pid_t) -> [pid_t] {
        var children = [pid_t](repeating: 0, count: 64)
        let size = Int32(children.count * MemoryLayout<pid_t>.stride)
        let count = proc_listchildpids(processIdentifier, &children, size)
        return children.prefix(max(0, Int(count))).filter { $0 > 0 }
    }

    private func instance(_ app: NSRunningApplication) -> AppInstance {
        let info = app.bundleURL.flatMap { Bundle(url: $0)?.infoDictionary }
        return AppInstance(
            processIdentifier: app.processIdentifier,
            version: info?["CFBundleShortVersionString"] as? String ?? "0",
            build: info?["CFBundleVersion"] as? String ?? "0",
            startedAt: startTime(of: app.processIdentifier))
    }

    /// From the kernel: `NSRunningApplication.launchDate` is nil for an app that was not opened by Launch Services.
    private func startTime(of processIdentifier: pid_t) -> Date {
        var info = proc_bsdinfo()
        let size = Int32(MemoryLayout<proc_bsdinfo>.size)
        guard proc_pidinfo(processIdentifier, PROC_PIDTBSDINFO, 0, &info, size) == size else { return .distantPast }
        return Date(timeIntervalSince1970: Double(info.pbi_start_tvsec) + Double(info.pbi_start_tvusec) / 1_000_000)
    }
}

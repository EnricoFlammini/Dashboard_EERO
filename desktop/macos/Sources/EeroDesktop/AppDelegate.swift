//
//  AppDelegate.swift
//  EeroDesktop · Dashboard_EERO
//
//  App lifecycle: starts and stops the backend, polls its status, owns the window and main menu.
//
//  No product features here: those stay in the web UI.
//

import AppKit
import DesktopCore
import ServiceManagement
import os

/// Wires the shell together: starts the backend, shows the window only when sign-in or an error needs it,
/// owns the menu bar item.
@MainActor
final class AppDelegate: NSObject, NSApplicationDelegate {
    private let backend = BackendController()
    private let instanceGuard = InstanceGuard()
    private let log = Logger(subsystem: "app.eero-dashboard.desktop", category: "app")
    private let appName = Bundle.main.object(forInfoDictionaryKey: "CFBundleName") as? String ?? "eero Dashboard"
    private lazy var window = DashboardWindowController(title: appName)
    private var menuBar: MenuBarController?
    private var startTask: Task<Void, Never>?
    private var monitorTask: Task<Void, Never>?
    /// The backend currently up, or nil while it starts or restarts.
    private var currentRunning: BackendController.Running?
    private var crashPolicy = CrashRestartPolicy()
    private lazy var notifications = StatusNotifications(appName: appName, onOpen: { [weak self] in self?.window.present() })
    /// Decides when a status reading is worth a notification; it sees every reading, also while the choice is off.
    private var notifier = StatusNotifier()
    /// Waiting for an older copy to quit: starting a backend now would clash with that copy's.
    private var isTakingOver = false
    /// After the Mac wakes, poll quickly until this time so the light catches up with the network.
    private var quickPollingUntil = ContinuousClock.now
    private var wakeObserver: NSObjectProtocol?
    /// A restart question is open: another click on Restart Backend must not open a second one.
    private var isConfirmingRestart = false
    private var isTerminating = false

    // MARK: - NSApplicationDelegate

    func applicationDidFinishLaunching(_ notification: Notification) {
        launchAsOnlyCopy()
    }

    /// Only one copy may run (see ``InstancePolicy``): starts up, after closing older copies, or gives way to a newer one.
    private func launchAsOnlyCopy() {
        switch instanceGuard.decide() {
        case .takeOver(let others):
            launch(closing: others)
        case .yield(let newer):
            Task {
                // Nothing has been started yet, so there is nothing to stop.
                if await instanceGuard.handOver(to: newer) { exit(EXIT_SUCCESS) }
                launchAsOnlyCopy()
            }
        }
    }

    private func launch(closing otherCopies: [AppInstance]) {
        installMainMenu()
        notifications.start()
        menuBar = MenuBarController(
            appName: appName,
            openDashboard: { [weak self] in self?.window.present() },
            restartBackend: { [weak self] in self?.restartBackendByHand() },
            isDashboardVisible: { [weak self] in self?.window.window?.isVisible == true },
            diagnostics: { [weak self] status in self?.diagnosticsText(for: status) ?? "" },
            checkForUpdates: { [weak self] in self?.showUpdates() },
            toggleDashboard: { [weak self] in self?.toggleDashboardWindow() },
            notifications: notifications
        )
        showWelcomeIfNeeded()
        wakeObserver = NSWorkspace.shared.notificationCenter.addObserver(
            forName: NSWorkspace.didWakeNotification, object: nil, queue: .main
        ) { [weak self] _ in
            Task { @MainActor in self?.systemDidWake() }
        }
        guard !otherCopies.isEmpty else {
            startBackend()
            return
        }
        isTakingOver = true
        startTask = Task {
            await instanceGuard.close(otherCopies)
            isTakingOver = false
            guard !Task.isCancelled else { return }  // a quit arrived while waiting
            startBackend()
        }
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { false }

    /// A Dock click with the window hidden brings it back.
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        guard menuBar != nil else { return false }  // handing over to a newer copy: there is nothing to show here
        if !flag { window.present() }
        return true
    }

    /// Stops the backend without blocking the main thread, then lets the app quit.
    func applicationShouldTerminate(_ sender: NSApplication) -> NSApplication.TerminateReply {
        isTerminating = true
        let starting = startTask
        starting?.cancel()
        monitorTask?.cancel()
        Task {
            await starting?.value  // a quit during startup: let the start attempt clean up first
            await backend.stopAndWait()
            NSApp.reply(toApplicationShouldTerminate: true)
        }
        return .terminateLater
    }

    /// Last resort if the process is ended some other way: the synchronous stop is a no-op once stopped.
    func applicationWillTerminate(_ notification: Notification) {
        if let wakeObserver { NSWorkspace.shared.notificationCenter.removeObserver(wakeObserver) }
        backend.stop()
    }

    // MARK: - Backend

    /// - Parameter automatic: this start is the app's own retry after the backend died (see ``backendDied(startFailed:)``).
    private func startBackend(automatic: Bool = false) {
        let windowWasOpen = window.window?.isVisible == true  // a restart from an open window keeps it open
        window.showStatus(StatusMessage.starting.text, show: false)  // stay quiet unless sign-in is needed
        menuBar?.update(.starting)
        startTask = Task {
            do {
                let command = try BackendCommand.resolve(
                    environment: ProcessInfo.processInfo.environment,
                    bundleResourceURL: Bundle.main.resourceURL,
                    executablePath: Bundle.main.executableURL?.path ?? ProcessInfo.processInfo.arguments.first ?? ""
                )
                var extra: [String: String] = [:]
                if ProcessInfo.processInfo.environment["DASHBOARD_LANG"] == nil,
                    let language = PreferredLanguage.webLanguage(from: Locale.preferredLanguages)
                {
                    extra["DASHBOARD_LANG"] = language  // the web UI's default; a language chosen in the UI still wins
                }
                let running = try await backend.start(command: command, token: LaunchToken.make(), extraEnvironment: extra)
                try Task.checkCancellation()  // a restart or quit during the last moments of startup
                // Signed in and healthy: stay in the menu bar. Otherwise show the window (see LaunchPolicy).
                let showWindow = windowWasOpen ? true : await StatusClient(running: running).showsWindowAtLaunch()
                try Task.checkCancellation()
                window.load(running.dashboardURL, show: showWindow)
                currentRunning = running
                crashPolicy.backendStarted()
                monitor(running)
                if running.portChanged { notifyPortChanged() }
            } catch is CancellationError {
                return
            } catch {
                if automatic, backendDied(startFailed: true) { return }  // our own retry failed: count it, try again
                log.error("Backend failed to start: \(error.localizedDescription, privacy: .public)")
                let reason = startupFailureText(for: error)
                window.showStatus(localized("Could not start: %@", reason), show: true)
                menuBar?.update(
                    ConnectionStatus(level: .disconnected, headline: .notConnected, details: [.literal(reason)]))
            }
        }
    }

    /// Polls the backend for the menu bar light (see ``PollSchedule``), and notices if the backend has died.
    private func monitor(_ running: BackendController.Running) {
        monitorTask?.cancel()
        let client = StatusClient(running: running)
        monitorTask = Task {
            while !Task.isCancelled {
                if backend.hasCrashed {
                    backendDied()
                    return
                }
                let status = await client.fetch()
                guard !Task.isCancelled else { break }  // a cancelled request looks like an outage: do not show it
                menuBar?.markChecked()
                // Right after wake-up the network is often not back yet: hold a problem back for a moment.
                let holdBack = ContinuousClock.now < quickPollingUntil
                if let notice = notifier.observe(status, notify: notifications.isEnabled, holdBack: holdBack) {
                    notifications.post(notice)
                }
                menuBar?.update(status)
                let quick = ContinuousClock.now < quickPollingUntil
                // Cancellation makes the sleep throw, which ends the loop on the next check.
                try? await Task.sleep(for: PollSchedule.interval(after: status.level, quickPolling: quick))
            }
        }
    }

    /// The backend process ended without being asked to: start it again, a few times, then leave it to the user.
    ///
    /// - Parameter startFailed: the backend did not even come up on an automatic retry.
    /// - Returns: whether another automatic restart was scheduled.
    @discardableResult
    private func backendDied(startFailed: Bool = false) -> Bool {
        log.error("Backend stopped unexpectedly")
        currentRunning = nil  // no monitoring (and no wake-up poll) of a backend that is gone
        guard let delay = startFailed ? crashPolicy.startFailed() : crashPolicy.backendDied() else {
            menuBar?.update(
                ConnectionStatus(level: .disconnected, headline: .notConnected, details: [.backendKeepsStopping]))
            window.showStatus(StatusMessage.backendKeepsStopping.text, show: true)
            // The one problem that will not fix itself: tell the user even though no reading reports it.
            let gaveUp = ConnectionStatus(level: .disconnected, headline: .notConnected, details: [.backendKeepsStopping])
            if let notice = notifier.announceProblem(gaveUp, notify: notifications.isEnabled) { notifications.post(notice) }
            return false
        }
        menuBar?.update(
            ConnectionStatus(level: .disconnected, headline: .notConnected, details: [.backendStoppedRestarting]))
        restartBackend(after: delay, automatic: true)
        return true
    }

    /// The Mac woke from sleep: look now rather than at the next tick, then keep looking quickly for a while.
    private func systemDidWake() {
        guard let running = currentRunning else { return }  // starting or restarting: it will begin monitoring itself
        quickPollingUntil = .now + .seconds(45)
        monitor(running)
    }

    private static let welcomeKey = "welcomeShown"

    /// The very first time: explains that the app lives in the menu bar and offers Launch at Login. Shown once.
    /// Not shown for throwaway runs (those set DATA_DIR) or when the app already starts at login.
    private func showWelcomeIfNeeded() {
        let defaults = UserDefaults.standard
        guard !defaults.bool(forKey: Self.welcomeKey), ProcessInfo.processInfo.environment["DATA_DIR"] == nil else { return }
        defaults.set(true, forKey: Self.welcomeKey)
        // Only when it can be turned on here: not when it is on already, or waiting for the user in System Settings.
        guard SMAppService.mainApp.status == .notRegistered else { return }
        Task {
            try? await Task.sleep(for: .seconds(3))  // let the first window or status settle
            guard !isTerminating else { return }
            let alert = NSAlert()
            alert.messageText = localized("%@ lives in the menu bar", appName)
            alert.informativeText = localized(
                "Closing the window keeps it running. Click the icon in the menu bar to see the status, open the dashboard or quit. Start it when you log in?"
            )
            alert.addButton(withTitle: localized("Launch at Login"))
            alert.addButton(withTitle: localized("Not Now"))
            if #available(macOS 14, *) {
                NSApp.activate()
            } else {
                NSApp.activate(ignoringOtherApps: true)
            }
            guard alert.runModal() == .alertFirstButtonReturn else { return }
            do {
                try SMAppService.mainApp.register()
                if SMAppService.mainApp.status == .requiresApproval { SMAppService.openSystemSettingsLoginItems() }
            } catch {
                log.error("Login item change failed: \(error.localizedDescription, privacy: .public)")
            }
        }
    }

    /// Opens the dashboard's own update page (the same as the Windows app): it knows the latest release and the version.
    private func showUpdates() {
        guard let running = currentRunning else {
            window.present()
            return
        }
        window.load(running.url(path: "settings/updates"), show: true)
    }

    /// The global shortcut: hides the window while it is in front, otherwise brings it forward.
    private func toggleDashboardWindow() {
        if window.window?.isVisible == true, NSApp.isActive {
            window.window?.orderOut(nil)
        } else {
            window.present()
        }
    }

    private func restartBackendByHand() {
        guard !isTakingOver, !isConfirmingRestart else { return }  // the backend starts by itself once the other copy is gone
        isConfirmingRestart = true
        Task {
            defer { isConfirmingRestart = false }
            guard await confirmRestart(), !isTerminating, !isTakingOver else { return }  // the answer took a while
            crashPolicy.userRestarted()
            restartBackend()
        }
    }

    /// Asks before interrupting a working dashboard. A backend that is not running restarts without a question.
    /// It says so if a speed test is running, because restarting would cancel it.
    private func confirmRestart() async -> Bool {
        guard let running = currentRunning else { return true }
        let speedTest = await StatusClient(running: running).isSpeedTestRunning() == true
        // It came back by itself while we asked: no second restart.
        guard running == currentRunning else { return currentRunning == nil }
        let alert = NSAlert()
        alert.messageText = localized("Restart the dashboard backend?")
        alert.informativeText =
            speedTest
            ? localized("A speed test is running and will be cancelled. The dashboard is unavailable for a few seconds.")
            : localized("The dashboard is unavailable for a few seconds. Your data is not affected.")
        alert.addButton(withTitle: localized("Restart"))
        alert.addButton(withTitle: localized("Cancel"))
        alert.buttons.first?.keyEquivalent = ""  // Return must not confirm by accident; the user clicks Restart
        alert.buttons.last?.keyEquivalent = "\u{1b}"  // Escape cancels, in every language
        // A menu bar app is not active after a menu choice: bring the question to the front, like About does.
        if #available(macOS 14, *) {
            NSApp.activate()
        } else {
            NSApp.activate(ignoringOtherApps: true)
        }
        return alert.runModal() == .alertFirstButtonReturn
    }

    /// The text for Copy Diagnostics: versions, port and status, with no token and the home folder shortened.
    private func diagnosticsText(for status: ConnectionStatus) -> String {
        let info = Bundle.main.infoDictionary ?? [:]
        let home = NSHomeDirectory()
        // Like the launcher: an empty DATA_DIR means the default folder.
        let configured = ProcessInfo.processInfo.environment["DATA_DIR"]?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        let folder = configured.isEmpty ? home + "/Library/Application Support/eero-dashboard" : configured
        var architecture = utsname()
        uname(&architecture)
        let machine = withUnsafePointer(to: &architecture.machine) {
            $0.withMemoryRebound(to: CChar.self, capacity: Int(_SYS_NAMELEN)) { String(cString: $0) }
        }
        return DiagnosticsReport(
            appName: appName,
            version: info["CFBundleShortVersionString"] as? String ?? "?",
            build: info["CFBundleVersion"] as? String ?? "?",
            releaseBuild: info["EeroReleaseBuild"] as? String,
            macOSVersion: ProcessInfo.processInfo.operatingSystemVersionString,
            architecture: machine,
            port: currentRunning?.port,
            dataFolder: DiagnosticsReport.shortened(folder, home: home),
            statusLevel: DiagnosticsReport.word(for: status.level),
            statusLines: ([status.headline] + status.details).map {
                DiagnosticsReport.scrubbed(DiagnosticsReport.redacted($0).text, home: home)
            }
        ).text
    }

    /// Stops the backend and, after `delay`, starts a fresh one; the window reloads on the new port if it changed.
    private func restartBackend(after delay: Duration = .zero, automatic: Bool = false) {
        monitorTask?.cancel()
        currentRunning = nil
        let previous = startTask
        previous?.cancel()
        startTask = Task {
            await previous?.value
            await backend.stopAndWait()
            if delay > .zero { try? await Task.sleep(for: delay) }
            guard !Task.isCancelled else { return }  // a quit (or a newer restart) arrived while stopping or pausing
            startBackend(automatic: automatic)
        }
    }

    private func notifyPortChanged() {
        let alert = NSAlert()
        alert.messageText = localized("Dashboard settings were reset")
        alert.informativeText =
            localized(
                "The port used last time is now taken by another app, so a new one was chosen. Display preferences saved in the window (filters, view options) start fresh. Your eero data is not affected."
            )
        alert.runModal()
    }

    // MARK: - Menus

    /// Without a main menu the web view has no Cmd+C/V/X/A/Z, and Cmd+Q does nothing.
    private func installMainMenu() {
        let main = NSMenu()

        let appMenuItem = NSMenuItem()
        let appMenu = NSMenu()
        // Cmd+Q only closes the window; the app keeps running in the menu bar and quits from its status menu.
        appMenu.addItem(
            NSMenuItem(
                title: localized("Close Dashboard Window"), action: #selector(NSWindow.performClose(_:)), keyEquivalent: "q"))
        appMenuItem.submenu = appMenu
        main.addItem(appMenuItem)

        let editMenuItem = NSMenuItem()
        let editMenu = NSMenu(title: localized("Edit"))
        editMenu.addItem(NSMenuItem(title: localized("Undo"), action: Selector(("undo:")), keyEquivalent: "z"))
        editMenu.addItem(NSMenuItem(title: localized("Redo"), action: Selector(("redo:")), keyEquivalent: "Z"))
        editMenu.addItem(.separator())
        editMenu.addItem(NSMenuItem(title: localized("Cut"), action: #selector(NSText.cut(_:)), keyEquivalent: "x"))
        editMenu.addItem(NSMenuItem(title: localized("Copy"), action: #selector(NSText.copy(_:)), keyEquivalent: "c"))
        editMenu.addItem(NSMenuItem(title: localized("Paste"), action: #selector(NSText.paste(_:)), keyEquivalent: "v"))
        editMenu.addItem(NSMenuItem(title: localized("Select All"), action: #selector(NSText.selectAll(_:)), keyEquivalent: "a"))
        editMenuItem.submenu = editMenu
        main.addItem(editMenuItem)

        let viewMenuItem = NSMenuItem()
        let viewMenu = NSMenu(title: localized("View"))
        let reload = NSMenuItem(title: localized("Reload"), action: #selector(reloadPage), keyEquivalent: "r")
        reload.target = self
        viewMenu.addItem(reload)
        viewMenu.addItem(.separator())
        for (title, key, selector) in [
            (localized("Zoom In"), "+", #selector(zoomIn)), (localized("Zoom Out"), "-", #selector(zoomOut)),
            (localized("Actual Size"), "0", #selector(resetZoom)),
        ] {
            let item = NSMenuItem(title: title, action: selector, keyEquivalent: key)
            item.target = self
            viewMenu.addItem(item)
            if key == "+" {
                // "+" needs Shift on most layouts; people press Cmd+= : offer both, showing only one.
                let alternate = NSMenuItem(title: title, action: selector, keyEquivalent: "=")
                alternate.target = self
                alternate.isAlternate = true
                alternate.isHidden = true
                alternate.keyEquivalentModifierMask = [.command]
                viewMenu.addItem(alternate)
            }
        }
        viewMenuItem.submenu = viewMenu
        main.addItem(viewMenuItem)

        let windowMenuItem = NSMenuItem()
        let windowMenu = NSMenu(title: localized("Window"))
        windowMenu.addItem(
            NSMenuItem(title: localized("Close"), action: #selector(NSWindow.performClose(_:)), keyEquivalent: "w"))
        windowMenuItem.submenu = windowMenu
        main.addItem(windowMenuItem)

        NSApp.mainMenu = main
    }

    @objc private func reloadPage() { window.reload() }
    @objc private func zoomIn() { window.zoomIn() }
    @objc private func zoomOut() { window.zoomOut() }
    @objc private func resetZoom() { window.resetZoom() }
}

//
//  MenuBarController.swift
//  EeroDesktop · Dashboard_EERO
//
//  The menu bar item: status icon and lines, login item, Dock and icon options, Copy Diagnostics, About and Quit.
//

import AppKit
import DesktopCore
import ServiceManagement
import os

/// Owns the status item. It only displays a ``ConnectionStatus`` it is given; the app delegate decides when it changes.
@MainActor
final class MenuBarController: NSObject, NSMenuDelegate {
    private let appName: String
    private let openDashboard: () -> Void
    private let restartBackend: () -> Void
    private let isDashboardVisible: () -> Bool
    private let diagnostics: (ConnectionStatus) -> String
    private let checkForUpdates: () -> Void
    private lazy var shortcut = GlobalShortcut(onPress: toggleDashboard)
    private let toggleDashboard: @MainActor () -> Void
    private let notifications: StatusNotifications
    /// When the backend was last asked for the status (not when it last changed).
    private var lastChecked: Date?
    private let log = Logger(subsystem: "app.eero-dashboard.desktop", category: "menu")

    private let statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
    private let menu = NSMenu()
    private let loginItemEntry = NSMenuItem(title: localized("Launch at Login"), action: nil, keyEquivalent: "")
    private let dockEntry = NSMenuItem(title: localized("Show in Dock"), action: nil, keyEquivalent: "")
    private let shortcutEntry = NSMenuItem(
        title: localized("Global Shortcut ⌃⌥⌘E"), action: nil, keyEquivalent: "")
    private let notifyEntry = NSMenuItem(title: localized("Notify on Status Changes"), action: nil, keyEquivalent: "")
    private var status = ConnectionStatus.starting
    private var history = StatusHistory()
    /// While the menu is open it must not be rebuilt: that would close the submenu under the pointer.
    private var menuIsOpen = false
    private var rebuildWhenClosed = false
    private static let iconStyleKey = "menuBarIconStyle"
    private var iconStyle = MenuBarIconStyle(stored: UserDefaults.standard.string(forKey: MenuBarController.iconStyleKey))

    init(
        appName: String, openDashboard: @escaping () -> Void, restartBackend: @escaping () -> Void,
        isDashboardVisible: @escaping () -> Bool, diagnostics: @escaping (ConnectionStatus) -> String,
        checkForUpdates: @escaping () -> Void, toggleDashboard: @escaping @MainActor () -> Void,
        notifications: StatusNotifications
    ) {
        self.appName = appName
        self.openDashboard = openDashboard
        self.restartBackend = restartBackend
        self.isDashboardVisible = isDashboardVisible
        self.diagnostics = diagnostics
        self.checkForUpdates = checkForUpdates
        self.toggleDashboard = toggleDashboard
        self.notifications = notifications
        super.init()
        menu.delegate = self
        _ = shortcut  // restores the saved choice
        statusItem.menu = menu
        render()
    }

    /// Shows a new status: recolours the icon and rewrites the status lines at the top of the menu.
    func update(_ newStatus: ConnectionStatus) {
        guard newStatus != status else { return }
        status = newStatus
        history.record(newStatus)
        render()
    }

    /// Notes that the backend was just asked about the status, so the menu can say how fresh it is.
    func markChecked(at date: Date = Date()) { lastChecked = date }

    // MARK: - Rendering

    private func render() {
        let description = ([status.headline] + status.details).map(\.text).joined(separator: " ")
        statusItem.button?.image = StatusIcon.image(for: status.level, style: iconStyle, accessibilityDescription: description)
        statusItem.button?.toolTip = status.headline.text
        // With the Dock icon shown, a badge tells at a glance that something needs a look.
        applyDockBadge()
        if menuIsOpen {
            rebuildWhenClosed = true  // the icon already changed; the menu catches up when it closes
        } else {
            rebuildMenu()
        }
    }

    private func applyDockBadge() {
        NSApp.dockTile.badgeLabel = status.level == .issues || status.level == .disconnected ? "!" : nil
    }

    private func rebuildMenu() {
        menu.removeAllItems()

        let headline = NSMenuItem(title: status.headline.text, action: nil, keyEquivalent: "")
        headline.isEnabled = false
        headline.attributedTitle = NSAttributedString(
            string: status.headline.text, attributes: [.font: NSFont.menuFont(ofSize: 0).bold])
        menu.addItem(headline)
        for line in status.details {
            let item = NSMenuItem(title: line.text, action: nil, keyEquivalent: "")
            item.isEnabled = false
            item.indentationLevel = 1
            menu.addItem(item)
        }
        if let lastChecked {
            let item = NSMenuItem(
                title: localized("Checked %@", Self.timeOnly.string(from: lastChecked)), action: nil, keyEquivalent: "")
            item.isEnabled = false
            item.indentationLevel = 1
            menu.addItem(item)
        }
        menu.addItem(.separator())

        menu.addItem(action(localized("Open Dashboard"), #selector(openDashboardClicked)))
        menu.addItem(action(localized("Restart Backend"), #selector(restartBackendClicked)))
        menu.addItem(action(localized("Check for Updates…"), #selector(checkForUpdatesClicked)))
        menu.addItem(historyMenuItem())
        menu.addItem(.separator())

        loginItemEntry.action = #selector(toggleLoginItem)
        loginItemEntry.target = self
        menu.addItem(loginItemEntry)
        dockEntry.action = #selector(toggleDockIcon)
        dockEntry.target = self
        dockEntry.state = DockPreference.isShown() ? .on : .off
        menu.addItem(dockEntry)
        shortcutEntry.action = #selector(toggleShortcut)
        shortcutEntry.target = self
        shortcutEntry.state = shortcut.isEnabled ? .on : .off
        menu.addItem(shortcutEntry)
        notifyEntry.action = #selector(toggleNotifications)
        notifyEntry.target = self
        notifyEntry.state = notifications.isEnabled ? .on : .off
        menu.addItem(notifyEntry)
        menu.addItem(iconStyleMenuItem())
        menu.addItem(action(localized("Copy Diagnostics"), #selector(copyDiagnostics)))
        menu.addItem(action(localized("About %@", appName), #selector(showAbout)))
        menu.addItem(.separator())
        // The one way to quit. No key equivalent: Cmd+Q must never end the app by accident.
        menu.addItem(
            NSMenuItem(title: localized("Quit %@", appName), action: #selector(NSApplication.terminate(_:)), keyEquivalent: ""))
        refreshLoginItemState()
    }

    /// "Recent Changes" submenu: when the status last changed and to what. Informational: the entries do nothing.
    private func historyMenuItem() -> NSMenuItem {
        let submenu = NSMenu()
        if history.entries.isEmpty {
            let none = NSMenuItem(title: localized("No changes yet"), action: nil, keyEquivalent: "")
            none.isEnabled = false
            submenu.addItem(none)
        }
        for entry in history.entries {
            var title = Self.timeFormatter(for: entry.date).string(from: entry.date) + "  " + entry.status.headline.text
            if let reason = entry.status.details.first { title += ": " + reason.text }
            let item = NSMenuItem(title: title, action: nil, keyEquivalent: "")
            item.isEnabled = false
            item.image = StatusIcon.image(for: entry.status.level, style: iconStyle, accessibilityDescription: title)
            submenu.addItem(item)
        }
        let parent = NSMenuItem(title: localized("Recent Changes"), action: nil, keyEquivalent: "")
        parent.submenu = submenu
        return parent
    }

    private static let timeOnly: DateFormatter = {
        let formatter = DateFormatter()
        formatter.dateStyle = .none
        formatter.timeStyle = .short
        return formatter
    }()

    private static let dateAndTime: DateFormatter = {
        let formatter = DateFormatter()
        formatter.dateStyle = .short
        formatter.timeStyle = .short
        return formatter
    }()

    /// Time of day for today's changes, date and time for older ones.
    private static func timeFormatter(for date: Date) -> DateFormatter {
        Calendar.current.isDateInToday(date) ? timeOnly : dateAndTime
    }

    /// "Icon Style" submenu: each choice previews its own icon in the current status colour.
    private func iconStyleMenuItem() -> NSMenuItem {
        let submenu = NSMenu()
        for style in MenuBarIconStyle.allCases {
            let item = NSMenuItem(title: style.localizedTitle, action: #selector(selectIconStyle(_:)), keyEquivalent: "")
            item.target = self
            item.representedObject = style.rawValue
            item.state = style == iconStyle ? .on : .off
            item.image = StatusIcon.image(for: status.level, style: style, accessibilityDescription: style.localizedTitle)
            submenu.addItem(item)
        }
        let parent = NSMenuItem(title: localized("Icon Style"), action: nil, keyEquivalent: "")
        parent.submenu = submenu
        return parent
    }

    @objc private func selectIconStyle(_ sender: NSMenuItem) {
        iconStyle = MenuBarIconStyle(stored: sender.representedObject as? String)
        UserDefaults.standard.set(iconStyle.rawValue, forKey: Self.iconStyleKey)
        render()
    }

    private func action(_ title: String, _ selector: Selector) -> NSMenuItem {
        let item = NSMenuItem(title: title, action: selector, keyEquivalent: "")
        item.target = self
        return item
    }

    @objc private func openDashboardClicked() { openDashboard() }
    @objc private func restartBackendClicked() { restartBackend() }
    @objc private func checkForUpdatesClicked() { checkForUpdates() }

    /// Turns the show/hide shortcut on or off. If another app already uses the keys it stays off and says so.
    @objc private func toggleShortcut() {
        if shortcut.isEnabled {
            shortcut.disable()
        } else if !shortcut.enable() {
            let alert = NSAlert()
            alert.messageText = localized("The shortcut could not be turned on")
            alert.informativeText = localized("Another app already uses Control-Option-Command-E.")
            alert.runModal()
        }
        shortcutEntry.state = shortcut.isEnabled ? .on : .off
    }

    /// Turns status notifications on (after macOS has asked for permission) or off.
    @objc private func toggleNotifications() {
        if notifications.isEnabled {
            notifications.disable()
            notifyEntry.state = .off
            return
        }
        Task {
            if await !notifications.enable() {
                let alert = NSAlert()
                alert.messageText = localized("Notifications could not be turned on")
                alert.informativeText = localized(
                    "Allow notifications for this app in System Settings → Notifications, then try again.")
                if #available(macOS 14, *) { NSApp.activate() } else { NSApp.activate(ignoringOtherApps: true) }
                alert.runModal()
            }
            notifyEntry.state = notifications.isEnabled ? .on : .off
        }
    }

    /// Puts the diagnostics text on the clipboard. Nothing is sent anywhere.
    @objc private func copyDiagnostics() {
        let pasteboard = NSPasteboard.general
        pasteboard.clearContents()
        pasteboard.setString(diagnostics(status), forType: .string)
        log.info("Diagnostics copied to the clipboard")
    }

    // MARK: - About

    @objc private func showAbout() {
        let credits = NSMutableAttributedString(
            string:
                localized("A native macOS application for the eero Custom Dashboard.") + "\n"
                + localized(
                    "Independent open-source software. It is not affiliated with, endorsed by or sponsored by Amazon or eero. eero is a trademark of Amazon.com, Inc. or its affiliates."
                ) + "\n\n",
            attributes: [.font: NSFont.systemFont(ofSize: 11), .foregroundColor: NSColor.labelColor])
        credits.append(
            NSAttributedString(
                string: "github.com/EnricoFlammini/Dashboard_EERO",
                attributes: [
                    .font: NSFont.systemFont(ofSize: 11),
                    .link: URL(string: "https://github.com/EnricoFlammini/Dashboard_EERO")!,
                ]))
        let info = Bundle.main.infoDictionary ?? [:]
        let label = BuildLabel(
            build: info["CFBundleVersion"] as? String ?? "?", releaseBuild: info["EeroReleaseBuild"] as? String)
        NSApp.orderFrontStandardAboutPanel(options: [
            .applicationName: appName,
            .version: label.isRelease
                ? localized("build %@", label.number) : localized("build %@, test build", label.number),
            .credits: credits,
        ])
        if #available(macOS 14, *) {
            NSApp.activate()
        } else {
            NSApp.activate(ignoringOtherApps: true)
        }
    }

    // MARK: - Dock icon

    /// Switches between a Dock icon (regular app) and menu bar only (accessory app), and remembers the choice.
    @objc private func toggleDockIcon() {
        let show = !DockPreference.isShown()
        DockPreference.set(show, in: .standard)
        NSApp.setActivationPolicy(show ? .regular : .accessory)
        applyDockBadge()
        dockEntry.state = show ? .on : .off
        // Changing the activation policy can drop a visible window behind other apps: bring it back up.
        if isDashboardVisible() { openDashboard() }
    }

    // MARK: - Login item

    /// Registering needs a real app bundle; from `swift run` it fails, which is logged and ignored.
    @objc private func toggleLoginItem() {
        let service = SMAppService.mainApp
        Task {
            do {
                if service.status == .enabled {
                    try await service.unregister()
                } else if service.status == .requiresApproval {
                    SMAppService.openSystemSettingsLoginItems()  // the user must approve it there
                } else {
                    try service.register()
                }
            } catch {
                log.error("Login item change failed: \(error.localizedDescription, privacy: .public)")
            }
            refreshLoginItemState()
        }
    }

    private func refreshLoginItemState() {
        switch SMAppService.mainApp.status {
        case .enabled: loginItemEntry.state = .on
        case .requiresApproval: loginItemEntry.state = .mixed  // registered, waiting for the user in System Settings
        default: loginItemEntry.state = .off
        }
    }

    // MARK: - NSMenuDelegate

    /// Re-reads the login item each time the menu opens: the user may have changed it in System Settings.
    func menuWillOpen(_ menu: NSMenu) {
        rebuildMenu()  // always fresh when it opens: "today" in the history can change without a status change
        menuIsOpen = true
        // The user may have switched notifications off for this app in System Settings: show the truth.
        Task {
            await notifications.syncWithSystem()
            notifyEntry.state = notifications.isEnabled ? .on : .off
        }
    }

    func menuDidClose(_ menu: NSMenu) {
        menuIsOpen = false
        if rebuildWhenClosed {
            rebuildWhenClosed = false
            rebuildMenu()
        }
    }
}

extension NSFont {
    /// The same font in bold, for the status headline.
    fileprivate var bold: NSFont {
        NSFontManager.shared.convert(self, toHaveTrait: .boldFontMask)
    }
}

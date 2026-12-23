//
//  MenuBarController.swift
//  EeroDesktop · Dashboard_EERO
//
//  The menu bar item: traffic-light status icon, status lines, Launch at Login, About and Quit.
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
    private let log = Logger(subsystem: "app.eero-dashboard.desktop", category: "menu")

    private let statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
    private let menu = NSMenu()
    private let loginItemEntry = NSMenuItem(title: "Launch at Login", action: nil, keyEquivalent: "")
    private var status = ConnectionStatus.starting

    init(appName: String, openDashboard: @escaping () -> Void, restartBackend: @escaping () -> Void) {
        self.appName = appName
        self.openDashboard = openDashboard
        self.restartBackend = restartBackend
        super.init()
        menu.delegate = self
        statusItem.menu = menu
        render()
    }

    /// Shows a new status: recolours the icon and rewrites the status lines at the top of the menu.
    func update(_ newStatus: ConnectionStatus) {
        guard newStatus != status else { return }
        status = newStatus
        render()
    }

    // MARK: - Rendering

    private func render() {
        let description = ([status.headline] + status.details).joined(separator: " ")
        statusItem.button?.image = StatusIcon.image(for: status.level, accessibilityDescription: description)
        statusItem.button?.toolTip = status.headline
        rebuildMenu()
    }

    private func rebuildMenu() {
        menu.removeAllItems()

        let headline = NSMenuItem(title: status.headline, action: nil, keyEquivalent: "")
        headline.isEnabled = false
        headline.attributedTitle = NSAttributedString(
            string: status.headline, attributes: [.font: NSFont.menuFont(ofSize: 0).bold])
        menu.addItem(headline)
        for line in status.details {
            let item = NSMenuItem(title: line, action: nil, keyEquivalent: "")
            item.isEnabled = false
            item.indentationLevel = 1
            menu.addItem(item)
        }
        menu.addItem(.separator())

        menu.addItem(action("Open Dashboard", #selector(openDashboardClicked)))
        menu.addItem(action("Restart Backend", #selector(restartBackendClicked)))
        menu.addItem(.separator())

        loginItemEntry.action = #selector(toggleLoginItem)
        loginItemEntry.target = self
        menu.addItem(loginItemEntry)
        menu.addItem(action("About \(appName)", #selector(showAbout)))
        menu.addItem(.separator())
        menu.addItem(NSMenuItem(title: "Quit \(appName)", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q"))
        refreshLoginItemState()
    }

    private func action(_ title: String, _ selector: Selector) -> NSMenuItem {
        let item = NSMenuItem(title: title, action: selector, keyEquivalent: "")
        item.target = self
        return item
    }

    @objc private func openDashboardClicked() { openDashboard() }
    @objc private func restartBackendClicked() { restartBackend() }

    // MARK: - About

    @objc private func showAbout() {
        let credits = NSMutableAttributedString(
            string:
                "A native macOS shell for the eero Custom Dashboard.\nUnofficial: not affiliated with or endorsed by Amazon eero.\n\n",
            attributes: [.font: NSFont.systemFont(ofSize: 11), .foregroundColor: NSColor.labelColor])
        credits.append(
            NSAttributedString(
                string: "github.com/EnricoFlammini/Dashboard_EERO",
                attributes: [
                    .font: NSFont.systemFont(ofSize: 11),
                    .link: URL(string: "https://github.com/EnricoFlammini/Dashboard_EERO")!,
                ]))
        NSApp.orderFrontStandardAboutPanel(options: [
            .applicationName: appName,
            .credits: credits,
        ])
        if #available(macOS 14, *) {
            NSApp.activate()
        } else {
            NSApp.activate(ignoringOtherApps: true)
        }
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
    func menuWillOpen(_ menu: NSMenu) { refreshLoginItemState() }
}

extension NSFont {
    /// The same font in bold, for the status headline.
    fileprivate var bold: NSFont {
        NSFontManager.shared.convert(self, toHaveTrait: .boldFontMask)
    }
}

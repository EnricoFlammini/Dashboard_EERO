//
//  StatusNotifications.swift
//  EeroDesktop · Dashboard_EERO
//
//  Optional macOS notifications when the connection gets worse or recovers. Off by default.
//

import DesktopCore
import Foundation
import UserNotifications
import os

/// Sends the notices that ``StatusNotifier`` decides on, if the user turned notifications on from the menu.
///
/// The choice is saved in ``NotificationPreference``. Turning it on asks macOS for permission; if the user says no, the
/// choice stays off. The app only shows a banner: nothing leaves the Mac.
@MainActor
final class StatusNotifications: NSObject, UNUserNotificationCenterDelegate {
    private let appName: String
    private let onOpen: @MainActor () -> Void
    private let log = Logger(subsystem: "app.eero-dashboard.desktop", category: "notifications")

    /// - Parameter onOpen: what a click on a banner does (show the dashboard window).
    init(appName: String, onOpen: @escaping @MainActor () -> Void) {
        self.appName = appName
        self.onOpen = onOpen
        super.init()
    }

    var isEnabled: Bool { NotificationPreference.isEnabled() }

    /// Notifications need a real app bundle: a `swift run` build has none and would crash in the system call.
    private var isAvailable: Bool { Bundle.main.bundleURL.pathExtension == "app" }

    /// Lets banners show while the dashboard window is in front, and makes a click open the window.
    func start() {
        guard isAvailable else { return }
        UNUserNotificationCenter.current().delegate = self
    }

    /// Turns the choice on after asking macOS for permission. Returns false (and stays off) if it is not allowed.
    func enable() async -> Bool {
        guard isAvailable else { return false }
        do {
            let allowed = try await UNUserNotificationCenter.current().requestAuthorization(options: [.alert])
            NotificationPreference.set(allowed)
            return allowed
        } catch {
            log.error("Notification permission request failed: \(error.localizedDescription, privacy: .public)")
            return false
        }
    }

    func disable() {
        NotificationPreference.set(false)
    }

    /// If the user switched notifications off for this app in System Settings, the menu must not keep saying "on".
    func syncWithSystem() async {
        guard isAvailable, isEnabled else { return }
        let settings = await UNUserNotificationCenter.current().notificationSettings()
        if settings.authorizationStatus == .denied { NotificationPreference.set(false) }
    }

    /// Shows a banner for `notice`, in the user's language. Does nothing while the choice is off.
    func post(_ notice: StatusNotice) {
        guard isEnabled, isAvailable else { return }
        let content = UNMutableNotificationContent()
        content.title = appName
        switch notice.kind {
        case .problem:
            content.subtitle = notice.status.headline.text
            content.body = notice.status.details.first?.text ?? ""
        case .recovered:
            content.subtitle = localized("Back to normal")
            content.body = notice.status.headline.text
        }
        // One identifier: a new notice replaces the last, so "Not connected" does not stay next to "Back to normal".
        let request = UNNotificationRequest(identifier: "status", content: content, trigger: nil)
        UNUserNotificationCenter.current().add(request) { [log] error in
            if let error { log.error("Could not show a notification: \(error.localizedDescription, privacy: .public)") }
        }
    }

    // MARK: - UNUserNotificationCenterDelegate (called on a background queue)

    /// Without this, macOS shows no banner while the app is active, which it is whenever its window is in front.
    nonisolated func userNotificationCenter(
        _ center: UNUserNotificationCenter, willPresent notification: UNNotification
    ) async -> UNNotificationPresentationOptions {
        [.banner, .list]
    }

    nonisolated func userNotificationCenter(
        _ center: UNUserNotificationCenter, didReceive response: UNNotificationResponse
    ) async {
        await MainActor.run { onOpen() }
    }
}

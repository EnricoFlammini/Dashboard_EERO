//
//  GlobalShortcut.swift
//  EeroDesktop · Dashboard_EERO
//
//  An optional system-wide shortcut (Control-Option-Command-E) that shows or hides the dashboard window.
//

import AppKit
import Carbon.HIToolbox
import os

/// Registers and unregisters one global hot key. Off by default: a system-wide shortcut takes the keys away from every
/// other app, so the user turns it on from the menu. Needs no permission (it is not a key logger).
@MainActor
final class GlobalShortcut {
    private static let storageKey = "globalShortcutEnabled"
    /// What the shortcut does; set once by the owner. The Carbon callback below cannot capture anything.
    static var onPress: (@MainActor () -> Void)?

    private let log = Logger(subsystem: "app.eero-dashboard.desktop", category: "shortcut")
    private var hotKey: EventHotKeyRef?
    private var handler: EventHandlerRef?

    var isEnabled: Bool { hotKey != nil }

    /// The saved choice: on if the user turned it on and it could be registered.
    init(onPress: @escaping @MainActor () -> Void) {
        Self.onPress = onPress
        guard UserDefaults.standard.bool(forKey: Self.storageKey) else { return }
        // A failure here must not change the saved choice: an older copy that is still quitting during an update, or
        // an app that grabbed the keys first at login, would switch it off for good. Try once more a little later.
        if !enable(remember: false) {
            Task {
                try? await Task.sleep(for: .seconds(8))
                _ = enable(remember: false)
            }
        }
    }

    /// Turns the shortcut on. Returns false (and stays off) if another app already uses the keys.
    /// - Parameter remember: save the choice (a click by the user); false when restoring a saved choice at launch.
    @discardableResult
    func enable(remember: Bool = true) -> Bool {
        guard hotKey == nil else { return true }
        var eventType = EventTypeSpec(eventClass: OSType(kEventClassKeyboard), eventKind: UInt32(kEventHotKeyPressed))
        if handler == nil {
            let status = InstallEventHandler(
                GetApplicationEventTarget(),
                { _, _, _ in
                    DispatchQueue.main.async { MainActor.assumeIsolated { GlobalShortcut.onPress?() } }
                    return noErr
                }, 1, &eventType, nil, &handler)
            guard status == noErr else {
                log.error("Could not install the shortcut handler (status \(status, privacy: .public))")
                return false
            }
        }
        let id = EventHotKeyID(signature: OSType(0x6572_4448), id: 1)  // 'erDH'
        let status = RegisterEventHotKey(
            UInt32(kVK_ANSI_E), UInt32(controlKey | optionKey | cmdKey), id, GetApplicationEventTarget(), 0, &hotKey)
        guard status == noErr else {
            hotKey = nil
            log.error("Shortcut not registered (status \(status, privacy: .public)): the keys are probably taken")
            if remember { UserDefaults.standard.set(false, forKey: Self.storageKey) }
            return false
        }
        if remember { UserDefaults.standard.set(true, forKey: Self.storageKey) }
        return true
    }

    /// Turns the shortcut off and remembers it. The event handler stays installed: it only ever sees our own hot key.
    func disable() {
        if let hotKey { UnregisterEventHotKey(hotKey) }
        hotKey = nil
        UserDefaults.standard.set(false, forKey: Self.storageKey)
    }
}

//
//  DockPreference.swift
//  DesktopCore · Dashboard_EERO
//
//  Whether the app shows an icon in the Dock, remembered between launches.
//

import Foundation

/// The "Show in Dock" choice. Shown by default; hiding it leaves only the menu bar icon.
public enum DockPreference {
    public static let key = "showInDock"

    /// `true` unless the user switched it off.
    public static func isShown(in defaults: UserDefaults = .standard) -> Bool {
        defaults.object(forKey: key) as? Bool ?? true
    }

    /// Saves the choice; the caller applies it (the activation policy lives in the app target, not here).
    public static func set(_ shown: Bool, in defaults: UserDefaults = .standard) {
        defaults.set(shown, forKey: key)
    }
}

//
//  MenuBarIconStyle.swift
//  DesktopCore · Dashboard_EERO
//
//  The menu bar icon designs the user can choose between, and how the choice is stored.
//

import Foundation

/// Which picture the menu bar icon uses. All of them carry the same status badge.
public enum MenuBarIconStyle: String, CaseIterable, Sendable {
    /// A Wi-Fi router glyph.
    case router
    /// A wide eero unit whose LED shows the status.
    case eero
    /// A squarer eero unit whose LED shows the status.
    case eeroSquare

    /// Used on first launch and whenever the stored preference can't be read.
    public static let defaultStyle = MenuBarIconStyle.eero

    /// The name shown in the Icon Style menu.
    public var title: String {
        switch self {
        case .router: "Router"
        case .eero: "Eero"
        case .eeroSquare: "Eero (square)"
        }
    }

    /// Reads a stored preference; a missing or unknown value (for example from a newer version) falls back to the default.
    public init(stored rawValue: String?) {
        self = rawValue.flatMap(MenuBarIconStyle.init(rawValue:)) ?? .defaultStyle
    }
}

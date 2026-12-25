//
//  DockPreferenceTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  The Dock choice defaults to shown and remembers what the user picks.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Dock preference")
struct DockPreferenceTests {
    private func freshDefaults() throws -> UserDefaults {
        let name = "DockPreferenceTests-\(UUID().uuidString)"
        let defaults = try #require(UserDefaults(suiteName: name))
        defaults.removePersistentDomain(forName: name)
        return defaults
    }

    @Test func shownUntilTheUserSaysOtherwise() throws {
        #expect(DockPreference.isShown(in: try freshDefaults()))
    }

    @Test func remembersBothChoices() throws {
        let defaults = try freshDefaults()
        DockPreference.set(false, in: defaults)
        #expect(!DockPreference.isShown(in: defaults))
        DockPreference.set(true, in: defaults)
        #expect(DockPreference.isShown(in: defaults))
    }
}

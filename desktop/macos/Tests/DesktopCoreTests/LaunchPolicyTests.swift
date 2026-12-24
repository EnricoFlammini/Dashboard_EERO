//
//  LaunchPolicyTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  The rule for when the window opens at launch.
//

import Testing

@testable import DesktopCore

@Suite("Launch policy")
struct LaunchPolicyTests {
    private let summary = SummaryResult.unavailable  // not consulted unless health is good

    @Test func quietWhenSignedInAndHealthy() {
        let health = BackendHealth(status: "healthy", isAuthenticated: true)
        #expect(LaunchPolicy.showsWindow(health: health, summary: .unavailable) == false)
    }

    @Test(arguments: ["maintenance", "error"])
    func showsWindowWhenNotHealthy(status: String) {
        let health = BackendHealth(status: status, isAuthenticated: true)
        #expect(LaunchPolicy.showsWindow(health: health, summary: summary) == true)
    }

    @Test func showsWindowWhenNoEeroAccountIsSaved() {
        let health = BackendHealth(status: "healthy", isAuthenticated: false)
        #expect(LaunchPolicy.showsWindow(health: health, summary: summary) == true)
    }

    @Test func showsWindowWhenHealthCannotBeRead() {
        #expect(LaunchPolicy.showsWindow(health: nil, summary: summary) == true)
    }

    @Test func showsWindowWhenLocalLoginIsRequired() {
        let health = BackendHealth(status: "healthy", isAuthenticated: true)
        #expect(LaunchPolicy.showsWindow(health: health, summary: .needsLogin) == true)
    }
}

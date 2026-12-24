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

    private func network(name: String? = "Home", nodes: Int = 2, cloud: String = "connected") -> SummaryResult {
        .summary(
            NetworkSummary(
                networkName: name, internet: "online", cloudStatus: cloud, mesh: .init(nodesOnline: nodes, nodesTotal: nodes)))
    }

    @Test func showsWindowWhenTheSavedEeroLoginHasExpired() {
        let health = BackendHealth(status: "healthy", isAuthenticated: true)
        #expect(LaunchPolicy.showsWindow(health: health, summary: network(cloud: "unauthorized")) == true)
        #expect(LaunchPolicy.showsWindow(health: health, summary: network(name: nil, nodes: 0, cloud: "unauthorized")) == true)
    }

    @Test func staysQuietWhenOnlyTheCloudIsUnreachable() {
        // Nothing the user can do in the window about an outage.
        let health = BackendHealth(status: "healthy", isAuthenticated: true)
        #expect(LaunchPolicy.showsWindow(health: health, summary: network(cloud: "unreachable")) == false)
    }

    @Test func waitsForTheFirstPollBeforeDeciding() {
        #expect(LaunchPolicy.isSettled(network(name: nil, nodes: 0, cloud: "connected")) == false)
        #expect(LaunchPolicy.isSettled(network(name: "", nodes: 0, cloud: "unknown")) == false)
        #expect(LaunchPolicy.isSettled(.unavailable) == false)
    }

    @Test func settlesOnDataOrOnAKnownProblem() {
        #expect(LaunchPolicy.isSettled(network()) == true)
        #expect(LaunchPolicy.isSettled(network(name: nil, nodes: 0, cloud: "unauthorized")) == true)
        #expect(LaunchPolicy.isSettled(network(name: nil, nodes: 0, cloud: "unreachable")) == true)
        #expect(LaunchPolicy.isSettled(.needsLogin) == true)
    }
}

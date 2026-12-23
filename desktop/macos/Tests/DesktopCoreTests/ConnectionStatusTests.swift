//
//  ConnectionStatusTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests for the traffic-light rules and for decoding the backend's JSON.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Connection status")
struct ConnectionStatusTests {
    private let healthy = BackendHealth(status: "healthy", isAuthenticated: true)

    private static func network(
        internet: String = "online", cloud: String = "connected", stale: Bool = false, score: Int? = 98, online: Int = 3,
        total: Int = 3
    ) -> SummaryResult {
        .summary(
            NetworkSummary(
                networkName: "Home", internet: internet, cloudStatus: cloud, dataStale: stale, healthScore: score,
                mesh: .init(nodesOnline: online, nodesTotal: total)))
    }

    @Test func anEmptyCacheIsNotAnOutage() {
        let empty = SummaryResult.summary(
            NetworkSummary(
                networkName: "", internet: "offline", cloudStatus: "connected", mesh: .init(nodesOnline: 0, nodesTotal: 0)))
        #expect(StatusEvaluator.evaluate(health: healthy, summary: empty).level == .unknown)
        let unreachable = SummaryResult.summary(
            NetworkSummary(
                networkName: "", internet: "offline", cloudStatus: "unreachable", mesh: .init(nodesOnline: 0, nodesTotal: 0)))
        #expect(StatusEvaluator.evaluate(health: healthy, summary: unreachable).level == .issues)
    }

    @Test func greenWhenEverythingWorks() {
        let status = StatusEvaluator.evaluate(health: healthy, summary: Self.network())
        #expect(status.level == .connected)
        #expect(status.headline == .connectedNamed("Home"))
    }

    @Test func redWhenTheBackendIsDown() {
        #expect(StatusEvaluator.evaluate(health: nil, summary: .unavailable).level == .disconnected)
        #expect(
            StatusEvaluator.evaluate(health: .init(status: "error", isAuthenticated: false), summary: .unavailable).level
                == .disconnected)
    }

    @Test func redWhenTheInternetIsOffline() {
        #expect(StatusEvaluator.evaluate(health: healthy, summary: Self.network(internet: "offline")).level == .disconnected)
    }

    @Test(arguments: [
        Self.network(cloud: "unreachable"), Self.network(cloud: "unauthorized"), Self.network(stale: true),
        Self.network(score: 79),
        Self.network(online: 2, total: 3),
    ])
    func yellowForEachKindOfProblem(summary: SummaryResult) {
        let status = StatusEvaluator.evaluate(health: healthy, summary: summary)
        #expect(status.level == .issues)
        #expect(!status.details.isEmpty)
    }

    @Test func healthScoreAtTheThresholdIsFine() {
        #expect(StatusEvaluator.evaluate(health: healthy, summary: Self.network(score: 80)).level == .connected)
    }

    @Test func yellowWhileMaintainingOrSignedOut() {
        #expect(
            StatusEvaluator.evaluate(health: .init(status: "maintenance", isAuthenticated: true), summary: .unavailable).level
                == .issues)
        #expect(
            StatusEvaluator.evaluate(health: .init(status: "healthy", isAuthenticated: false), summary: .unavailable).level
                == .issues)
    }

    @Test func greyWhenTheSummaryIsNotAvailable() {
        #expect(StatusEvaluator.evaluate(health: healthy, summary: .unavailable).level == .unknown)
        #expect(StatusEvaluator.evaluate(health: healthy, summary: .needsLogin).level == .unknown)
    }

    @Test func decodesTheRealJSONShapes() throws {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        let health = try decoder.decode(
            BackendHealth.self, from: Data(#"{"status":"healthy","is_authenticated":true,"version":"1.8.2"}"#.utf8))
        #expect(health == healthy)
        let summary = try decoder.decode(
            NetworkSummary.self,
            from: Data(
                #"{"status":"success","network_name":"Home","internet":"online","cloud_status":"connected","data_stale":false,"health_score":98,"mesh":{"nodes_online":3,"nodes_total":3}}"#
                    .utf8))
        #expect(summary.mesh.nodesTotal == 3)
        #expect(summary.healthScore == 98)
    }
}

@Suite("Preferred language")
struct PreferredLanguageTests {
    @Test func picksTheFirstSupportedLanguage() {
        #expect(PreferredLanguage.webLanguage(from: ["it-IT", "en-US"]) == "it")
        #expect(PreferredLanguage.webLanguage(from: ["ja-JP", "pt_BR", "en"]) == "pt")
        #expect(PreferredLanguage.webLanguage(from: ["ja-JP", "ko"]) == nil)
        #expect(PreferredLanguage.webLanguage(from: []) == nil)
    }
}

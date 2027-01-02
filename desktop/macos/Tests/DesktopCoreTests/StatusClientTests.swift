//
//  StatusClientTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests how StatusClient turns HTTP answers into statuses, using a stubbed URLSession.
//

import Foundation
import Testing

@testable import DesktopCore

/// Answers every request from a closure, so no server is needed.
final class StubProtocol: URLProtocol, @unchecked Sendable {
    nonisolated(unsafe) static var responder: (@Sendable (URLRequest) -> (Int, String))?

    override class func canInit(with request: URLRequest) -> Bool { true }
    override class func canonicalRequest(for request: URLRequest) -> URLRequest { request }

    override func startLoading() {
        let (status, body) = Self.responder?(request) ?? (500, "")
        let response = HTTPURLResponse(url: request.url!, statusCode: status, httpVersion: nil, headerFields: nil)!
        client?.urlProtocol(self, didReceive: response, cacheStoragePolicy: .notAllowed)
        client?.urlProtocol(self, didLoad: Data(body.utf8))
        client?.urlProtocolDidFinishLoading(self)
    }

    override func stopLoading() {}
}

/// Collects values from the stub's background thread.
final class TokenLog: @unchecked Sendable {
    private let lock = NSLock()
    private var storage: [String?] = []
    var values: [String?] { lock.withLock { storage } }
    func record(_ value: String?) { lock.withLock { storage.append(value) } }
}

@Suite("Status client", .serialized)
struct StatusClientTests {
    private func client(_ responder: @escaping @Sendable (URLRequest) -> (Int, String)) -> StatusClient {
        StubProtocol.responder = responder
        let configuration = URLSessionConfiguration.ephemeral
        configuration.protocolClasses = [StubProtocol.self]
        let running = BackendController.Running(port: 1, token: "tok", portChanged: false)
        return StatusClient(running: running, session: URLSession(configuration: configuration))
    }

    private let health = #"{"status":"healthy","is_authenticated":true}"#
    private let summary =
        #"{"network_name":"Home","internet":"online","cloud_status":"connected","data_stale":false,"health_score":99,"mesh":{"nodes_online":2,"nodes_total":2}}"#

    @Test func greenWhenBothAnswersAreGood() async {
        let status = await client { $0.url!.path.hasSuffix("health") ? (200, self.health) : (200, self.summary) }.fetch()
        #expect(status.level == .connected)
    }

    @Test func staysQuietWhenSignedInAndHealthy() async {
        let quiet = await client { $0.url!.path.hasSuffix("health") ? (200, self.health) : (200, self.summary) }
            .showsWindowAtLaunch()
        #expect(quiet == false)
    }

    @Test func showsTheWindowWhenNotSignedInOrBackendUnreadable() async {
        let signedOut = #"{"status":"healthy","is_authenticated":false}"#
        #expect(await client { _ in (200, signedOut) }.showsWindowAtLaunch() == true)
        #expect(await client { _ in (500, "oops") }.showsWindowAtLaunch() == true)
    }

    @Test func showsTheWindowWhenLocalLoginIsRequired() async {
        let needs = await client { $0.url!.path.hasSuffix("health") ? (200, self.health) : (401, "") }.showsWindowAtLaunch()
        #expect(needs == true)
    }

    @Test func sendsTheTokenOnEveryRequest() async {
        let tokens = TokenLog()
        _ = await client { request in
            tokens.record(request.value(forHTTPHeaderField: "X-Desktop-Token"))
            return (200, self.health)
        }.fetch()
        #expect(!tokens.values.isEmpty)
        #expect(tokens.values.allSatisfy { $0 == "tok" })
    }

    @Test func loginRequiredMeansGrey() async {
        let status = await client { $0.url!.path.hasSuffix("health") ? (200, self.health) : (401, "{}") }.fetch()
        #expect(status.level == .unknown)
    }

    @Test func garbageMeansGreyAndADeadBackendMeansRed() async {
        let garbage = await client { $0.url!.path.hasSuffix("health") ? (200, self.health) : (200, "not json") }.fetch()
        #expect(garbage.level == .unknown)
        let down = await client { _ in (500, "") }.fetch()
        #expect(down.level == .disconnected)
    }

    private let emptyCache =
        #"{"network_name":"","internet":"offline","cloud_status":"connected","data_stale":false,"mesh":{"nodes_online":0,"nodes_total":0}}"#
    private let expired =
        #"{"network_name":"","internet":"offline","cloud_status":"unauthorized","data_stale":true,"mesh":{"nodes_online":0,"nodes_total":0}}"#

    @Test func waitsForTheFirstPollThenOpensForAnExpiredLogin() async {
        let summaryCalls = Counter()
        let shows = await client {
            if $0.url!.path.hasSuffix("health") { return (200, self.health) }
            return (200, summaryCalls.next() < 3 ? self.emptyCache : self.expired)  // the first poll fails later
        }.showsWindowAtLaunch(settleTimeout: .seconds(5), pollInterval: .milliseconds(10))
        #expect(shows == true)
        #expect(summaryCalls.count == 3)
    }

    @Test func staysQuietOnceTheFirstPollBringsData() async {
        let summaryCalls = Counter()
        let shows = await client {
            if $0.url!.path.hasSuffix("health") { return (200, self.health) }
            return (200, summaryCalls.next() < 2 ? self.emptyCache : self.summary)
        }.showsWindowAtLaunch(settleTimeout: .seconds(5), pollInterval: .milliseconds(10))
        #expect(shows == false)
    }

    @Test func givesUpWaitingAndStaysQuietIfNothingEverArrives() async {
        let shows = await client { $0.url!.path.hasSuffix("health") ? (200, self.health) : (200, self.emptyCache) }
            .showsWindowAtLaunch(settleTimeout: .milliseconds(100), pollInterval: .milliseconds(10))
        #expect(shows == false)
    }

    @Test func speedTestRunningIsReadFromTheBackend() async {
        #expect(await client { _ in (200, #"{"is_running":true}"#) }.isSpeedTestRunning() == true)
        #expect(await client { _ in (200, #"{"is_running":false}"#) }.isSpeedTestRunning() == false)
    }

    @Test func speedTestAnswerIsUnknownWhenTheBackendDoesNotSay() async {
        #expect(await client { _ in (401, "{}") }.isSpeedTestRunning() == nil)
        #expect(await client { _ in (200, "not json") }.isSpeedTestRunning() == nil)
    }
}

/// Counts calls from the stub's background thread.
final class Counter: @unchecked Sendable {
    private let lock = NSLock()
    private var value = 0
    var count: Int { lock.withLock { value } }
    /// Counts this call and returns how many calls there have been, including this one.
    func next() -> Int {
        lock.withLock {
            value += 1; return value
        }
    }
}

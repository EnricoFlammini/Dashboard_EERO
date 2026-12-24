//
//  CrashRestartPolicyTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  When the backend is started again after it dies, and when to stop trying.
//

import Testing

@testable import DesktopCore

@Suite("Crash restart policy")
struct CrashRestartPolicyTests {
    private let t0 = ContinuousClock.now

    @Test func restartsAfterGrowingPausesThenGivesUp() {
        var policy = CrashRestartPolicy()
        policy.backendStarted(at: t0)
        #expect(policy.backendDied(at: t0 + .seconds(2)) == .seconds(1))
        policy.backendStarted(at: t0 + .seconds(4))
        #expect(policy.backendDied(at: t0 + .seconds(6)) == .seconds(5))
        policy.backendStarted(at: t0 + .seconds(12))
        #expect(policy.backendDied(at: t0 + .seconds(14)) == .seconds(15))
        policy.backendStarted(at: t0 + .seconds(30))
        #expect(policy.backendDied(at: t0 + .seconds(32)) == nil)
    }

    @Test func aBackendThatRanForAWhileGetsAFreshAllowance() {
        var policy = CrashRestartPolicy()
        policy.backendStarted(at: t0)
        _ = policy.backendDied(at: t0 + .seconds(1))
        _ = policy.backendDied(at: t0 + .seconds(2))
        policy.backendStarted(at: t0 + .seconds(10))
        #expect(policy.backendDied(at: t0 + .seconds(10) + .seconds(61)) == .seconds(1))
    }

    @Test func restartingByHandStartsTheAllowanceOver() {
        var policy = CrashRestartPolicy()
        policy.backendStarted(at: t0)
        for second in 1...3 { _ = policy.backendDied(at: t0 + .seconds(second)) }
        #expect(policy.backendDied(at: t0 + .seconds(4)) == nil)
        policy.userRestarted()
        #expect(policy.backendDied(at: t0 + .seconds(5)) == .seconds(1))
    }

    @Test func aRetryThatFailsToStartCountsAndNeverResetsTheAllowance() {
        var policy = CrashRestartPolicy()
        policy.backendStarted(at: t0)
        #expect(policy.backendDied(at: t0 + .seconds(90)) == .seconds(1))  // ran long enough: fresh allowance
        // The retries keep failing, however slowly: no "ran for a while" credit.
        #expect(policy.startFailed(at: t0 + .seconds(200)) == .seconds(5))
        #expect(policy.startFailed(at: t0 + .seconds(400)) == .seconds(15))
        #expect(policy.startFailed(at: t0 + .seconds(800)) == nil)
    }
}

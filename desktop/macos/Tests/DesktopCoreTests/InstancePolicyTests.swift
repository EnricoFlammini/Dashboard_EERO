//
//  InstancePolicyTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Which copy of the app stays when more than one is open.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Single instance policy")
struct InstancePolicyTests {
    private func copy(_ pid: pid_t, _ version: String = "1.8.4", build: String = "15", started: TimeInterval = 0) -> AppInstance {
        AppInstance(
            processIdentifier: pid, version: version, build: build, startedAt: Date(timeIntervalSince1970: started))
    }

    @Test func aloneItJustStarts() {
        #expect(InstancePolicy.decide(mine: copy(1), others: []) == .takeOver(from: []))
    }

    @Test func theSameVersionOpenedLastTakesOver() {
        let old = copy(1, started: 10)
        #expect(InstancePolicy.decide(mine: copy(2, started: 20), others: [old]) == .takeOver(from: [old]))
    }

    @Test func aNewerVersionStaysEvenIfOpenedFirst() {
        let newer = copy(1, "1.8.10", started: 10)
        #expect(InstancePolicy.decide(mine: copy(2, "1.8.9", started: 20), others: [newer]) == .yield(to: newer))
        let newerBuild = copy(1, build: "16", started: 10)
        #expect(InstancePolicy.decide(mine: copy(2, build: "9", started: 20), others: [newerBuild]) == .yield(to: newerBuild))
    }

    @Test func itYieldsToTheNewestOfSeveral() {
        let others = [copy(1, "1.8.5"), copy(2, "1.9.0"), copy(3, "1.8.3")]
        #expect(InstancePolicy.decide(mine: copy(4, started: 5), others: others) == .yield(to: others[1]))
    }

    /// Copies that start together each decide alone: exactly one must stay, or none would be left.
    @Test func exactlyOneStaysWhenAllDecideAtOnce() {
        let all = [copy(1), copy(2), copy(3)]
        let staying = all.filter { mine in
            if case .takeOver = InstancePolicy.decide(mine: mine, others: all.filter { $0 != mine }) { return true }
            return false
        }
        #expect(staying.count == 1)
    }
}

//
//  PollScheduleTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  How often the status is polled.
//

import Testing

@testable import DesktopCore

@Suite("Poll schedule")
struct PollScheduleTests {
    @Test func calmWhenAllIsWell() {
        #expect(PollSchedule.interval(after: .connected, quickPolling: false) == .seconds(15))
        #expect(PollSchedule.interval(after: .issues, quickPolling: false) == .seconds(15))
    }

    @Test func quickWhileDisconnected() {
        #expect(PollSchedule.interval(after: .disconnected, quickPolling: false) == .seconds(5))
    }

    @Test func quickRightAfterWake() {
        #expect(PollSchedule.interval(after: .connected, quickPolling: true) == .seconds(5))
    }
}

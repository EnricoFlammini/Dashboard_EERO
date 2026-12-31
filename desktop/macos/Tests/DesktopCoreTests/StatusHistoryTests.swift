//
//  StatusHistoryTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests which status changes the menu's history lists.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Status history")
struct StatusHistoryTests {
    private let green = ConnectionStatus(level: .connected, headline: .connected)
    private let yellow = ConnectionStatus(level: .issues, headline: .connectedWithIssues, details: [.nodesOffline(1, of: 3)])
    private let red = ConnectionStatus(level: .disconnected, headline: .notConnected)

    @Test func startsEmptyAndIgnoresStarting() {
        var history = StatusHistory()
        history.record(.starting)
        #expect(history.entries.isEmpty)
    }

    @Test func listsChangesNewestFirst() {
        var history = StatusHistory()
        history.record(green, at: Date(timeIntervalSince1970: 1))
        history.record(yellow, at: Date(timeIntervalSince1970: 2))
        history.record(red, at: Date(timeIntervalSince1970: 3))
        #expect(history.entries.map(\.status.level) == [.disconnected, .issues, .connected])
    }

    @Test func repeatsAndDetailOnlyChangesAreNotListed() {
        var history = StatusHistory()
        history.record(yellow)
        history.record(yellow)
        var moreDetail = yellow
        moreDetail.details = [.nodesOffline(2, of: 3)]
        history.record(moreDetail)
        #expect(history.entries.count == 1)
    }

    @Test func keepsOnlyTheLatestEntries() {
        var history = StatusHistory(limit: 2)
        for status in [green, yellow, red, green] { history.record(status) }
        #expect(history.entries.count == 2)
        #expect(history.entries.first?.status.level == .connected)
    }

    @Test func aNewKindOfReasonIsListed() {
        var history = StatusHistory()
        history.record(yellow)
        var other = yellow
        other.details = [.cloudUnreachable]
        history.record(other)
        #expect(history.entries.count == 2)
    }
}

//
//  StatusNotifierTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests when a status change deserves a notification, and that the choice is off by default.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Status notifier")
struct StatusNotifierTests {
    private let connected = ConnectionStatus(level: .connected, headline: .connected)
    private let issues = ConnectionStatus(level: .issues, headline: .connectedWithIssues, details: [.nodesOffline(1, of: 3)])
    private let down = ConnectionStatus(level: .disconnected, headline: .notConnected, details: [.noInternet(network: nil)])

    /// Feeds each status twice, the way two polls in a row would, and collects what comes back.
    private func settle(_ notifier: inout StatusNotifier, _ statuses: [ConnectionStatus]) -> [StatusNotice] {
        statuses.flatMap { [$0, $0] }.compactMap { notifier.observe($0) }
    }

    @Test func startingTheAppNeverNotifies() {
        var notifier = StatusNotifier()
        #expect(settle(&notifier, [issues]).isEmpty)
        var other = StatusNotifier()
        #expect(settle(&other, [connected]).isEmpty)
    }

    @Test func aLevelNeedsTwoReadingsInARow() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected])
        #expect(notifier.observe(down) == nil)  // one reading: not yet
        #expect(notifier.observe(connected) == nil)  // gone again: a blip, never announced
        #expect(notifier.observe(connected) == nil)
    }

    @Test func gettingWorseNotifiesOnceAndRecoveryFollows() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected])
        #expect(notifier.observe(issues) == nil)
        #expect(notifier.observe(issues) == StatusNotice(kind: .problem, status: issues))
        #expect(notifier.observe(issues) == nil)  // still the same: nothing more to say
        #expect(notifier.observe(connected) == nil)
        #expect(notifier.observe(connected) == StatusNotice(kind: .recovered, status: connected))
    }

    @Test func escalatingFromIssuesToDisconnectedNotifiesAgain() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected, issues])
        #expect(settle(&notifier, [down]) == [StatusNotice(kind: .problem, status: down)])
    }

    @Test func improvingFromDisconnectedToIssuesIsQuiet() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected, down])
        #expect(settle(&notifier, [issues]).isEmpty)
        #expect(settle(&notifier, [connected]) == [StatusNotice(kind: .recovered, status: connected)])
    }

    @Test func aRecoveryWithoutAProblemNoticeIsQuiet() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [issues])  // the baseline was already a problem: nobody was told
        #expect(settle(&notifier, [connected]).isEmpty)
    }

    @Test func theUnknownLevelChangesNothing() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected])
        #expect(settle(&notifier, [.starting]).isEmpty)  // a backend restart, or a login screen
        #expect(settle(&notifier, [connected]).isEmpty)  // same level as before: nothing to report
        #expect(settle(&notifier, [down]) == [StatusNotice(kind: .problem, status: down)])
    }

    @Test func aProblemWhileNotificationsAreOffArmsNoRecoveryNotice() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected])
        #expect([issues, issues].compactMap { notifier.observe($0, notify: false) }.isEmpty)
        #expect(settle(&notifier, [connected]).isEmpty)  // nobody was told about the problem: no "back to normal"
    }

    @Test func aProblemRightAfterWakeIsHeldBackAndAnnouncedIfItStays() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected])
        #expect([down, down].compactMap { notifier.observe($0, holdBack: true) }.isEmpty)
        #expect(notifier.observe(down, holdBack: true) == nil)  // still held back
        #expect(notifier.observe(down) == StatusNotice(kind: .problem, status: down))  // hold over, still down
        #expect(notifier.observe(down) == nil)  // only once
    }

    @Test func aProblemThatClearsDuringTheWakeHoldIsNeverAnnounced() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected])
        _ = [down, down].compactMap { notifier.observe($0, holdBack: true) }
        #expect([connected, connected].compactMap { notifier.observe($0, holdBack: true) }.isEmpty)
        #expect(notifier.observe(connected) == nil)
    }

    @Test func aHeldBackProblemThatGetsWorseIsAnnouncedOnlyOnce() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected])
        _ = [issues, issues].compactMap { notifier.observe($0, holdBack: true) }  // held back
        #expect([down, down].compactMap { notifier.observe($0) } == [StatusNotice(kind: .problem, status: down)])
        #expect(notifier.observe(down) == nil)  // not a second time
        #expect(notifier.observe(down) == nil)
    }

    @Test func aKnownProblemCanBeAnnouncedWithoutAReading() {
        var notifier = StatusNotifier()
        _ = settle(&notifier, [connected])
        #expect(notifier.announceProblem(down) == StatusNotice(kind: .problem, status: down))
        #expect(settle(&notifier, [connected]) == [StatusNotice(kind: .recovered, status: connected)])
    }

    @Test func theChoiceIsOffByDefaultAndRemembered() {
        let defaults = UserDefaults(suiteName: "StatusNotifierTests-\(UUID().uuidString)")!
        #expect(!NotificationPreference.isEnabled(in: defaults))
        NotificationPreference.set(true, in: defaults)
        #expect(NotificationPreference.isEnabled(in: defaults))
    }
}

//
//  StatusNotifier.swift
//  DesktopCore · Dashboard_EERO
//
//  Decides when a status change deserves a notification (rules shared with the Windows app).
//

import Foundation

/// Something worth telling the user: the status got worse, or it is back to normal after a problem they were told about.
public struct StatusNotice: Equatable, Sendable {
    public enum Kind: Equatable, Sendable {
        /// The dashboard has a problem (yellow) or lost the connection (red).
        case problem
        /// Everything works again after a `problem` notice.
        case recovered
    }

    public var kind: Kind
    /// The status that triggered it; its sentences explain what happened.
    public var status: ConnectionStatus

    public init(kind: Kind, status: ConnectionStatus) {
        self.kind = kind
        self.status = status
    }
}

/// Feed it every status reading; it answers with a notice when one is due.
///
/// The rules, kept small on purpose so both apps can follow them (`docs/desktop-macos.md`, Windows `SPEC.md`):
/// - A level must be seen in **two readings in a row** before it counts, so a one-off hiccup is not announced.
/// - The first settled level after launch is the baseline: starting the app never notifies.
/// - A notice is sent when the level gets **worse** (connected → issues or disconnected, issues → disconnected).
///   Going from disconnected to issues (better, but not fixed) is quiet.
/// - "Back to normal" is sent only after a problem notice that was really delivered, so a blip nobody was told about,
///   or a problem that happened while notifications were off, is not announced either.
/// - Right after the computer wakes (`holdBack`), a problem is held back, because the network often needs a few
///   seconds; if it is still there on the first reading after the hold ends, it is announced then.
/// - The unknown level (starting, or waiting for a login) is ignored and changes nothing.
public struct StatusNotifier: Equatable, Sendable {
    /// How many readings in a row make a level count.
    public static let confirmations = 2

    private var settled: ConnectionLevel?
    private var candidate: ConnectionLevel?
    private var candidateReadings = 0
    private var announcedProblem = false
    /// A problem settled while it was held back; announced once the hold ends if it is still there.
    private var owesProblemNotice = false

    public init() {}

    /// Counts one reading and returns a notice if the settled level just changed in a way worth telling.
    /// - Parameters:
    ///   - notify: false while the user has notifications off: the state is still followed, but nothing is announced.
    ///   - holdBack: true for a short time after wake-up: a problem is kept for later instead of announced at once.
    public mutating func observe(_ status: ConnectionStatus, notify: Bool = true, holdBack: Bool = false) -> StatusNotice? {
        guard status.level != .unknown else {
            candidate = nil
            candidateReadings = 0
            return nil
        }
        if status.level == candidate {
            candidateReadings += 1
        } else {
            candidate = status.level
            candidateReadings = 1
        }
        guard candidateReadings >= Self.confirmations else { return nil }

        guard let previous = settled else {
            settled = status.level  // the baseline
            return nil
        }
        if previous == status.level {
            // Nothing changed, but a problem that was held back may be due now.
            guard owesProblemNotice, notify, !holdBack, status.level != .connected else { return nil }
            owesProblemNotice = false
            announcedProblem = true
            return StatusNotice(kind: .problem, status: status)
        }
        settled = status.level

        switch status.level {
        case .connected:
            owesProblemNotice = false
            guard announcedProblem else { return nil }
            announcedProblem = false
            return notify ? StatusNotice(kind: .recovered, status: status) : nil
        case .issues:
            guard previous == .connected else { return nil }  // from disconnected: better, not fixed
            return problem(status, notify: notify, holdBack: holdBack)
        case .disconnected:
            return problem(status, notify: notify, holdBack: holdBack)
        case .unknown:
            return nil
        }
    }

    /// For a problem the app knows about without a reading, such as a backend that keeps stopping: announces it now.
    public mutating func announceProblem(_ status: ConnectionStatus, notify: Bool = true) -> StatusNotice? {
        settled = status.level
        candidate = status.level
        candidateReadings = Self.confirmations
        owesProblemNotice = false
        guard notify else { return nil }
        announcedProblem = true
        return StatusNotice(kind: .problem, status: status)
    }

    private mutating func problem(_ status: ConnectionStatus, notify: Bool, holdBack: Bool) -> StatusNotice? {
        guard notify else { return nil }
        if holdBack {
            owesProblemNotice = true
            return nil
        }
        owesProblemNotice = false  // announced now: nothing is owed any more
        announcedProblem = true
        return StatusNotice(kind: .problem, status: status)
    }
}

/// The "Notify on Status Changes" choice. Off by default: notifications are something the user asks for.
public enum NotificationPreference {
    public static let key = "notifyOnStatusChange"

    /// `false` unless the user turned it on.
    public static func isEnabled(in defaults: UserDefaults = .standard) -> Bool {
        defaults.bool(forKey: key)
    }

    public static func set(_ enabled: Bool, in defaults: UserDefaults = .standard) {
        defaults.set(enabled, forKey: key)
    }
}

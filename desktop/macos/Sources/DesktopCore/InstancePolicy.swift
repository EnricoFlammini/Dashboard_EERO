//
//  InstancePolicy.swift
//  DesktopCore · Dashboard_EERO
//
//  Decides which copy of the app stays when more than one is open.
//

import Foundation

/// One running copy of the app, with what is needed to compare it with another.
public struct AppInstance: Sendable, Equatable {
    public let processIdentifier: pid_t
    /// Marketing version, such as "1.8.4".
    public let version: String
    /// Build number, such as "15".
    public let build: String
    public let startedAt: Date

    public init(processIdentifier: pid_t, version: String, build: String, startedAt: Date) {
        self.processIdentifier = processIdentifier
        self.version = version
        self.build = build
        self.startedAt = startedAt
    }

    /// Whether this copy stays when `other` is open too: the higher version, then build, then the one opened last.
    ///
    /// Exactly one of two copies outranks the other, so two that start together never close each other.
    func outranks(_ other: AppInstance) -> Bool {
        for (mine, theirs) in [(version, other.version), (build, other.build)] {
            switch mine.compare(theirs, options: .numeric) {
            case .orderedDescending: return true
            case .orderedAscending: return false
            case .orderedSame: continue
            }
        }
        if startedAt != other.startedAt { return startedAt > other.startedAt }
        return processIdentifier > other.processIdentifier
    }
}

/// Only one copy may run: all copies share one data folder and one port.
public enum InstancePolicy {
    public enum Decision: Sendable, Equatable {
        /// Stay, after closing these copies (none when this is the only one).
        case takeOver(from: [AppInstance])
        /// Give way to this copy, which is newer.
        case yield(to: AppInstance)
    }

    /// What this copy does at launch, given the `others` already open: only the one that outranks all the rest stays.
    public static func decide(mine: AppInstance, others: [AppInstance]) -> Decision {
        let best = others.reduce(mine) { $1.outranks($0) ? $1 : $0 }
        return best == mine ? .takeOver(from: others) : .yield(to: best)
    }
}

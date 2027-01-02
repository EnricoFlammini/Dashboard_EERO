//
//  StatusHistory.swift
//  DesktopCore · Dashboard_EERO
//
//  A short list of the last status changes, for the menu ("it dropped twice overnight").
//

import Foundation

/// The most recent times the status changed, newest first. Held in memory only: it starts empty at each launch.
public struct StatusHistory: Equatable, Sendable {
    /// One change: the status the app moved to, and when.
    public struct Entry: Equatable, Sendable {
        public var date: Date
        public var status: ConnectionStatus

        public init(date: Date, status: ConnectionStatus) {
            self.date = date
            self.status = status
        }
    }

    /// Newest first, at most `limit` long.
    public private(set) var entries: [Entry] = []
    private let limit: Int

    /// - Parameter limit: how many changes to keep; at least one. Eight fit a menu without scrolling.
    public init(limit: Int = 8) {
        self.limit = max(1, limit)
    }

    /// Adds `status` if it differs from the latest one in level, headline or the kind of its first reason (so the
    /// reason shown is the one at the time of the change). A changed number, such as a health score, is not a change. The "starting" status is never listed.
    public mutating func record(_ status: ConnectionStatus, at date: Date = Date()) {
        guard status != .starting else { return }
        if let latest = entries.first?.status, latest.level == status.level, latest.headline == status.headline,
            Self.kind(of: latest.details.first) == Self.kind(of: status.details.first)
        {
            return
        }
        entries.insert(Entry(date: date, status: status), at: 0)
        if entries.count > limit { entries.removeLast(entries.count - limit) }
    }

    /// The case of a message without its values: "nodesOffline" for both 1 of 3 and 2 of 3 nodes offline.
    private static func kind(of message: StatusMessage?) -> String {
        guard let message else { return "" }
        return String(String(describing: message).prefix { $0 != "(" })
    }
}

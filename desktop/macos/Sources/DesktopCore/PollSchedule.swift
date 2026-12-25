//
//  PollSchedule.swift
//  DesktopCore · Dashboard_EERO
//
//  How long to wait between status polls.
//

/// Slow when all is well, quick while something is wrong or just changed (for example after the Mac wakes).
public enum PollSchedule {
    /// The pause while the network is fine.
    public static let calm = Duration.seconds(15)
    /// The pause while disconnected or quick polling is on, so recovery shows soon.
    public static let quick = Duration.seconds(5)

    /// The pause before the next poll, given the last status and whether quick polling is on (after a wake).
    public static func interval(after level: ConnectionLevel, quickPolling: Bool) -> Duration {
        level == .disconnected || quickPolling ? quick : calm
    }
}

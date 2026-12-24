//
//  CrashRestartPolicy.swift
//  DesktopCore · Dashboard_EERO
//
//  Decides whether and when to start the backend again after it died on its own.
//

/// A backend that dies is started again after a growing pause, a few times; one that keeps dying is left
/// alone so the app does not spin. A backend that ran for a while before dying gets a fresh allowance.
public struct CrashRestartPolicy: Sendable {
    /// Pauses before the first, second, third… automatic restart. Its length is the allowance.
    public let delays: [Duration]
    /// How long a backend must have run for its next death to count as a new problem.
    public let stableAfter: Duration

    private var attempts = 0
    private var startedAt: ContinuousClock.Instant?

    public init(
        delays: [Duration] = [.seconds(1), .seconds(5), .seconds(15)], stableAfter: Duration = .seconds(60)
    ) {
        self.delays = delays
        self.stableAfter = stableAfter
    }

    /// Call whenever a backend has come up.
    public mutating func backendStarted(at instant: ContinuousClock.Instant = .now) {
        startedAt = instant
    }

    /// Call when the user restarts the backend by hand: they have decided, so the allowance starts over.
    public mutating func userRestarted() {
        attempts = 0
    }

    /// Call when an automatic restart did not even come up. Counts like a death, and never earns a fresh allowance.
    public mutating func startFailed(at instant: ContinuousClock.Instant = .now) -> Duration? {
        startedAt = nil
        return backendDied(at: instant)
    }

    /// Call when the backend has died. Returns the pause before restarting it, or `nil` to give up.
    public mutating func backendDied(at instant: ContinuousClock.Instant = .now) -> Duration? {
        if let startedAt, instant - startedAt >= stableAfter { attempts = 0 }
        guard attempts < delays.count else { return nil }
        defer { attempts += 1 }
        return delays[attempts]
    }
}

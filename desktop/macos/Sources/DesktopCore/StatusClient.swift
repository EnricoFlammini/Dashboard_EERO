//
//  StatusClient.swift
//  DesktopCore · Dashboard_EERO
//
//  Polls the backend over loopback and reports the current ConnectionStatus.
//

import Foundation

/// Asks the running backend how things are. Never throws: a failure is itself a status.
public struct StatusClient: Sendable {
    private let running: BackendController.Running
    private let session: URLSession

    public init(running: BackendController.Running, session: URLSession = .shared) {
        self.running = running
        self.session = session
    }

    /// One poll: health first, then (only if the backend is up) the network summary.
    public func fetch() async -> ConnectionStatus {
        let health: BackendHealth? = await get("api/health").flatMap { decode($0.data) }
        guard health != nil else { return StatusEvaluator.evaluate(health: nil, summary: .unavailable) }
        return StatusEvaluator.evaluate(health: health, summary: await fetchSummary())
    }

    /// Whether the window should open at launch: only when the user has something to do or see.
    /// Looks at health, then at the summary, then applies the pure rule in ``LaunchPolicy``.
    ///
    /// Just after launch the backend has not polled eero yet, so an expired login cannot be seen. The window is
    /// still hidden then, so the summary is re-read until it says something (or `settleTimeout` runs out).
    public func showsWindowAtLaunch(
        settleTimeout: Duration = .seconds(12), pollInterval: Duration = .milliseconds(500)
    ) async -> Bool {
        let health: BackendHealth? = await get("api/health").flatMap { decode($0.data) }
        guard let health, health.status == "healthy", health.isAuthenticated else {
            return LaunchPolicy.showsWindow(health: health, summary: .unavailable)
        }
        let clock = ContinuousClock()
        let deadline = clock.now + settleTimeout
        var summary = await fetchSummary()
        while !LaunchPolicy.isSettled(summary), clock.now < deadline {
            do { try await Task.sleep(for: pollInterval) } catch { break }  // cancelled: decide with what we have
            summary = await fetchSummary()
        }
        return LaunchPolicy.showsWindow(health: health, summary: summary)
    }

    /// Whether a speed test is running right now, or nil if the backend did not say (not signed in, not reachable).
    /// Used only to warn before a restart, so an unknown answer just means the plain warning.
    public func isSpeedTestRunning() async -> Bool? {
        guard let (data, status) = await get("api/speedtest/status"), status == 200 else { return nil }
        struct Reply: Decodable { var isRunning: Bool }
        let reply: Reply? = decode(data)
        return reply?.isRunning
    }

    private func fetchSummary() async -> SummaryResult {
        guard let (data, status) = await get("api/widget/summary") else { return .unavailable }
        if status == 401 || status == 403 { return .needsLogin }
        guard status == 200, let summary: NetworkSummary = decode(data) else { return .unavailable }
        return .summary(summary)
    }

    private func get(_ path: String) async -> (data: Data, status: Int)? {
        var request = URLRequest(url: running.baseURL.appendingPathComponent(path))
        request.timeoutInterval = 3
        request.setValue(running.token, forHTTPHeaderField: "X-Desktop-Token")
        guard let (data, response) = try? await session.data(for: request),  // unreachable is reported as a status, not thrown
            let http = response as? HTTPURLResponse
        else { return nil }
        return (data, http.statusCode)
    }

    private func decode<T: Decodable>(_ data: Data) -> T? {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try? decoder.decode(T.self, from: data)
    }
}

//
//  ConnectionStatus.swift
//  DesktopCore · Dashboard_EERO
//
//  Turns the backend's health and network summary into one traffic-light status for the menu bar.
//

import Foundation

/// How healthy the whole chain is: shell to backend, backend to eero cloud, eero cloud to the mesh.
public enum ConnectionLevel: Equatable, Sendable {
    /// Nothing known yet (starting up), or the dashboard needs a login before it shares its status.
    case unknown
    /// Everything works. Shown green.
    case connected
    /// The dashboard works but something needs attention. Shown yellow.
    case issues
    /// The backend or the internet is down. Shown red.
    case disconnected
}

/// A level plus the sentences that explain it, ready to put in a menu.
public struct ConnectionStatus: Equatable, Sendable {
    public var level: ConnectionLevel
    /// One short line: the headline of the menu.
    public var headline: StatusMessage
    /// Further lines, most important first; empty when all is well.
    public var details: [StatusMessage]

    public init(level: ConnectionLevel, headline: StatusMessage, details: [StatusMessage] = []) {
        self.level = level
        self.headline = headline
        self.details = details
    }

    /// Shown before the first poll, and again while the backend restarts.
    public static let starting = ConnectionStatus(level: .unknown, headline: .starting)
}

/// The parts of `GET /api/health` the status needs.
public struct BackendHealth: Decodable, Equatable, Sendable {
    public var status: String
    public var isAuthenticated: Bool

    public init(status: String, isAuthenticated: Bool) {
        self.status = status
        self.isAuthenticated = isAuthenticated
    }
}

/// The parts of `GET /api/widget/summary` the status needs.
public struct NetworkSummary: Decodable, Equatable, Sendable {
    public struct Mesh: Decodable, Equatable, Sendable {
        public var nodesOnline: Int
        public var nodesTotal: Int

        public init(nodesOnline: Int, nodesTotal: Int) {
            self.nodesOnline = nodesOnline
            self.nodesTotal = nodesTotal
        }
    }

    public var networkName: String?
    /// `"online"` or `"offline"`.
    public var internet: String
    /// `"connected"`, `"unauthorized"`, `"unreachable"`, or `"unknown"`.
    public var cloudStatus: String
    public var dataStale: Bool
    public var healthScore: Int?
    public var mesh: Mesh

    /// False while the backend's cache is still empty (before its first successful poll).
    public var hasData: Bool { !(networkName ?? "").isEmpty || mesh.nodesTotal > 0 }

    public init(
        networkName: String? = nil, internet: String, cloudStatus: String, dataStale: Bool = false,
        healthScore: Int? = nil, mesh: Mesh
    ) {
        self.networkName = networkName
        self.internet = internet
        self.cloudStatus = cloudStatus
        self.dataStale = dataStale
        self.healthScore = healthScore
        self.mesh = mesh
    }
}

/// What the summary request came back with.
public enum SummaryResult: Equatable, Sendable {
    case summary(NetworkSummary)
    /// 401/403: the dashboard has local logins enabled and the shell is not a user.
    case needsLogin
    /// The request failed or the answer was not understood.
    case unavailable
}

/// The rules that map raw backend answers to a colour. Pure, so every rule has a test.
public enum StatusEvaluator {
    /// Below this the dashboard's own health score counts as a problem worth a yellow light.
    public static let healthScoreThreshold = 80

    /// Picks the level: backend health decides first (down, failed, repairing, signed out), then the summary.
    ///
    /// - Parameters:
    ///   - health: `nil` when `/api/health` did not answer or could not be decoded.
    ///   - summary: Only consulted once the backend is up and signed in to eero.
    public static func evaluate(health: BackendHealth?, summary: SummaryResult) -> ConnectionStatus {
        guard let health else {
            return ConnectionStatus(
                level: .disconnected, headline: .notConnected, details: [.backendNotResponding])
        }
        if health.status == "error" {
            return ConnectionStatus(
                level: .disconnected, headline: .notConnected, details: [.backendFailedToStart])
        }
        if health.status == "maintenance" {
            return ConnectionStatus(
                level: .issues, headline: .connectedWithIssues, details: [.repairingDatabase])
        }
        if !health.isAuthenticated {
            return ConnectionStatus(
                level: .issues, headline: .signInToEero, details: [.openDashboardAndLogIn])
        }

        switch summary {
        case .needsLogin:
            return ConnectionStatus(
                level: .unknown, headline: .connected, details: [.logInToSeeStatus])
        case .unavailable:
            return ConnectionStatus(level: .unknown, headline: .waitingForNetworkData)
        case .summary(let network):
            return evaluate(network)
        }
    }

    private static func evaluate(_ network: NetworkSummary) -> ConnectionStatus {
        let name = network.networkName.flatMap { $0.isEmpty ? nil : $0 }
        // Before the first poll (and while the eero cloud is unreachable at startup) the backend's cache is empty
        // and reports "offline" with no name and no nodes. That is "no data", not "no internet".
        if name == nil && network.mesh.nodesTotal == 0 {
            switch network.cloudStatus {
            case "unauthorized":
                return ConnectionStatus(
                    level: .issues, headline: .signInToEero, details: [.eeroLoginExpired])
            case "unreachable":
                return ConnectionStatus(
                    level: .issues, headline: .connectedWithIssues, details: [.cloudUnreachable])
            default: return ConnectionStatus(level: .unknown, headline: .waitingForNetworkData)
            }
        }
        if network.internet != "online" {
            return ConnectionStatus(
                level: .disconnected, headline: .notConnected, details: [.noInternet(network: name)]
            )
        }

        var problems: [StatusMessage] = []
        switch network.cloudStatus {
        case "connected", "unknown": break
        case "unauthorized": problems.append(.eeroLoginExpired)
        case "unreachable": problems.append(.cloudUnreachable)
        default: problems.append(.cloudStatus(network.cloudStatus))
        }
        if network.dataStale { problems.append(.dataStale) }
        let offline = network.mesh.nodesTotal - network.mesh.nodesOnline
        if offline > 0 { problems.append(.nodesOffline(offline, of: network.mesh.nodesTotal)) }
        if let score = network.healthScore, score < healthScoreThreshold { problems.append(.healthScore(score)) }

        if !problems.isEmpty {
            return ConnectionStatus(level: .issues, headline: .connectedWithIssues, details: problems)
        }
        var facts: [StatusMessage] = [.nodesOnline(network.mesh.nodesOnline, of: network.mesh.nodesTotal)]
        if let score = network.healthScore { facts.append(.networkHealth(score)) }
        return ConnectionStatus(level: .connected, headline: name.map { .connectedNamed($0) } ?? .connected, details: facts)
    }
}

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
    public var headline: String
    /// Further lines, most important first; empty when all is well.
    public var details: [String]

    public init(level: ConnectionLevel, headline: String, details: [String] = []) {
        self.level = level
        self.headline = headline
        self.details = details
    }

    /// Shown before the first poll, and again while the backend restarts.
    public static let starting = ConnectionStatus(level: .unknown, headline: "Starting…")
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
                level: .disconnected, headline: "Not connected", details: ["The dashboard backend is not responding."])
        }
        if health.status == "error" {
            return ConnectionStatus(
                level: .disconnected, headline: "Not connected", details: ["The dashboard backend failed to start."])
        }
        if health.status == "maintenance" {
            return ConnectionStatus(
                level: .issues, headline: "Connected, with issues", details: ["The dashboard is repairing its database."])
        }
        if !health.isAuthenticated {
            return ConnectionStatus(
                level: .issues, headline: "Sign in to eero", details: ["Open the dashboard and log in to your eero account."])
        }

        switch summary {
        case .needsLogin:
            return ConnectionStatus(
                level: .unknown, headline: "Connected", details: ["Log in to the dashboard to see network status here."])
        case .unavailable:
            return ConnectionStatus(level: .unknown, headline: "Waiting for network data…")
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
                    level: .issues, headline: "Sign in to eero", details: ["eero login expired: sign in again."])
            case "unreachable":
                return ConnectionStatus(
                    level: .issues, headline: "Connected, with issues", details: ["The eero cloud is unreachable."])
            default: return ConnectionStatus(level: .unknown, headline: "Waiting for network data…")
            }
        }
        if network.internet != "online" {
            return ConnectionStatus(
                level: .disconnected, headline: "Not connected", details: ["\(name ?? "The network") has no internet connection."]
            )
        }

        var problems: [String] = []
        switch network.cloudStatus {
        case "connected", "unknown": break
        case "unauthorized": problems.append("eero login expired: sign in again.")
        case "unreachable": problems.append("The eero cloud is unreachable.")
        default: problems.append("eero cloud: \(network.cloudStatus).")
        }
        if network.dataStale { problems.append("Network data is out of date.") }
        let offline = network.mesh.nodesTotal - network.mesh.nodesOnline
        if offline > 0 { problems.append("\(offline) of \(network.mesh.nodesTotal) eero nodes offline.") }
        if let score = network.healthScore, score < healthScoreThreshold { problems.append("Network health is \(score)/100.") }

        if !problems.isEmpty {
            return ConnectionStatus(level: .issues, headline: "Connected, with issues", details: problems)
        }
        var facts = ["\(network.mesh.nodesOnline) of \(network.mesh.nodesTotal) eero nodes online."]
        if let score = network.healthScore { facts.append("Network health \(score)/100.") }
        return ConnectionStatus(level: .connected, headline: name.map { "\($0): connected" } ?? "Connected", details: facts)
    }
}

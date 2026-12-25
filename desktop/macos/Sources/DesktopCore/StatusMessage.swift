//
//  StatusMessage.swift
//  DesktopCore · Dashboard_EERO
//
//  The sentences the menu can show, as values, so the app target can translate them.
//

import Foundation

/// Something to tell the user about the connection. Kept as data (not text) so DesktopCore stays free of
/// localization resources and tests do not depend on wording; the app target turns each case into a sentence.
public enum StatusMessage: Equatable, Sendable {
    case starting
    case connected
    case connectedNamed(String)
    case connectedWithIssues
    case notConnected
    case signInToEero
    case waitingForNetworkData
    case backendNotResponding
    case backendFailedToStart
    /// The backend died on its own and the app is starting it again.
    case backendStoppedRestarting
    /// The backend died repeatedly and the app stopped trying.
    case backendKeepsStopping
    case repairingDatabase
    case openDashboardAndLogIn
    case logInToSeeStatus
    /// The network (named when known) reports no internet.
    case noInternet(network: String?)
    case eeroLoginExpired
    case cloudUnreachable
    case cloudStatus(String)
    case dataStale
    case nodesOffline(Int, of: Int)
    case nodesOnline(Int, of: Int)
    case healthScore(Int)
    case networkHealth(Int)
    /// Text that is already final (for example an error from the system).
    case literal(String)
}

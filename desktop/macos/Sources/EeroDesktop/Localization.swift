//
//  Localization.swift
//  EeroDesktop · Dashboard_EERO
//
//  Turns status messages and errors into text in the user's language (English or Italian).
//
//  The English sentence is the lookup key in Resources/<lang>.lproj/Localizable.strings. macOS picks the language
//  from the Mac's language list (CFBundleLocalizations in Info.plist limits it to the ones we ship).
//

import DesktopCore
import Foundation

/// The translation of `key`, with `arguments` filled in; `key` itself (English) if there is no translation.
func localized(_ key: String, _ arguments: CVarArg...) -> String {
    let format = NSLocalizedString(key, comment: "")
    return arguments.isEmpty ? format : String(format: format, arguments: arguments)
}

extension StatusMessage {
    /// The sentence for the menu, in the user's language.
    var text: String {
        switch self {
        case .starting: localized("Starting…")
        case .connected: localized("Connected")
        case .connectedNamed(let name): localized("%@: connected", name)
        case .connectedWithIssues: localized("Connected, with issues")
        case .notConnected: localized("Not connected")
        case .signInToEero: localized("Sign in to eero")
        case .waitingForNetworkData: localized("Waiting for network data…")
        case .backendNotResponding: localized("The dashboard backend is not responding.")
        case .backendFailedToStart: localized("The dashboard backend failed to start.")
        case .backendStoppedRestarting: localized("The dashboard backend stopped. Restarting it…")
        case .backendKeepsStopping:
            localized("The dashboard backend keeps stopping. Choose Restart Backend to try again.")
        case .repairingDatabase: localized("The dashboard is repairing its database.")
        case .openDashboardAndLogIn: localized("Open the dashboard and log in to your eero account.")
        case .logInToSeeStatus: localized("Log in to the dashboard to see network status here.")
        case .noInternet(let network?): localized("%@ has no internet connection.", network)
        case .noInternet(nil): localized("The network has no internet connection.")
        case .eeroLoginExpired: localized("eero login expired: sign in again.")
        case .cloudUnreachable: localized("The eero cloud is unreachable.")
        case .cloudStatus(let status): localized("eero cloud: %@.", status)
        case .dataStale: localized("Network data is out of date.")
        case .nodesOffline(let offline, let total): localized("%d of %d eero nodes offline.", offline, total)
        case .nodesOnline(let online, let total): localized("%d of %d eero nodes online.", online, total)
        case .healthScore(let score): localized("Network health is %d/100.", score)
        case .networkHealth(let score): localized("Network health %d/100.", score)
        case .literal(let text): text
        }
    }
}

extension MenuBarIconStyle {
    /// The name shown in the Icon Style menu, in the user's language.
    var localizedTitle: String {
        switch self {
        case .router: localized("Router")
        case .eero: localized("Eero")
        case .eeroSquare: localized("Eero (square)")
        }
    }
}

/// A sentence for a failure to start the backend, translated where we know the failure.
func startupFailureText(for error: Error) -> String {
    switch error {
    case BackendController.Failure.exitedEarly(let status?):
        localized("The dashboard backend stopped during startup (exit status %d).", Int(status))
    case BackendController.Failure.exitedEarly(nil): localized("The dashboard backend stopped during startup.")
    case BackendController.Failure.timedOut(.portAnnouncement):
        localized("The dashboard backend did not become ready: no port announced.")
    case BackendController.Failure.timedOut(.healthCheck):
        localized("The dashboard backend did not become ready: health check.")
    case BackendController.Failure.timedOut: localized("The dashboard backend did not become ready.")
    case BackendController.Failure.alreadyRunning: localized("The dashboard backend is already running.")
    case BackendCommand.Failure.notFound:
        localized("Could not find the dashboard backend. Set EERO_BACKEND_EXECUTABLE, or run from a checkout with a .venv.")
    default: error.localizedDescription
    }
}

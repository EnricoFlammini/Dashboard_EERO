//
//  LaunchPolicy.swift
//  DesktopCore · Dashboard_EERO
//
//  Decides whether the dashboard window opens at launch.
//

/// A signed-in, healthy dashboard starts quietly in the menu bar; anything the user must see or do opens the window.
public enum LaunchPolicy {
    /// - Parameters:
    ///   - health: the health answer, or `nil` if the backend could not be read.
    ///   - summary: the network summary result (only consulted once health is good).
    public static func showsWindow(health: BackendHealth?, summary: SummaryResult) -> Bool {
        // Unreadable, repairing or failed: show the window so the reason is visible.
        guard let health, health.status == "healthy" else { return true }
        // No eero account saved yet: the window is where you log in.
        guard health.isAuthenticated else { return true }
        // Local dashboard logins are on and the shell is not a user: the window shows the login form.
        if summary == .needsLogin { return true }
        // The saved eero login stopped working: the window is where you sign in again.
        if case .summary(let network) = summary, network.cloudStatus == "unauthorized" { return true }
        return false
    }

    /// Whether the summary already says enough to decide. Right after launch the backend's cache is empty
    /// (no name, no nodes) and a dead login only shows after its first poll fails, so the shell waits for that.
    public static func isSettled(_ summary: SummaryResult) -> Bool {
        switch summary {
        case .needsLogin: true
        case .unavailable: false
        case .summary(let network):
            network.hasData || network.cloudStatus == "unauthorized" || network.cloudStatus == "unreachable"
        }
    }
}

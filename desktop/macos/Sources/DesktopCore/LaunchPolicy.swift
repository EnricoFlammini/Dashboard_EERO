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
        return false
    }
}

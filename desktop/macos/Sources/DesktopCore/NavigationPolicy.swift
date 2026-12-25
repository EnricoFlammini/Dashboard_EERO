//
//  NavigationPolicy.swift
//  DesktopCore · Dashboard_EERO
//
//  Decides which URLs may load inside the dashboard window and which belong in the browser.
//

import Foundation

/// What the window should do with a navigation request.
public enum NavigationDecision: Equatable, Sendable {
    case allow
    case openInBrowser
    case cancel
}

/// Keeps the window on the backend's own origin: the page it shows holds the user's session.
public struct NavigationPolicy: Sendable {
    public let host: String
    public let port: Int

    public init(host: String, port: Int) {
        self.host = host
        self.port = port
    }

    /// The decision while `policy` may not exist yet: before the first page is loaded, only the status page
    /// (`about:blank`) may load, so a failed first start still shows its message.
    public static func decide(with policy: NavigationPolicy?, for url: URL, isMainFrame: Bool) -> NavigationDecision {
        if let policy { return policy.decide(for: url, isMainFrame: isMainFrame) }
        return url.absoluteString == "about:blank" ? .allow : .cancel
    }

    /// - Parameters:
    ///   - url: The navigation target.
    ///   - isMainFrame: False for iframes and other subframes, which must never open the browser on their own.
    public func decide(for url: URL, isMainFrame: Bool) -> NavigationDecision {
        if url.absoluteString == "about:blank" { return .allow }  // the status page loads HTML strings
        let scheme = url.scheme?.lowercased()
        if scheme == "http", url.host() == host, url.port == port { return .allow }
        // Backup export builds a blob: URL on our origin and navigates to it to save a file.
        if scheme == "blob", url.absoluteString.hasPrefix("blob:http://\(host):\(port)/") { return .allow }
        if isMainFrame, scheme == "http" || scheme == "https" { return .openInBrowser }
        return .cancel
    }
}

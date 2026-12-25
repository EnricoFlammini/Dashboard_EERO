//
//  DashboardWindowController.swift
//  EeroDesktop · Dashboard_EERO
//
//  The window that shows the dashboard's web UI in a WKWebView.
//
//  WKWebView ignores alert(), confirm(), file inputs and downloads unless the host app handles them,
//  and the web UI relies on all four (confirm before removals, backup restore and export).
//

import AppKit
import DesktopCore
import WebKit

/// Hosts the web UI. Closing the window hides it; the app keeps running in the menu bar.
@MainActor
final class DashboardWindowController: NSWindowController, NSWindowDelegate, WKNavigationDelegate, WKUIDelegate,
    WKDownloadDelegate
{
    private let webView = WKWebView(frame: .zero, configuration: WKWebViewConfiguration())
    /// Only pages on this origin may load inside the window; everything else opens in the browser.
    private var policy: NavigationPolicy?
    /// The status message on screen, or nil while the dashboard is: it cannot be reloaded, only shown again.
    private var statusMessage: String?
    private var downloads: [ObjectIdentifier: StagedDownload] = [:]

    init(title: String) {
        let window = NSWindow(
            contentRect: Self.defaultFrame(),
            styleMask: [.titled, .closable, .miniaturizable, .resizable],
            backing: .buffered,
            defer: false
        )
        window.title = title
        window.isReleasedWhenClosed = false
        window.center()
        // A frame the user chose last time wins over the default computed above.
        window.setFrameAutosaveName("DashboardWindow")
        super.init(window: window)
        window.delegate = self
        window.contentView = webView
        webView.navigationDelegate = self
        webView.uiDelegate = self
        webView.pageZoom = savedZoom
    }

    /// 80% of the usable screen width (at least 900 pt, at most 1600) and 85% of its height: the web UI is
    /// responsive, so it adapts to whatever width this gives, from a small laptop to a large display.
    private static func defaultFrame() -> NSRect {
        let visible = NSScreen.main?.visibleFrame ?? NSRect(x: 0, y: 0, width: 1440, height: 900)
        let width = min(max(visible.width * 0.8, 900), min(1600, visible.width))
        let height = min(max(visible.height * 0.85, 600), visible.height)
        return NSRect(x: 0, y: 0, width: width, height: height)
    }

    @available(*, unavailable)
    required init?(coder: NSCoder) { fatalError("init(coder:) is not used") }

    /// Loads the first page. The window is only brought forward when `show` is true, so a signed-in user's
    /// launch ends quietly in the menu bar.
    func load(_ url: URL, show: Bool) {
        policy = NavigationPolicy(host: url.host() ?? "127.0.0.1", port: url.port ?? 80)
        statusMessage = nil
        webView.load(URLRequest(url: url))
        if show { present() }
    }

    // MARK: - Zoom

    private static let zoomKey = "pageZoom"

    /// The last zoom the user chose; the page and the window remember it between launches.
    private var savedZoom: Double {
        let stored = UserDefaults.standard.double(forKey: Self.zoomKey)  // 0 when never set
        return stored == 0 ? PageZoom.actualSize : PageZoom.clamped(stored)
    }

    func zoomIn() { setZoom(PageZoom.zoomedIn(from: webView.pageZoom)) }
    func zoomOut() { setZoom(PageZoom.zoomedOut(from: webView.pageZoom)) }
    func resetZoom() { setZoom(PageZoom.actualSize) }

    private func setZoom(_ zoom: Double) {
        webView.pageZoom = zoom
        UserDefaults.standard.set(zoom, forKey: Self.zoomKey)
    }

    /// Reloads the current page (Cmd+R).
    func reload() { webView.reload() }

    /// Puts a short message in the window (starting up, failed) without touching the web view's history.
    /// The window is only brought forward when `show` is true; a hidden window keeps the message for "Open Dashboard".
    func showStatus(_ message: String, show: Bool) {
        statusMessage = message
        let escaped =
            message
            .replacingOccurrences(of: "&", with: "&amp;")
            .replacingOccurrences(of: "<", with: "&lt;")
        webView.loadHTMLString(
            "<body style='font:15px -apple-system;display:grid;place-items:center;height:100vh;color:gray'>\(escaped)</body>",
            baseURL: nil
        )
        if show { present() }
    }

    /// Brings the window forward, un-hiding it if it was closed.
    func present() {
        showWindow(nil)
        window?.orderFrontRegardless()  // a menu-bar-only (accessory) app is not active yet: order the window up explicitly
        if #available(macOS 14, *) {
            NSApp.activate()
        } else {
            NSApp.activate(ignoringOtherApps: true)
        }
    }

    // MARK: - NSWindowDelegate

    func windowShouldClose(_ sender: NSWindow) -> Bool {
        sender.orderOut(nil)
        return false  // keep the window (and the page's state) alive for the next "Open"
    }

    // MARK: - WKNavigationDelegate

    func webView(
        _ webView: WKWebView,
        decidePolicyFor navigationAction: WKNavigationAction
    ) async -> WKNavigationActionPolicy {
        guard let url = navigationAction.request.url else { return .cancel }
        if navigationAction.shouldPerformDownload { return .download }
        let isMainFrame = navigationAction.targetFrame?.isMainFrame ?? true
        switch NavigationPolicy.decide(with: policy, for: url, isMainFrame: isMainFrame) {
        case .allow: return .allow
        case .openInBrowser:
            if navigationAction.navigationType == .linkActivated { NSWorkspace.shared.open(url) }
            return .cancel
        case .cancel: return .cancel
        }
    }

    /// Responses the web view cannot display (or that ask to be saved) become downloads.
    func webView(
        _ webView: WKWebView,
        decidePolicyFor navigationResponse: WKNavigationResponse
    ) async -> WKNavigationResponsePolicy {
        let disposition = (navigationResponse.response as? HTTPURLResponse)?
            .value(forHTTPHeaderField: "Content-Disposition")?.lowercased()
        if disposition?.hasPrefix("attachment") == true || !navigationResponse.canShowMIMEType { return .download }
        return .allow
    }

    /// macOS may end the page's process while the app sits in the menu bar for days, leaving a blank window.
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        if let statusMessage {
            showStatus(statusMessage, show: false)
        } else {
            webView.reload()
        }
    }

    func webView(_ webView: WKWebView, navigationAction: WKNavigationAction, didBecome download: WKDownload) {
        download.delegate = self
    }

    func webView(_ webView: WKWebView, navigationResponse: WKNavigationResponse, didBecome download: WKDownload) {
        download.delegate = self
    }

    // MARK: - WKDownloadDelegate

    func download(
        _ download: WKDownload,
        decideDestinationUsing response: URLResponse,
        suggestedFilename: String
    ) async -> URL? {
        let panel = NSSavePanel()
        panel.nameFieldStringValue = suggestedFilename
        guard panel.runModal() == .OK, let destination = panel.url else { return nil }
        do {
            let staged = try StagedDownload(destination: destination)
            downloads[ObjectIdentifier(download)] = staged
            return staged.temporary
        } catch {
            showSaveFailure(error)
            return nil
        }
    }

    func downloadDidFinish(_ download: WKDownload) {
        guard let staged = downloads.removeValue(forKey: ObjectIdentifier(download)) else { return }
        do {
            try staged.commit()
        } catch {
            showSaveFailure(error)
        }
    }

    func download(_ download: WKDownload, didFailWithError error: any Error, resumeData: Data?) {
        // No entry means the user cancelled the save panel: nothing to report.
        guard let staged = downloads.removeValue(forKey: ObjectIdentifier(download)) else { return }
        staged.discard()
        showSaveFailure(error)
    }

    private func showSaveFailure(_ error: any Error) {
        let alert = NSAlert()
        alert.alertStyle = .warning
        alert.messageText = localized("Could not save the file: %@", error.localizedDescription)
        alert.runModal()
    }

    // MARK: - WKUIDelegate

    /// `target="_blank"` links (documentation, release notes) open in the user's browser.
    func webView(
        _ webView: WKWebView,
        createWebViewWith configuration: WKWebViewConfiguration,
        for navigationAction: WKNavigationAction,
        windowFeatures: WKWindowFeatures
    ) -> WKWebView? {
        if let url = navigationAction.request.url, url.scheme == "http" || url.scheme == "https" {
            NSWorkspace.shared.open(url)
        }
        return nil
    }

    func webView(
        _ webView: WKWebView,
        runJavaScriptAlertPanelWithMessage message: String,
        initiatedByFrame frame: WKFrameInfo
    ) async {
        let alert = NSAlert()
        alert.messageText = message
        alert.runModal()
    }

    func webView(
        _ webView: WKWebView,
        runJavaScriptConfirmPanelWithMessage message: String,
        initiatedByFrame frame: WKFrameInfo
    ) async -> Bool {
        let alert = NSAlert()
        alert.messageText = message
        alert.addButton(withTitle: localized("OK"))
        alert.addButton(withTitle: localized("Cancel"))
        return alert.runModal() == .alertFirstButtonReturn
    }

    func webView(
        _ webView: WKWebView,
        runOpenPanelWith parameters: WKOpenPanelParameters,
        initiatedByFrame frame: WKFrameInfo
    ) async -> [URL]? {
        let panel = NSOpenPanel()
        panel.allowsMultipleSelection = parameters.allowsMultipleSelection
        panel.canChooseDirectories = parameters.allowsDirectories
        return panel.runModal() == .OK ? panel.urls : nil
    }
}

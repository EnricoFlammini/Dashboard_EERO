//
//  DiagnosticsReportTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests that the diagnostics text is complete and leaves out what must not be shared.
//

import Testing

@testable import DesktopCore

@Suite("Diagnostics report")
struct DiagnosticsReportTests {
    private func report(port: Int? = 57921, folder: String = "~/Library/Application Support/eero-dashboard") -> DiagnosticsReport
    {
        DiagnosticsReport(
            appName: "eero Dashboard", version: "1.8.4", build: "7", macOSVersion: "26.2", architecture: "arm64",
            port: port, dataFolder: folder, statusLevel: "issues", statusLines: ["1 of 3 eero nodes offline."])
    }

    @Test func textHasTheFactsASupportReaderNeeds() {
        let text = report().text
        #expect(text.contains("Version: 1.8.4 (build 7, test build)"))
        #expect(text.contains("macOS: 26.2 (arm64)"))
        #expect(text.contains("Backend: running on port 57921"))
        #expect(text.contains("Status: issues"))
        #expect(text.contains("  - 1 of 3 eero nodes offline."))
    }

    @Test func aReleaseBuildShowsTheImageBuildNumber() {
        var release = report()
        release.releaseBuild = "12"
        #expect(release.text.contains("Version: 1.8.4 (build 12, commit 7)"))
    }

    @Test func aStoppedBackendHasNoPort() {
        #expect(report(port: nil).text.contains("Backend: not running"))
    }

    @Test func homeFolderIsShortened() {
        #expect(
            DiagnosticsReport.shortened("/Users/anna/Library/Application Support/x", home: "/Users/anna")
                == "~/Library/Application Support/x")
        #expect(DiagnosticsReport.shortened("/Users/anna", home: "/Users/anna") == "~")
    }

    @Test func otherFoldersAreLeftAlone() {
        #expect(DiagnosticsReport.shortened("/Users/annabel/x", home: "/Users/anna") == "/Users/annabel/x")
        #expect(DiagnosticsReport.shortened("/Volumes/data/x", home: "/Users/anna") == "/Volumes/data/x")
        #expect(DiagnosticsReport.shortened("/x", home: "") == "/x")
        #expect(DiagnosticsReport.shortened("/x", home: "/") == "/x")
    }

    @Test func levelWordsAreFixedEnglish() {
        #expect(
            [ConnectionLevel.unknown, .connected, .issues, .disconnected].map(DiagnosticsReport.word(for:))
                == ["unknown", "connected", "issues", "disconnected"])
    }

    @Test func theNetworkNameNeverAppears() {
        #expect(DiagnosticsReport.redacted(.connectedNamed("Anna's Wi-Fi")) == .connected)
        #expect(DiagnosticsReport.redacted(.noInternet(network: "Anna's Wi-Fi")) == .noInternet(network: nil))
        #expect(DiagnosticsReport.redacted(.nodesOffline(1, of: 3)) == .nodesOffline(1, of: 3))
    }

    @Test func everyHomeFolderInATextIsShortened() {
        let text = "Failed: /Users/anna/x and /Users/anna/y (user /Users/anna)"
        #expect(DiagnosticsReport.scrubbed(text, home: "/Users/anna") == "Failed: ~/x and ~/y (user ~)")
        #expect(DiagnosticsReport.scrubbed(text, home: "") == text)
    }

    @Test func aPageUrlCarriesThePathAndTheToken() {
        let running = BackendController.Running(port: 57921, token: "tok", portChanged: false)
        #expect(
            running.url(path: "settings/updates").absoluteString == "http://127.0.0.1:57921/settings/updates?desktop_token=tok")
        #expect(running.dashboardURL.absoluteString == "http://127.0.0.1:57921/?desktop_token=tok")
    }
}

//
//  BackendCommandTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests for finding the backend, the launch token, navigation, page zoom and the icon style.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Backend command")
struct BackendCommandTests {
    /// A throwaway directory standing in for a checkout (or an app bundle's Resources).
    private func makeTemporaryDirectory() throws -> URL {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: url, withIntermediateDirectories: true)
        return url
    }

    @Test func explicitOverrideWins() throws {
        let command = try BackendCommand.resolve(
            environment: ["EERO_BACKEND_EXECUTABLE": "/opt/backend"], bundleResourceURL: nil, executablePath: "/x")
        #expect(command.executable.path == "/opt/backend")
        #expect(command.arguments == ["--exit-on-stdin-close"])
    }

    @Test func prefersTheBundledBinary() throws {
        let resources = try makeTemporaryDirectory()
        defer { try? FileManager.default.removeItem(at: resources) }
        let binary = resources.appendingPathComponent("backend/eero-dashboard")
        try FileManager.default.createDirectory(at: binary.deletingLastPathComponent(), withIntermediateDirectories: true)
        FileManager.default.createFile(
            atPath: binary.path, contents: Data("#!/bin/sh\n".utf8), attributes: [.posixPermissions: 0o755])

        let command = try BackendCommand.resolve(environment: [:], bundleResourceURL: resources, executablePath: "/x")
        #expect(command.executable == binary)
    }

    @Test func fallsBackToTheCheckoutLauncher() throws {
        let root = try makeTemporaryDirectory()
        defer { try? FileManager.default.removeItem(at: root) }
        let launcher = root.appendingPathComponent("desktop/backend/launcher.py")
        try FileManager.default.createDirectory(at: launcher.deletingLastPathComponent(), withIntermediateDirectories: true)
        FileManager.default.createFile(atPath: launcher.path, contents: Data())

        let executable = root.appendingPathComponent("desktop/macos/.build/debug/EeroDesktop").path
        let command = try BackendCommand.resolve(environment: [:], bundleResourceURL: nil, executablePath: executable)
        #expect(command.arguments == [launcher.path, "--exit-on-stdin-close"])
        #expect(command.workingDirectory?.standardizedFileURL == root.standardizedFileURL)
    }

    @Test func usesTheDevBackendRecordedInTheBundle() throws {
        let root = try makeTemporaryDirectory()
        let resources = try makeTemporaryDirectory()
        defer {
            try? FileManager.default.removeItem(at: root)
            try? FileManager.default.removeItem(at: resources)
        }
        let launcher = root.appendingPathComponent("desktop/backend/launcher.py")
        try FileManager.default.createDirectory(at: launcher.deletingLastPathComponent(), withIntermediateDirectories: true)
        FileManager.default.createFile(atPath: launcher.path, contents: Data())
        try Data("\(root.path)\n/bin/sh\n".utf8).write(to: resources.appendingPathComponent("dev-backend.txt"))

        let command = try BackendCommand.resolve(environment: [:], bundleResourceURL: resources, executablePath: "/nowhere/App")
        #expect(command.executable.path == "/bin/sh")
        #expect(command.arguments == [launcher.path, "--exit-on-stdin-close"])
    }

    @Test func ignoresABrokenDevBackendFile() throws {
        let resources = try makeTemporaryDirectory()
        defer { try? FileManager.default.removeItem(at: resources) }
        let file = resources.appendingPathComponent("dev-backend.txt")
        for contents in ["/only/one/line\n", "/no/such/root\n/no/such/python\n", "/tmp\n/etc/hosts\n"] {
            try Data(contents.utf8).write(to: file)
            #expect(BackendCommand.devBackend(in: resources, fileManager: .default) == nil)
        }
    }

    @Test func failsClearlyWhenNothingIsFound() {
        #expect(throws: BackendCommand.Failure.notFound) {
            try BackendCommand.resolve(environment: [:], bundleResourceURL: nil, executablePath: "/nowhere/EeroDesktop")
        }
    }

    @Test func launchTokensAreLongUniqueAndURLSafe() throws {
        let first = try LaunchToken.make()
        let second = try LaunchToken.make()
        #expect(first != second)
        #expect(first.count >= 43)
        #expect(first.allSatisfy { $0.isLetter || $0.isNumber || $0 == "-" || $0 == "_" })
    }
}

@Suite("Navigation policy")
struct NavigationPolicyTests {
    private let policy = NavigationPolicy(host: "127.0.0.1", port: 51234)

    @Test func allowsTheBackendOriginAndBlobDownloads() {
        #expect(policy.decide(for: URL(string: "http://127.0.0.1:51234/devices")!, isMainFrame: true) == .allow)
        #expect(policy.decide(for: URL(string: "blob:http://127.0.0.1:51234/abc")!, isMainFrame: true) == .allow)
        #expect(policy.decide(for: URL(string: "about:blank")!, isMainFrame: true) == .allow)
    }

    @Test func allowsOnlyTheStatusPageBeforeTheFirstLoad() {
        #expect(NavigationPolicy.decide(with: nil, for: URL(string: "about:blank")!, isMainFrame: true) == .allow)
        #expect(
            NavigationPolicy.decide(with: nil, for: URL(string: "http://127.0.0.1:51234/")!, isMainFrame: true) == .cancel)
    }

    @Test func sendsOtherWebLinksToTheBrowserOnlyFromTheMainFrame() {
        let external = URL(string: "https://example.com/docs")!
        #expect(policy.decide(for: external, isMainFrame: true) == .openInBrowser)
        #expect(policy.decide(for: external, isMainFrame: false) == .cancel)
    }

    @Test func refusesLookalikesAndOtherSchemes() {
        #expect(policy.decide(for: URL(string: "http://127.0.0.1:9999/")!, isMainFrame: true) == .openInBrowser)
        #expect(policy.decide(for: URL(string: "blob:http://evil.example/abc")!, isMainFrame: true) == .cancel)
        #expect(policy.decide(for: URL(string: "file:///etc/hosts")!, isMainFrame: true) == .cancel)
        #expect(policy.decide(for: URL(string: "about:srcdoc")!, isMainFrame: true) == .cancel)
    }
}

@Suite("Page zoom")
struct PageZoomTests {
    @Test func stepsStayOnTheGridAndInsideTheLimits() {
        var zoom = PageZoom.actualSize
        for _ in 0..<100 { zoom = PageZoom.zoomedIn(from: zoom) }
        #expect(zoom == 3.0)
        for _ in 0..<100 { zoom = PageZoom.zoomedOut(from: zoom) }
        #expect(zoom == 0.5)
        #expect(PageZoom.zoomedIn(from: 1.0) == 1.1)
        #expect(PageZoom.clamped(0.30000000001) == 0.5)
    }
}

@Suite("Menu bar icon style")
struct MenuBarIconStyleTests {
    @Test func storedValuesRoundTripAndUnknownOnesFallBack() {
        for style in MenuBarIconStyle.allCases { #expect(MenuBarIconStyle(stored: style.rawValue) == style) }
        #expect(MenuBarIconStyle(stored: nil) == .defaultStyle)
        #expect(MenuBarIconStyle(stored: "hologram") == .defaultStyle)
        #expect(MenuBarIconStyle.allCases.count == 3)
    }
}

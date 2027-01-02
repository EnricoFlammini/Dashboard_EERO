//
//  BuildLabel.swift
//  DesktopCore · Dashboard_EERO
//
//  Which build number people see: the image's BUILD_NUMBER for a release, the commit count for a test build.
//

import Foundation

/// The build number shown in About and Copy Diagnostics.
///
/// A release build carries the project's `BUILD_NUMBER` (`EeroReleaseBuild` in Info.plist), so the app and the Docker
/// image of the same release show the same version and build. Every other build (yours, or a pull request's) shows
/// its commit count and says it is a test build. The ordering that decides which copy stays open always uses the
/// commit count (`CFBundleVersion`), so a release never looks older than a test build made from newer code.
public struct BuildLabel: Equatable, Sendable {
    /// The number to show.
    public let number: String
    /// True when `number` is the image's `BUILD_NUMBER`.
    public let isRelease: Bool

    /// - Parameters:
    ///   - build: `CFBundleVersion`, the commit count.
    ///   - releaseBuild: `EeroReleaseBuild`; nil or blank for a test build.
    public init(build: String, releaseBuild: String?) {
        let release = releaseBuild?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""
        isRelease = !release.isEmpty
        number = isRelease ? release : build
    }

    /// English wording for the diagnostics report: "build 1" or "build 774, test build".
    public var englishText: String { isRelease ? "build \(number)" : "build \(number), test build" }
}

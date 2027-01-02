//
//  BuildLabelTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests which build number people see: the image's for a release, the commit count for a test build.
//

import Testing

@testable import DesktopCore

@Suite("Build label")
struct BuildLabelTests {
    @Test func aTestBuildShowsTheCommitCountAndSaysSo() {
        let label = BuildLabel(build: "774", releaseBuild: nil)
        #expect(label.number == "774")
        #expect(!label.isRelease)
        #expect(label.englishText == "build 774, test build")
    }

    @Test func aReleaseBuildShowsTheImageBuildNumber() {
        let label = BuildLabel(build: "774", releaseBuild: "12")
        #expect(label.number == "12")
        #expect(label.isRelease)
        #expect(label.englishText == "build 12")
    }

    @Test func aBlankReleaseKeyCountsAsATestBuild() {
        #expect(!BuildLabel(build: "5", releaseBuild: "").isRelease)
        #expect(!BuildLabel(build: "5", releaseBuild: " \n").isRelease)
        #expect(BuildLabel(build: "5", releaseBuild: " 9\n").number == "9")
    }
}

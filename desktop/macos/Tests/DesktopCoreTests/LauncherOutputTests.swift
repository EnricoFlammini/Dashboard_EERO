//
//  LauncherOutputTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Tests for the launcher's stdout contract and line reassembly.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Launcher output")
struct LauncherOutputTests {
    @Test func parsesPortAnnouncement() {
        #expect(LauncherOutput.parse(line: "EERO_DESKTOP_PORT=51234") == .port(51234))
        #expect(LauncherOutput.parse(line: "EERO_DESKTOP_PORT=51234\r") == .port(51234))
    }

    @Test func parsesPortChanged() {
        #expect(LauncherOutput.parse(line: "EERO_DESKTOP_PORT_CHANGED=1") == .portChanged)
    }

    @Test(arguments: [
        "EERO_DESKTOP_PORT=", "EERO_DESKTOP_PORT=abc", "EERO_DESKTOP_PORT=0", "EERO_DESKTOP_PORT=70000", "INFO: started", "",
    ])
    func ignoresEverythingElse(line: String) {
        #expect(LauncherOutput.parse(line: line) == nil)
    }

    @Test func reassemblesLinesAcrossChunks() {
        var splitter = LineSplitter()
        #expect(splitter.append(Data("EERO_DESK".utf8)).isEmpty)
        #expect(splitter.append(Data("TOP_PORT=80\nnext".utf8)) == ["EERO_DESKTOP_PORT=80"])
        #expect(splitter.append(Data(" line\n".utf8)) == ["next line"])
    }

    @Test func dropsAnEndlessLineInsteadOfGrowing() {
        var splitter = LineSplitter()
        #expect(splitter.append(Data(repeating: 0x41, count: 70_000)).isEmpty)
        #expect(splitter.append(Data("ok\n".utf8)) == ["ok"])
    }
}

//
//  LocalizationTests.swift
//  DesktopCoreTests · Dashboard_EERO
//
//  Keeps the English and Italian string files complete, in step with the code, and with matching placeholders.
//

import Foundation
import Testing

@testable import DesktopCore

@Suite("Localization")
struct LocalizationTests {
    private static let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
        .deletingLastPathComponent()

    /// Loads a .strings file the way the system does at runtime.
    private func table(_ language: String) throws -> [String: String] {
        let url = Self.root.appendingPathComponent("Resources/\(language).lproj/Localizable.strings")
        return try #require(NSDictionary(contentsOf: url) as? [String: String], "\(language) strings file does not parse")
    }

    private func placeholders(in text: String) -> [String] {
        let pattern = try! NSRegularExpression(pattern: #"%(?:\d+\$)?[@dsf]"#)
        return pattern.matches(in: text, range: NSRange(text.startIndex..., in: text)).map {
            // Ignore the position ("%1$d" and "%d" are the same kind of argument).
            String(text[Range($0.range, in: text)!]).replacingOccurrences(of: #"\d+\$"#, with: "", options: .regularExpression)
        }
    }

    @Test func webLanguagesMatchTheBackendCatalogs() throws {
        let catalogs = Self.root.deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent(
            "app/i18n_locales")
        let folders = try FileManager.default.contentsOfDirectory(atPath: catalogs.path).filter { !$0.hasPrefix(".") }
        #expect(Set(folders) == PreferredLanguage.webLanguages)
    }

    @Test func bothLanguagesHaveTheSameKeys() throws {
        let english = try table("en")
        let italian = try table("it")
        #expect(english.count > 40)
        #expect(Set(english.keys) == Set(italian.keys))
    }

    @Test func placeholdersMatchBetweenLanguages() throws {
        let english = try table("en")
        let italian = try table("it")
        for (key, value) in italian {
            #expect(placeholders(in: key) == placeholders(in: value), "placeholders differ for: \(key)")
        }
        #expect(english.allSatisfy { $0.key == $0.value })  // the English file is the identity: the key is the English text
    }

    @Test func everyStringTheCodeUsesIsTranslated() throws {
        let italian = try table("it")
        let sources = Self.root.appendingPathComponent("Sources/EeroDesktop")
        let pattern = try NSRegularExpression(pattern: #"localized\(\s*"((?:[^"\\]|\\.)*)""#)
        var used: Set<String> = []
        for file in try FileManager.default.contentsOfDirectory(at: sources, includingPropertiesForKeys: nil)
        where file.pathExtension == "swift" {
            let text = try String(contentsOf: file, encoding: .utf8)
            for match in pattern.matches(in: text, range: NSRange(text.startIndex..., in: text)) {
                used.insert(String(text[Range(match.range(at: 1), in: text)!]).replacingOccurrences(of: "\\\"", with: "\""))
            }
        }
        #expect(used.count > 40)
        let missing = used.subtracting(italian.keys)
        #expect(missing.isEmpty, "not in the string files: \(missing.sorted())")
    }
}

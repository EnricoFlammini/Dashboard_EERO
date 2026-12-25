//
//  PreferredLanguage.swift
//  DesktopCore · Dashboard_EERO
//
//  Maps the Mac's language list to a language the web UI supports.
//

import Foundation

/// The web UI's default language comes from `DASHBOARD_LANG`; the app sets it from the Mac's language list.
public enum PreferredLanguage {
    /// The languages the dashboard's catalogs cover (`app/i18n_locales`).
    public static let webLanguages: Set<String> = ["en", "it", "fr", "es", "de", "nl", "pt", "pl", "el"]

    /// The first of `preferred` (for example `["it-IT", "en-US"]`) that the web UI supports, as its two-letter code.
    public static func webLanguage(from preferred: [String]) -> String? {
        for tag in preferred {
            let code = String(tag.lowercased().prefix { $0 != "-" && $0 != "_" })
            if webLanguages.contains(code) { return code }
        }
        return nil
    }
}

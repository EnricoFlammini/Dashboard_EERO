//
//  LaunchToken.swift
//  DesktopCore · Dashboard_EERO
//
//  Generates the per-launch secret the backend requires on every request.
//

import Foundation
import Security

/// Random secret shared by the shell and the backend for one launch only.
public enum LaunchToken {
    /// The system random source failed; the shell must not start the backend without a token.
    public enum Failure: Error { case randomnessUnavailable(OSStatus) }

    /// Returns 32 random bytes as URL-safe base64, safe to put in a query string.
    public static func make() throws -> String {
        var bytes = [UInt8](repeating: 0, count: 32)
        let status = SecRandomCopyBytes(kSecRandomDefault, bytes.count, &bytes)
        guard status == errSecSuccess else { throw Failure.randomnessUnavailable(status) }
        return Data(bytes).base64EncodedString()
            .replacingOccurrences(of: "+", with: "-")
            .replacingOccurrences(of: "/", with: "_")
            .replacingOccurrences(of: "=", with: "")
    }
}

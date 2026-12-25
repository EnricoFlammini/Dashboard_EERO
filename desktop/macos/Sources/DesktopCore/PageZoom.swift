//
//  PageZoom.swift
//  DesktopCore · Dashboard_EERO
//
//  Zoom steps for the dashboard window, kept apart from AppKit so the limits are testable.
//

import Foundation

/// The zoom factor of the web page: 1.0 is actual size.
public enum PageZoom {
    public static let actualSize = 1.0
    /// The limits the menu commands stop at, and that a stored value is clamped back into.
    public static let range = 0.5...3.0
    /// One Zoom In/Out step. ``clamped(_:)`` snaps to a fixed 0.1 grid, so change both together.
    public static let step = 0.1

    /// The next step up (or down) from `zoom`, clamped to ``range``.
    public static func zoomedIn(from zoom: Double) -> Double { clamped(zoom + step) }
    public static func zoomedOut(from zoom: Double) -> Double { clamped(zoom - step) }

    /// Keeps the value inside ``range`` and on the 0.1 grid, so repeated steps never drift (1.0000000001).
    public static func clamped(_ zoom: Double) -> Double {
        let snapped = (zoom * 10).rounded() / 10
        return min(max(snapped, range.lowerBound), range.upperBound)
    }
}

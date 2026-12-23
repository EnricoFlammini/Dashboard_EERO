//
//  StatusIcon.swift
//  EeroDesktop · Dashboard_EERO
//
//  Draws the menu bar icon: the router glyph with a small status badge at its corner.
//

import AppKit
import DesktopCore

/// The menu bar image for a ``ConnectionLevel``.
enum StatusIcon {
    private static let canvas = NSSize(width: 24, height: 18)
    private static let badgeSize: CGFloat = 8

    /// Redrawn on every appearance change (light/dark menu bar), so the glyph never ends up black on black.
    static func image(for level: ConnectionLevel, accessibilityDescription: String) -> NSImage {
        let image = NSImage(size: canvas, flipped: false) { rect in
            drawRouter(in: rect)
            drawBadge(for: level, in: rect)
            return true
        }
        image.isTemplate = false  // a template would be flattened to one colour and lose the badge
        image.accessibilityDescription = accessibilityDescription
        return image
    }

    private static func drawRouter(in rect: NSRect) {
        // Palette colours are resolved here, at draw time, so they follow the current menu bar appearance.
        let configuration = NSImage.SymbolConfiguration(pointSize: 15, weight: .regular)
            .applying(NSImage.SymbolConfiguration(paletteColors: [.labelColor]))
        guard
            let glyph = NSImage(systemSymbolName: "wifi.router", accessibilityDescription: nil)?
                .withSymbolConfiguration(configuration)
        else { return }
        let origin = NSPoint(x: 1, y: (rect.height - glyph.size.height) / 2)
        glyph.draw(at: origin, from: .zero, operation: .sourceOver, fraction: 1)
    }

    /// Colour says the level; the shape repeats it for people who cannot tell the colours apart.
    private static func drawBadge(for level: ConnectionLevel, in rect: NSRect) {
        let box = NSRect(x: rect.maxX - badgeSize - 1, y: 1, width: badgeSize, height: badgeSize)
        let (path, color, filled) = shape(for: level, in: box)

        // A ring in the background colour keeps the badge readable over the glyph.
        NSColor.windowBackgroundColor.setStroke()
        path.lineWidth = 3
        path.stroke()

        color.setFill()
        color.setStroke()
        if filled {
            path.fill()
        } else {
            path.lineWidth = 1.5
            path.stroke()
        }
    }

    private static func shape(for level: ConnectionLevel, in box: NSRect) -> (NSBezierPath, NSColor, Bool) {
        switch level {
        case .connected:
            return (NSBezierPath(ovalIn: box), .systemGreen, true)
        case .issues:
            let triangle = NSBezierPath()
            triangle.move(to: NSPoint(x: box.midX, y: box.maxY + 0.5))
            triangle.line(to: NSPoint(x: box.maxX + 0.5, y: box.minY))
            triangle.line(to: NSPoint(x: box.minX - 0.5, y: box.minY))
            triangle.close()
            return (triangle, .systemYellow, true)
        case .disconnected:
            return (NSBezierPath(roundedRect: box.insetBy(dx: 0.5, dy: 0.5), xRadius: 1.5, yRadius: 1.5), .systemRed, true)
        case .unknown:
            return (NSBezierPath(ovalIn: box.insetBy(dx: 1, dy: 1)), .secondaryLabelColor, false)
        }
    }
}

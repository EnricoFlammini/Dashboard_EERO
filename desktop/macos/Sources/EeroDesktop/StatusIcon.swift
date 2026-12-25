//
//  StatusIcon.swift
//  EeroDesktop · Dashboard_EERO
//
//  Draws the menu bar icon in the chosen style, with the status badge at its corner.
//

import AppKit
import DesktopCore

/// The menu bar image for a ``ConnectionLevel`` in a ``MenuBarIconStyle``.
enum StatusIcon {
    private static let canvas = NSSize(width: 24, height: 18)
    private static let badgeSize: CGFloat = 7

    /// Redrawn on every appearance change (light/dark menu bar), so the glyph never ends up black on black.
    static func image(for level: ConnectionLevel, style: MenuBarIconStyle, accessibilityDescription: String) -> NSImage {
        let image = NSImage(size: canvas, flipped: false) { rect in
            switch style {
            case .router: drawRouter(in: rect)
            case .eero: drawDevice(for: level, body: NSRect(x: 2, y: 3.5, width: 16, height: 11), led: 7, in: rect)
            case .eeroSquare: drawDevice(for: level, body: NSRect(x: 3, y: 2.5, width: 13.5, height: 13), led: 6, in: rect)
            }
            drawBadge(for: level, in: rect)
            return true
        }
        image.isTemplate = false  // a template would be flattened to one colour and lose the badge
        image.accessibilityDescription = accessibilityDescription
        return image
    }

    /// The Wi-Fi router glyph, in the menu bar's own black/white.
    private static func drawRouter(in rect: NSRect) {
        // Palette colours are resolved here, at draw time, so they follow the current menu bar appearance.
        let configuration = NSImage.SymbolConfiguration(pointSize: 15, weight: .regular)
            .applying(NSImage.SymbolConfiguration(paletteColors: [.labelColor]))
        guard
            let glyph = NSImage(systemSymbolName: "wifi.router", accessibilityDescription: nil)?
                .withSymbolConfiguration(configuration)
        else { return }
        glyph.draw(at: NSPoint(x: 1, y: (rect.height - glyph.size.height) / 2), from: .zero, operation: .sourceOver, fraction: 1)
    }

    /// A front view of an eero: a soft rounded square with its LED bar low on the face.
    ///
    /// The body follows the menu bar's black/white (resolved at draw time); the LED takes the status colour,
    /// the way a real eero's light shows its state.
    private static func drawDevice(for level: ConnectionLevel, body: NSRect, led ledWidth: CGFloat, in rect: NSRect) {
        let outline = NSBezierPath(roundedRect: body.insetBy(dx: 0.7, dy: 0.7), xRadius: 4, yRadius: 4)
        outline.lineWidth = 1.4
        NSColor.labelColor.setStroke()
        outline.stroke()

        // The slight top edge gives the flat square a hint of depth, like the device seen from just above.
        let lid = NSBezierPath()
        lid.move(to: NSPoint(x: body.minX + 3.5, y: body.maxY - 3))
        lid.line(to: NSPoint(x: body.maxX - 3.5, y: body.maxY - 3))
        lid.lineWidth = 0.8
        NSColor.labelColor.withAlphaComponent(0.45).setStroke()
        lid.stroke()

        let led = NSBezierPath(
            roundedRect: NSRect(x: body.midX - ledWidth / 2, y: body.minY + 2.4, width: ledWidth, height: 2.2), xRadius: 1.1,
            yRadius: 1.1)
        ledColor(for: level).setFill()
        led.fill()
    }

    private static func ledColor(for level: ConnectionLevel) -> NSColor {
        switch level {
        case .connected: .systemGreen
        case .issues: .systemYellow
        case .disconnected: .systemRed
        case .unknown: .secondaryLabelColor
        }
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

#!/usr/bin/env swift
//
//  make-icons.swift
//  assets · Dashboard_EERO
//
//  Renders the app icon and the tray status icons for every desktop platform from one drawing.
//
//  Usage: swift make-icons.swift <output-dir>
//  Writes app-icon-<size>.png (16...1024) and tray-<level>-<dark|light>-<size>.png. build-icons.sh turns them
//  into AppIcon.icns (macOS) and app-icon.ico (Windows).
//
//  The app icon is the dashboard's own logo (the web app's `logo.svg`). The tray status icons are original and generic.
//  None of it uses the eero logo, wordmark, brand colours or an exact product shape (see AGENTS.md).
//

import AppKit

// MARK: - Rendering

/// Renders `draw` into a square PNG of `pixels` side. `draw` works in a 1024-unit square, origin bottom-left.
func renderPNG(pixels: Int, draw: () -> Void) -> Data {
    guard
        let bitmap = NSBitmapImageRep(
            bitmapDataPlanes: nil, pixelsWide: pixels, pixelsHigh: pixels, bitsPerSample: 8, samplesPerPixel: 4,
            hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0),
        let context = NSGraphicsContext(bitmapImageRep: bitmap)
    else { fatalError("Could not create a bitmap context") }
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = context
    context.cgContext.scaleBy(x: CGFloat(pixels) / 1024, y: CGFloat(pixels) / 1024)
    draw()
    NSGraphicsContext.restoreGraphicsState()
    guard let png = bitmap.representation(using: .png, properties: [:]) else { fatalError("PNG encoding failed") }
    return png
}

/// An sRGB colour from a 0xRRGGBB literal.
func color(_ hex: UInt32, alpha: CGFloat = 1) -> NSColor {
    NSColor(
        srgbRed: CGFloat((hex >> 16) & 0xFF) / 255, green: CGFloat((hex >> 8) & 0xFF) / 255,
        blue: CGFloat(hex & 0xFF) / 255, alpha: alpha)
}

/// Runs `body` with a drop shadow, restoring the graphics state so the shadow does not leak into later drawing.
func withShadow(color shadowColor: NSColor, offset: NSSize, blur: CGFloat, _ body: () -> Void) {
    NSGraphicsContext.saveGraphicsState()
    let shadow = NSShadow()
    shadow.shadowColor = shadowColor
    shadow.shadowOffset = offset
    shadow.shadowBlurRadius = blur
    shadow.set()
    body()
    NSGraphicsContext.restoreGraphicsState()
}

// MARK: - App icon

/// The dashboard's own logo (`app/static/icons/logo.svg`, 100-unit square): a blue tile, a white mesh of five nodes
/// and an amber hub. Coordinates below are the SVG's, mapped onto the 1024-unit canvas (y flipped).
func drawAppIcon() {
    // macOS icons leave a margin around the tile for the system shadow.
    let tile = NSRect(x: 100, y: 100, width: 824, height: 824)
    let unit = tile.width / 100
    func point(_ x: CGFloat, _ y: CGFloat) -> NSPoint {
        NSPoint(x: tile.minX + x * unit, y: tile.minY + (100 - y) * unit)
    }

    // The SVG's tile: straight sides with corner curves (radius 26).
    let tilePath = NSBezierPath()
    tilePath.move(to: point(26, 0))
    tilePath.line(to: point(74, 0))
    tilePath.curve(to: point(100, 26), controlPoint1: point(92, 0), controlPoint2: point(100, 8))
    tilePath.line(to: point(100, 74))
    tilePath.curve(to: point(74, 100), controlPoint1: point(100, 92), controlPoint2: point(92, 100))
    tilePath.line(to: point(26, 100))
    tilePath.curve(to: point(0, 74), controlPoint1: point(8, 100), controlPoint2: point(0, 92))
    tilePath.line(to: point(0, 26))
    tilePath.curve(to: point(26, 0), controlPoint1: point(0, 8), controlPoint2: point(8, 0))
    tilePath.close()

    withShadow(color: .black.withAlphaComponent(0.35), offset: NSSize(width: 0, height: -14), blur: 28) {
        color(0x1B3FC4).setFill()
        tilePath.fill()
    }
    NSGraphicsContext.saveGraphicsState()
    tilePath.addClip()
    // Top left to bottom right, as in the SVG.
    NSGradient(colors: [color(0x2F6BFF), color(0x1B3FC4)])?.draw(in: tile, angle: -45)

    // Nodes: top, upper left, upper right, lower left, lower right; the hub sits at (50, 54).
    let nodes = [point(50, 19.5), point(21, 42.5), point(79, 42.5), point(21, 80.5), point(79, 80.5)]
    let hub = point(50, 54)

    let outline = NSBezierPath()
    outline.move(to: nodes[0])
    outline.line(to: nodes[2])
    outline.line(to: nodes[4])
    outline.line(to: nodes[3])
    outline.line(to: nodes[1])
    outline.close()
    outline.lineWidth = 3.6 * unit
    outline.lineJoinStyle = .round
    NSColor.white.setStroke()
    outline.stroke()

    for node in nodes {
        let spoke = NSBezierPath()
        spoke.move(to: hub)
        spoke.line(to: node)
        spoke.lineWidth = 1.9 * unit
        NSColor.white.withAlphaComponent(0.55).setStroke()
        spoke.stroke()
    }
    for node in nodes {
        let radius = 6 * unit
        NSColor.white.setFill()
        NSBezierPath(ovalIn: NSRect(x: node.x - radius, y: node.y - radius, width: radius * 2, height: radius * 2)).fill()
    }
    let hubRadius = 8 * unit
    color(0xFFC24B).setFill()
    NSBezierPath(ovalIn: NSRect(x: hub.x - hubRadius, y: hub.y - hubRadius, width: hubRadius * 2, height: hubRadius * 2))
        .fill()
    NSGraphicsContext.restoreGraphicsState()
}

// MARK: - Tray status icons (Windows system tray; same shapes and colours as the macOS menu bar badge)

/// Mirrors `ConnectionLevel` in DesktopCore; the raw value names the tray PNGs.
enum Level: String, CaseIterable { case connected, issues, disconnected, unknown }

/// The badge and LED colour for a level (Apple's system green, yellow, red and grey).
func statusColor(_ level: Level) -> NSColor {
    switch level {
    case .connected: color(0x34C759)
    case .issues: color(0xFFCC00)
    case .disconnected: color(0xFF3B30)
    case .unknown: color(0x8E8E93)
    }
}

/// The wide device plus a badge, laid out like `StatusIcon.swift` (a 24x18 design), centred in a square.
func drawTrayIcon(level: Level, darkTray: Bool) {
    let unit = 1024.0 / 24.0
    NSGraphicsContext.current?.cgContext.scaleBy(x: unit, y: unit)
    NSGraphicsContext.current?.cgContext.translateBy(x: 0, y: (24 - 18) / 2)
    let ink = darkTray ? NSColor.white : NSColor.black

    let body = NSRect(x: 2, y: 3.5, width: 16, height: 11)
    let outline = NSBezierPath(roundedRect: body.insetBy(dx: 0.7, dy: 0.7), xRadius: 4, yRadius: 4)
    outline.lineWidth = 1.5
    ink.setStroke()
    outline.stroke()
    let seam = NSBezierPath()
    seam.move(to: NSPoint(x: body.minX + 3.5, y: body.maxY - 3))
    seam.line(to: NSPoint(x: body.maxX - 3.5, y: body.maxY - 3))
    seam.lineWidth = 0.9
    ink.withAlphaComponent(0.45).setStroke()
    seam.stroke()
    statusColor(level).setFill()
    NSBezierPath(roundedRect: NSRect(x: body.midX - 3.5, y: body.minY + 2.4, width: 7, height: 2.2), xRadius: 1.1, yRadius: 1.1)
        .fill()

    // Badge: colour and shape both carry the level.
    let box = NSRect(x: 24 - 7 - 1, y: 1, width: 7, height: 7)
    let path: NSBezierPath
    var filled = true
    switch level {
    case .connected: path = NSBezierPath(ovalIn: box)
    case .issues:
        path = NSBezierPath()
        path.move(to: NSPoint(x: box.midX, y: box.maxY + 0.5))
        path.line(to: NSPoint(x: box.maxX + 0.5, y: box.minY))
        path.line(to: NSPoint(x: box.minX - 0.5, y: box.minY))
        path.close()
    case .disconnected: path = NSBezierPath(roundedRect: box.insetBy(dx: 0.5, dy: 0.5), xRadius: 1.5, yRadius: 1.5)
    case .unknown:
        path = NSBezierPath(ovalIn: box.insetBy(dx: 1, dy: 1))
        filled = false
    }
    (darkTray ? color(0x202020) : color(0xF2F2F2)).setStroke()
    path.lineWidth = 2.4
    path.stroke()
    statusColor(level).setFill()
    statusColor(level).setStroke()
    if filled {
        path.fill()
    } else {
        path.lineWidth = 1.5
        path.stroke()
    }
}

// MARK: - Main

guard CommandLine.arguments.count == 2 else {
    FileHandle.standardError.write(Data("usage: swift make-icons.swift <output-dir>\n".utf8))
    exit(2)
}
let output = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
try FileManager.default.createDirectory(at: output, withIntermediateDirectories: true)

for size in [16, 24, 32, 48, 64, 128, 256, 512, 1024] {
    try renderPNG(pixels: size, draw: drawAppIcon).write(to: output.appendingPathComponent("app-icon-\(size).png"))
}
for level in Level.allCases {
    for (name, dark) in [("dark", true), ("light", false)] {
        for size in [16, 32, 64] {
            try renderPNG(pixels: size) { drawTrayIcon(level: level, darkTray: dark) }
                .write(to: output.appendingPathComponent("tray-\(level.rawValue)-\(name)-\(size).png"))
        }
    }
}
print("Wrote icons to \(output.path)")

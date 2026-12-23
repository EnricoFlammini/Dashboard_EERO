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
//  The artwork is original and generic: a rounded-square mesh node with a status LED, linked to other nodes.
//  It deliberately uses no eero logo, wordmark, brand colours or exact product shape (see AGENTS.md).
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

/// Navy-to-teal tile, a few linked mesh nodes, and a white device with a green LED in the middle.
func drawAppIcon() {
    // macOS icons leave a margin around the tile for the system shadow.
    let tile = NSRect(x: 100, y: 100, width: 824, height: 824)
    let tilePath = NSBezierPath(roundedRect: tile, xRadius: 185, yRadius: 185)

    withShadow(color: .black.withAlphaComponent(0.35), offset: NSSize(width: 0, height: -14), blur: 28) {
        color(0x12203F).setFill()
        tilePath.fill()
    }
    NSGraphicsContext.saveGraphicsState()
    tilePath.addClip()
    NSGradient(colors: [color(0x16305A), color(0x0F7C86)])?.draw(in: tile, angle: -50)
    NSGradient(colors: [NSColor.white.withAlphaComponent(0.14), NSColor.white.withAlphaComponent(0)])?
        .draw(in: NSRect(x: tile.minX, y: tile.midY, width: tile.width, height: tile.height / 2), angle: -90)

    // The mesh: lines from the centre device to three satellite nodes.
    let centre = NSPoint(x: 512, y: 520)
    let nodes = [NSPoint(x: 245, y: 745), NSPoint(x: 790, y: 770), NSPoint(x: 800, y: 290)]
    for node in nodes {
        let link = NSBezierPath()
        link.move(to: centre)
        link.line(to: node)
        link.lineWidth = 14
        link.lineCapStyle = .round
        NSColor.white.withAlphaComponent(0.32).setStroke()
        link.stroke()
    }
    for node in nodes {
        let ring = NSBezierPath(ovalIn: NSRect(x: node.x - 46, y: node.y - 46, width: 92, height: 92))
        color(0x0E2A4D, alpha: 0.55).setFill()
        ring.fill()
        let dot = NSBezierPath(ovalIn: NSRect(x: node.x - 30, y: node.y - 30, width: 60, height: 60))
        NSColor.white.withAlphaComponent(0.92).setFill()
        dot.fill()
    }

    // The device: a soft rounded square with a seam near the top and a status LED low on the face.
    let device = NSRect(x: centre.x - 215, y: centre.y - 190, width: 430, height: 390)
    let devicePath = NSBezierPath(roundedRect: device, xRadius: 135, yRadius: 135)
    withShadow(color: .black.withAlphaComponent(0.42), offset: NSSize(width: 0, height: -22), blur: 44) {
        NSGradient(colors: [color(0xFFFFFF), color(0xD3DCE6)])?.draw(in: devicePath, angle: -90)
    }
    NSColor.white.withAlphaComponent(0.7).setStroke()
    devicePath.lineWidth = 4
    devicePath.stroke()

    let seam = NSBezierPath()
    seam.move(to: NSPoint(x: device.minX + 105, y: device.maxY - 98))
    seam.line(to: NSPoint(x: device.maxX - 105, y: device.maxY - 98))
    seam.lineWidth = 9
    seam.lineCapStyle = .round
    NSColor.black.withAlphaComponent(0.12).setStroke()
    seam.stroke()

    let led = NSRect(x: centre.x - 88, y: device.minY + 78, width: 176, height: 32)
    withShadow(color: color(0x34C759, alpha: 0.85), offset: .zero, blur: 34) {
        color(0x34C759).setFill()
        NSBezierPath(roundedRect: led, xRadius: 16, yRadius: 16).fill()
    }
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

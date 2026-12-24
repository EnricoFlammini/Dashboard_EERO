//
//  main.swift
//  EeroDesktop · Dashboard_EERO
//
//  Entry point: creates the application and hands control to ``AppDelegate``.
//

import AppKit
import DesktopCore

// Top-level code runs on the main actor, which is where AppKit objects must live.
let application = NSApplication.shared
let delegate = AppDelegate()
application.delegate = delegate
// Dock icon on (default) or off (menu bar only): the "Show in Dock" menu item changes this at runtime.
application.setActivationPolicy(DockPreference.isShown() ? .regular : .accessory)
application.run()

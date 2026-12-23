//
//  main.swift
//  EeroDesktop · Dashboard_EERO
//
//  Entry point: creates the application and hands control to ``AppDelegate``.
//

import AppKit

// Top-level code runs on the main actor, which is where AppKit objects must live.
let application = NSApplication.shared
let delegate = AppDelegate()
application.delegate = delegate
application.setActivationPolicy(.regular)
application.run()

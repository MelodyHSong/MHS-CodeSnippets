# ⭐ Changelog — StellarClicker ⭐

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## ⭐ [1.0.0] - 2026-10-11

### Added
- **Initial Release of StellarClicker**: Full cosmic auto-clicker, key spammer, and macro workstation.
- **Ultra-Fast Auto Clicker**: Dual-mode CPS and millisecond interval controls with Left/Right/Middle/X1/X2 mouse support.
- **Precision Target System**: Cursor follow mode and fixed pixel coordinate locking with instant `F7` coordinate grab.
- **Humanized Jitter Engine**: Random timing variance (±5% to ±30%) to emulate natural finger taps.
- **Rapid-Fire Key Spammer**: Alphanumeric and gaming key spammer with Toggle and Hold Trigger modes.
- **Auto-Hold & Lock Toggles**: Continuous hold toggles for LMB (mining), RMB (aim/block), W (auto-walk), Shift (sprint), and Space (hover).
- **Macro Sequences Studio**: Visual step sequencer with delays, key taps, and mouse clicks, including built-in presets (RPG Skill Rotation, Auto-Mine, Double-Jump Air Dash).
- **Anti-AFK Assistant**: Idle prevention with subtle mouse wiggles, jumps, and walk nudges, with smart pause on active user input.
- **Compact Floating Mini HUD**: Toggleable multi-monitor friendly overlay with live click telemetry and quick action toggles.
- **Global Hotkey Daemon**: Low-latency `GetAsyncKeyState` listener supporting `F6` (Toggle), `F7` (Coordinate Grab), and `F8` (Panic Emergency Killswitch).
- **DirectInput Game Compatibility**: Hardware scan code mapping (`MapVirtualKeyW`) and 1ms multimedia timer resolution.
- **Cosmic Obsidian Theme**: High-contrast dark styling aligned with the Cassiopeia Studios aesthetic.
- **Packaging & Setup Utilities**: 1-click launcher (`run.bat`), PyInstaller builder (`build.bat`), and shortcut installer (`install.bat`).
- **Target Program / Active Window Assignment (Multi-Monitor Anti-Outside Click)**:
  - Moved the Target Window assignment to **Card 1** at the very top of the Auto Clicker tab with a prominent dropdown containing all active programs across all monitors.
  - Upgraded window enumeration using Windows `OpenInputDesktop(0, False, 0x0100)` and `EnumDesktopWindows` with `EnumWindows` fallback, reliably detecting game windows on any display (e.g., Roblox on primary monitor, VRChat on secondary monitor).
  - Added option `🌐 All Windows (Global / Any Application)` at the top of the dropdown for unrestricted clicking when desired.
  - Added one-click quick target preset chips (`Roblox`, `VRChat`, `🌐 All Windows`) and interactive `🖥️ Focus Game` button.
  - Auto-refreshes active window list whenever the user clicks to open the dropdown so newly opened games appear immediately.
  - Added multi-monitor coordinate warp safety in the Auto Clicker worker: if coordinates were previously grabbed on a secondary monitor (e.g., VRChat at negative coordinates), the clicker prevents warping onto the external monitor and keeps the cursor safely inside the target window.
  - Added auto-focus activation on clicker toggle to ensure the targeted game window receives input immediately without wandering to other monitors.
  - Integrated target window safety across Auto Clicker, Key Spammer, Auto-Hold Lock, and Macro Studio workers.
- **Normal Keys Assignable as Hotkey Toggles (`\`, `]`, `[`, `=`, `-`, etc.)**:
  - Expanded hotkey listener and `VK_MAP` to support normal keyboard keys and symbols (`\`, `]`, `[`, `=`, `-`, `` ` ``, `;`, `'`, `,`, `.`, `/`) alongside function keys, eliminating laptop Fn-lock issues and game shortcut conflicts.
  - Added interactive physical key capture button (`🎯 Bind Key`) in the Settings tab with real-time keypress capture.
  - Added one-click quick preset chips (`\`, `]`, `[`, `=`, `-`, `` ` ``, `F6`) on both the Auto Clicker execution console and Settings tab for instant hotkey switching.
  - Added focus protection preventing hotkey triggers while actively editing text fields inside the workstation.
  - Upgraded Windows input engine with fallback `VkKeyScanW` resolution for international and custom keyboard layouts.

### Fixed
- **Multi-Monitor Window Wandering Bug**: Fixed issue where toggling the auto clicker would jump to VRChat on a secondary monitor instead of remaining in the active Roblox window. Fixed coordinates are now validated against the target window's bounding box and default position mode is set to cursor follow.
- **Multi-Monitor Window Enumeration**: Windows running on interactive desktops across secondary displays are now fully enumerated via `OpenInputDesktop` and `EnumDesktopWindows`.
- **Hardware Scan Code Emulation**: Replaced virtual key character messages in the Key Spammer with DirectInput hardware scan codes via `SendInput(KEYEVENTF_SCANCODE = 0x0008)` so game engines (DirectX, Unreal, Unity) register physical keystrokes instead of dropping text characters.
- **Game Engine Polling Duration**: Upgraded key tap hold duration to 35ms–40ms, ensuring game loops running at 30Hz–144Hz reliably sample keystrokes across frame ticks.

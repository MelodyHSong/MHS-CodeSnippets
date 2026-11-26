# ⭐ Changelog ⭐

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## ⭐ [1.0.0] - 2026-10-31

### Added
- **Initial Release**: Ultra-low-latency Xbox One wired controller keymapper for Windows.
- **Lagless Polling Engine**: 250 Hz to 1000 Hz real-time background loop powered by `winmm` 1ms timer precision.
- **Hardware Scancode Injection**: Direct Windows `SendInput` using scan codes and extended flags for full compatibility with DirectX, Unreal, Unity, and anti-cheat systems.
- **Interactive Controller Schematic**: Real-time vector-rendered Xbox One controller with glowing buttons, moving analog sticks, trigger progress meters, and click-to-bind navigation.
- **24-Input Support**: Complete mapping support for face buttons (A, B, X, Y), bumpers (LB, RB), triggers (LT, RT), stick clicks (L3, R3), D-Pad, Guide, and stick directions.
- **Smooth Mouse Emulation**: Converts analog thumbstick deflection into smooth mouse cursor movement with linear and exponential sensitivity curves.
- **Turbo (Rapid-Fire) & Toggle Modes**: Per-button configurable turbo frequency (5-30 Hz) and latching toggle modes.
- **Profile Management**: Multi-profile system with built-in presets for FPS/Action (WASD + Mouse), Retro Platformer, and Desktop Media Navigation.
- **Haptic Vibration**: Dual-motor rumble diagnostics and testing.
- **Master Global Hotkey**: `F9` toggle to immediately start/pause mapping and release all inputs safely.
- **Desktop Packaging**: Automated PyInstaller spec and smart launcher `run.bat`.

# Changelog — Custom Resolution Adapter

All notable changes to **Custom Resolution Adapter** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-10-29

### Added
- **Initial Release** of **Custom Resolution Adapter** desktop workstation utility.
- **Multi-Monitor Display Detection**:
  - Full discovery of active GPUs, display adapters, and attached monitors via Win32 `EnumDisplayDevicesW`.
  - EDID parsing directly from Windows registry to retrieve real monitor names (LG, Samsung, ASUS, etc.), serial numbers, physical dimensions, and gamma.
  - Enumeration of all driver-exposed display modes with aspect ratios and refresh rates.
- **Resolution Studio**:
  - Real-time custom resolution generator for Width, Height, Refresh Rate, Color Depth, and Orientation.
  - Live aspect ratio analyzer computing simplified ratio, decimal ratio, and megapixel count.
  - Aspect ratio locking and quick scaling (`±10%`, snap to native width/height).
  - Proportional display framing preview simulation canvas.
- **Safety Fallback Modal**:
  - 15-second countdown timer dialog with animated progress bar for resolution tests.
  - Automatic rollback on timer expiration or `<Escape>` press to prevent black screen lockouts.
- **VESA Timing Synthesizer**:
  - High-precision VESA CVT-RB (Reduced Blanking) calculation for LCD/OLED high-refresh displays.
  - Legacy VESA CVT Standard calculation.
  - Real-time 18-byte VESA Detailed Timing Descriptor (DTD) hex synthesis.
  - Pixel clock, horizontal frequency, vertical frequency, and uncompressed data rate estimation.
- **EDID & Registry Overrides**:
  - Automatic `.reg` file generation injecting custom timing descriptors into Windows display registry.
  - 1-click binary EDID backup to `.bin`.
  - CRU-compatible timing parameters export.
- **Graphics Driver Reset**:
  - Windows graphics driver reload sequence trigger (`Win + Ctrl + Shift + B`) without restarting PC.
- **Curated & User Presets Library**:
  - Built-in presets for competitive stretched gaming (4:3, 5:4, 16:10), ultrawide emulation (21:9, 32:9), super-resolution DSR, and streaming sweet-spots (1664x936).
  - User custom preset creation, deletion, JSON export, and JSON import.
- **Windows Integration & Packaging**:
  - Smart launcher (`run.bat`), shortcut installer (`install.bat`), PyInstaller spec (`customresolutionadapter.spec`), and release packaging script (`package_release.py`).
  - High-resolution custom icon generated with Pillow (`assets/app_icon.ico`).

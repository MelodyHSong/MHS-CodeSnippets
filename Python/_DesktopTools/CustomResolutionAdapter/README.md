# ⭐ Custom Resolution Adapter ⭐

> "Advanced Windows Display Mode Manager, Custom Resolution Creator & VESA Timing Synthesizer"

![Windows 10/11 Compatible](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-blue?logo=windows)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-58a6ff?logo=python)
![License: MIT](https://img.shields.io/badge/License-MIT-f2cc60.svg)
![Aesthetics](https://img.shields.io/badge/Theme-Cosmic%20Dark-7ee787.svg)

**Custom Resolution Adapter** is a modern Windows desktop workstation utility designed to configure, calculate, test, and register custom display resolutions, aspect ratios, and detailed VESA video timings. It provides safe real-time resolution switching with an automatic black-screen prevention countdown, high-precision timing calculations (CVT / CVT-RB), 18-byte VESA Detailed Timing Descriptor (DTD) hex synthesis, and official Windows Registry EDID Override generation.

---

## 🌟 Key Features

### 🖥️ 1. Multi-Monitor Display Studio
- **Deep Hardware Discovery**: Automatically queries all attached display adapters (AMD Radeon, NVIDIA GeForce, Intel Arc/Iris) and monitors (`\\.\DISPLAY1`, `\\.\DISPLAY2`, etc.).
- **EDID Metadata Inspection**: Parses monitor model names (e.g. LG UltraGear, Samsung Odyssey), manufacturer IDs, serial numbers, screen dimensions in centimeters, and gamma curves from the Windows registry.
- **Dynamic Dimension & Ratio Controls**: Real-time entry of Width (px), Height (px), Refresh Rate (Hz), Color Depth (32-bit, 24-bit, 16-bit), and Orientation.
- **Real-Time Aspect Ratio Analyzer**: Instantly computes simplified ratio (`16:9`, `4:3`, `16:10`, `21:9`, `32:9`, `5:4`), decimal ratio, megapixels, and category classification.
- **Ratio Lock & Multipliers**: Lock aspect ratio while resizing, scale by `±10%`, or snap to native monitor width/height.
- **Framing Preview Simulation**: Proportional visual display framing preview showing how your custom resolution aligns within your physical display's aspect ratio.

### ⚡ 2. Black-Screen Safety Fallback System
- **15-Second Revert Countdown Modal**: When testing a resolution, a floating, top-most modal window gives a real-time countdown with an animated progress bar.
- **Instant Rollback**: If your monitor cannot handle the frequency or goes out-of-range, simply wait 15 seconds (or hit `<Escape>`) and the utility automatically restores your safe native resolution.
- **Zero Lockout Risk**: Never get locked out with an unusable display mode.

### ⏱️ 3. High-Precision VESA Timing Synthesizer
- **CVT-RB (Reduced Blanking)**: Computes optimal flat-panel LCD/OLED timings to maximize refresh rates over DisplayPort and HDMI cables while conserving pixel clock bandwidth.
- **CVT Standard**: Accurate legacy Coordinated Video Timings for standard CRT/projector displays.
- **Signal Frequency & Bandwidth Estimator**: Live calculation of Pixel Clock (MHz), Horizontal Frequency (kHz), Vertical Frequency (Hz), uncompressed data rate (Gbps), and display interface cable compatibility (HDMI 2.0 / DP 1.4+).
- **18-Byte VESA DTD Hex Generator**: Synthesizes the exact 18-byte Detailed Timing Descriptor hex string formatted for CRU (Custom Resolution Utility) or hardware injection.

### 🛠️ 4. Windows Registry EDID Override Generator
- **Driver-Level Custom Resolutions**: Generates clean `.reg` scripts to install custom resolution descriptors into Windows Display Driver registry paths (`HKLM\SYSTEM\CurrentControlSet\Enum\DISPLAY\...`).
- **Binary EDID Backup**: Export your monitor's original factory EDID as a `.bin` file with 1-click backup.
- **CRU Export**: Copies detailed timing specs directly formatted for ToastyX Custom Resolution Utility.

### ⚡ 5. Instant Graphics Driver Reload
- **No PC Reboot Needed**: One-click driver reload trigger simulating `Win + Ctrl + Shift + B` (Windows WDDM subsystem reset) to instantly refresh newly applied display settings and EDID overrides.

### 📚 6. Curated Presets Library
- **Competitive Esports / Stretched**:
  - `1440x1080 @ 144/240Hz` (HD 4:3 stretched for CS2 & Apex)
  - `1280x960 @ 144/240Hz` (Pro CS classic)
  - `1024x768 @ 144/240Hz` (Legacy competitive)
  - `1280x1024 @ 144/240Hz` (5:4 stretched for maximum hitbox width)
  - `1728x1080 @ 144/240Hz` (16:10 stretched)
- **Ultrawide & Cinema Emulation**:
  - `1920x810 @ 60/144Hz` (21:9 letterbox for cinema & wide FOV on 1080p)
  - `2560x1080 @ 60/144Hz` (21:9 ultrawide)
  - `3840x1620 @ 60/144Hz` (21:9 on 4K)
  - `3840x1080 @ 60/120Hz` (32:9 super ultrawide)
- **Downsampling / Super Resolution (DSR)**:
  - `2560x1440` on 1080p (1.77x downsampling)
  - `2880x1620` on 1080p (2.25x downsampling)
  - `3840x2160` (4K DSR)
- **Streaming & Content Creation**:
  - `1664x936 @ 60Hz` (Twitch sweet-spot resolution, block-aligned for 6000 kbps cap)
  - `1536x864 @ 60Hz`
- **Custom User Profiles**: Save, delete, export, and import custom JSON preset bundles.

---

## 🚀 Quick Start

### 1. Launch directly with Python
```bash
# Clone or navigate to the directory
cd "Python/_DesktopTools/CustomResolutionAdapter"

# Run the smart launcher (uses pythonw for consoleless launch)
run.bat

# Or run with Python directly
python app.py
```

### 2. Optional: Compile Standalone Windows Executable (.exe)
```bash
# Build standalone binary with PyInstaller
build.bat
```
The compiled executable will be output to: `dist/customresolutionadapter.exe`.

### 3. Desktop & Start Menu Shortcuts
```bash
# Install Desktop & Start Menu shortcuts (HKCU - no admin required)
install.bat

# Clean uninstaller
uninstall.bat
```

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `<F5>` or `<Ctrl+R>` | Rescan Windows display adapters and monitors |
| `<Ctrl+T>` | Test current custom resolution (triggers 15s safety modal) |
| `<Ctrl+S>` | Apply resolution for current Windows session |
| `<Return>` | Keep tested resolution (inside safety modal) |
| `<Escape>` | Revert tested resolution immediately (inside safety modal) |

---

## 🏗️ Architecture & Modules

```text
CustomResolutionAdapter/
├── app.py                      # Main Tkinter workstation entry point & UI controllers
├── display_api.py              # Win32 Display API (EnumDisplayDevices, ChangeDisplaySettingsEx, EDID parser)
├── timing_calc.py              # VESA CVT & CVT-RB timing calculator, DTD 18-byte synthesizer, .reg generator
├── presets.py                  # Curated resolution presets & custom profile management
├── safety_dialog.py            # Safe resolution test modal with 15s countdown timer
├── generate_icon.py            # Pillow multi-resolution .ico synthesizer
├── setup_integration.py        # Windows Shell integration & shortcut installer
├── customresolutionadapter.spec# Standalone PyInstaller compilation specification
├── package_release.py          # Release archiver with SHA-256 checksums
├── config.json                 # Persistent preferences and user preset state
├── run.bat                     # Smart multi-stage Windows launcher
├── build.bat                   # PyInstaller 1-click build runner
├── install.bat                 # 1-click shortcut installer
├── uninstall.bat               # Clean uninstaller
└── assets/
    └── app_icon.ico            # Multi-resolution application icon
```

---

## 📜 License

Created with celestial passion by **Melody H. Song (Cassiopeia Studios)**.  
Licensed under the [MIT License](file:///c:/Users/Melody/Desktop/Cassiopeia%20Studios/Codebase/MHS-CodeSnippets/Python/_DesktopTools/CustomResolutionAdapter/LICENSE).

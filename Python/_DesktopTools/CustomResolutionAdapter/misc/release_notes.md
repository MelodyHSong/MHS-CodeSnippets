<!-- [Template Tier: Tier 3 (Optional - Release Packaging & Notes)] -->

# ⭐ Custom Resolution Adapter v1.0.0 — Official Galactic Release 🛸

> *"Mastering display modes, competitive stretched resolutions, and VESA video timings."*

Welcome to the inaugural release of **Custom Resolution Adapter**! Crafted as a high-precision, cosmic workstation with deep Windows Display Subsystem integration, real-time VESA video timing calculations, 18-byte Detailed Timing Descriptor (DTD) hex synthesis, and official Windows Registry EDID Override generation.

---

## 🌟 Key Highlights & Features

### 🖥️ Multi-Monitor Display Studio
- Automatic discovery of active display adapters (AMD Radeon, NVIDIA GeForce, Intel) and monitors (`\\.\DISPLAY1`, `\\.\DISPLAY2`, etc.).
- Deep EDID registry parser extracting monitor model descriptors (LG UltraGear, Samsung Odyssey, etc.), serial numbers, physical dimensions in cm, and gamma curves.
- Dynamic input of Width, Height, Refresh Rate, Color Depth (32/24/16-bit), and Orientation.
- Aspect ratio analyzer computing simplified ratio, decimal ratio, and megapixel count.
- Lock aspect ratio toggle and quick multipliers (`±10%`, snap to native width/height).
- Proportional display framing preview simulation canvas.

### ⚡ Black-Screen Safety Fallback
- 15-second countdown timer modal with animated progress bar during resolution tests.
- Automatic rollback to previous working display mode on timeout or `<Escape>` press.
- Zero risk of being locked out with an out-of-range signal or black screen.

### ⏱️ VESA Timing Synthesizer & DTD Generator
- High-precision VESA CVT-RB (Reduced Blanking) calculation for modern LCD/OLED high-refresh displays.
- VESA CVT Standard calculation for legacy CRT/projector displays.
- Pixel clock, horizontal frequency, vertical frequency, and uncompressed bandwidth estimation with interface cable compatibility rating.
- 18-byte VESA Detailed Timing Descriptor (DTD) hex synthesis.

### 🛠️ Windows Registry EDID Overrides
- Automatic `.reg` file generation injecting custom timing descriptors directly into the Windows display registry.
- 1-click binary factory EDID backup to `.bin`.
- Custom Resolution Utility (CRU) compatible timing parameters export.

### ⚡ Graphics Driver Reload Sequence
- Reset Windows graphics subsystem (`Win + Ctrl + Shift + B`) without restarting PC.

### 📚 Curated Presets Library
- Competitive Stretched 4:3 & 5:4 (1440x1080, 1280x960, 1024x768, 1280x1024, 1728x1080).
- Ultrawide & Cinema Emulation (1920x810, 2560x1080, 3840x1620, 3840x1080).
- Downsampling / Super Resolution DSR (2560x1440, 2880x1620, 3840x2160).
- Streaming & Creator sweet-spots (1664x936, 1536x864, 1280x720).
- Custom user preset management with JSON import/export.

---

## ⌨️ Keyboard Shortcuts Reference

| Shortcut | Action |
| :--- | :--- |
| `<F5>` or `<Ctrl+R>` | Rescan display devices |
| `<Ctrl+T>` | Test custom resolution (safe 15s modal) |
| `<Ctrl+S>` | Apply resolution for current session |
| `<Return>` | Keep tested resolution |
| `<Escape>` | Revert tested resolution |

---

## 📦 Installation & Setup

### Running From Source
```bash
cd "Python/_DesktopTools/CustomResolutionAdapter"
run.bat
```

### Standalone Executable Build
```bash
build.bat
```

---

*Made with ♡ by MelodyHSong (Cassiopeia Studios)*

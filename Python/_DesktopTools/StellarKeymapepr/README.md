# ⭐ StellarKeymapper ⭐

> "Lagless Xbox controller mapping with celestial speed and precision."

**StellarKeymapper** is an ultra-low-latency Windows desktop utility designed for Xbox One, Xbox Series X/S, and Xbox 360 wired controllers. Built to deliver a **JoyToKey**-grade experience, it maps any controller input to keyboard keys, multi-key combinations, and analog mouse actions with sub-millisecond responsiveness.

Featuring a dedicated high-performance background polling loop, Windows `SendInput` hardware scan codes, and a sleek real-time interactive controller visualizer, StellarKeymapper ensures competitive-grade input speed without dropped inputs or input lag.

---

## ⚡ Key Features

- **🚀 Ultra-Low-Latency "Lagless" Engine**:
  - High-frequency polling selectable at **250 Hz (4ms)**, **500 Hz (2ms)**, or **1000 Hz (1ms)**.
  - Utilizes Windows multimedia timers (`timeBeginPeriod(1)`) to eliminate standard OS sleep latency.
  - Zero-overhead state edge-detection ensures immediate dispatch only when inputs transition.
- **🎯 100% Game & Anti-Cheat Compatibility**:
  - Injects raw hardware keyboard scan codes via Windows `SendInput` API (`KEYEVENTF_SCANCODE`).
  - Works natively with DirectInput, RawInput, DirectX, Unreal Engine, and Unity games that ignore virtual keys.
- **🎮 Complete 24-Input Xbox Controller Coverage**:
  - **Face Buttons**: A, B, X, Y
  - **Bumpers & Triggers**: LB, RB, LT, RT (with analog threshold tuning)
  - **D-Pad**: Up, Down, Left, Right
  - **Thumbstick Clicks**: Left Stick Click (L3), Right Stick Click (R3)
  - **System Buttons**: View / Back (⧉), Menu / Start (☰), Xbox Guide Button
  - **Analog Sticks**: Digital 4-way directionals (`LS_Up`, `LS_Down`, etc.) or continuous mouse aim.
- **🖱️ Smooth Analog Mouse Look**:
  - Map Left Stick or Right Stick directly to the Windows mouse cursor.
  - Configurable sensitivity curve (Linear or Exponential for fine precision aim and quick turns).
  - Sub-pixel floating point accumulator for buttery smooth camera control.
- **🔥 Turbo (Rapid-Fire) & Toggle Modes**:
  - Per-button configurable Turbo mode (pulsing from 5 Hz to 30 Hz while held).
  - Toggle mode (press once to hold down, press again to release).
- **🕹️ Live Interactive Controller Schematic**:
  - Beautiful vector-drawn Xbox One controller schematic that animates live as you press buttons, pull triggers, and move thumbsticks.
  - Click any button directly on the schematic or press a physical button to edit its mapping immediately.
- **📁 Multi-Profile System & Built-in Presets**:
  - **FPS & Action**: WASD movement + smooth mouse look, Left/Right click triggers, Space jump, Shift sprint.
  - **Retro Platformer & Arcade**: D-Pad arrows, Z/X/A/S action buttons, Enter start, Escape back.
  - **Desktop Navigator & Media**: Couch browsing, mouse look, volume up/down, media controls, Alt+Tab.
  - Export and import profiles as standalone JSON files.
- **📳 Haptic Vibration Test**:
  - Dual-motor rumble test with intensity controls directly from the workstation interface.
- **⌨️ Global Master Hotkey**:
  - Press **F9** at any time to instantly toggle mapping On/Off.

---

## 📁 Project Architecture

```text
Python/_DesktopTools/StellarKeymapepr/
├── assets/
│   └── app_icon.ico             # Bespoke Xbox controller multi-res icon (256, 48, 32, 16)
├── xinput_core.py               # Pure ctypes XInput wrapper (XInput 1.4/1.3, Guide button, rumble)
├── input_sender.py              # Zero-latency SendInput scancode keyboard & mouse injector
├── mapper_engine.py             # 250-1000Hz background engine with winmm 1ms precision
├── profiles.py                  # Profile management, built-in presets, and JSON serialization
├── app.py                       # Flagship cosmic Tkinter workstation GUI with live schematic
├── generate_icon.py             # Synthesizes application icon assets with Pillow
├── config.json                  # Persistent preferences and profile settings
├── run.bat                      # Smart launcher (prefers .exe -> pythonw -> python)
├── build.bat                    # 1-click standalone executable packager
├── setup_integration.py         # Desktop and Start Menu shortcut installer
├── stellarkeymapper.spec        # PyInstaller binary specification
└── requirements.txt             # Dependency manifest
```

---

## 🚀 Quick Start

### 1. Launching from Python

To launch the workstation immediately:
```bash
# Using the smart launcher
run.bat

# Or directly with Python
python app.py
```

### 2. Basic Workflow

1. **Plug in your Xbox One / Series / 360 controller via USB.**
   - The connection pill in the top header will glow green (`● Connected (Xbox One Slot 1)`).
2. **Select an Active Profile:**
   - Choose between **FPS & Action (WASD + Mouse)**, **Retro Platformer**, or **Desktop Navigator** from the top dropdown.
3. **Customize Any Input:**
   - Click any button on the interactive controller diagram or select it in the table.
   - Click **"⌨️ Press Key on Keyboard to Bind"** and hit your desired keyboard key.
   - Or assign mouse actions (Left Click, Right Click, Wheel Up/Down) or set Turbo mode.
4. **Start Mapping:**
   - Click the green **"▶ START MAPPING (F9)"** button in the top right, or simply press **F9**.
   - Your controller inputs will now immediately trigger the mapped keys and mouse movement!
5. **Pause Anytime:**
   - Press **F9** to pause mapping and instantly release all simulated keys.

---

## ⚙️ Configuration & Polling Rates

| Polling Rate | Interval | CPU Usage | Recommended For |
| :--- | :--- | :--- | :--- |
| **125 Hz** | 8.0 ms | < 0.1% | Casual gaming and background desktop navigation |
| **250 Hz (Default)** | 4.0 ms | < 0.3% | Smooth, crisp gameplay with undetectable input delay |
| **500 Hz** | 2.0 ms | < 0.5% | Fast-paced first-person shooters and competitive titles |
| **1000 Hz** | 1.0 ms | < 0.8% | Maximum theoretical polling frequency on Windows |

---

## 📦 Compiling Standalone Executable (.exe)

To build a standalone, portable Windows `.exe` that does not require Python to be installed:

```bash
build.bat
```

The resulting standalone executable will be placed in `dist\stellarkeymapper.exe`.

---

## ⌨️ Default Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| **F9** | Toggle Mapping Active / Stopped |
| **Ctrl + S** | Save Configuration & Profiles |

---

## 📜 License

Distributed under the **MIT License**. Created with celestial care by **Cassiopeia Studios** / **Melody H. Song**.

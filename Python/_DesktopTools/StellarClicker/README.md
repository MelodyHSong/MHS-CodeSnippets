# ⭐ StellarClicker ⭐

> "Precision hardware automation under the stars — cosmic auto-clicking, rapid-fire spamming, and game macro workstation."

**StellarClicker** is a modern, high-performance Windows desktop gaming utility and hardware automation workstation developed for the **Cassiopeia Studios** desktop tool suite. Crafted with a sleek cosmic dark aesthetic, low-overhead native Win32 APIs, and DirectInput hardware scan code emulation, it provides reliable automated input for games that permit such utilities as well as desktop productivity tasks.

---

## 🌟 Key Features

### ⚡ 1. Ultra-Fast Precision Auto Clicker
- **Dual Speed Control**: Fine-tune your rate via **Clicks Per Second (CPS)** (1 to 100+ CPS) or direct **Milliseconds Interval** (down to 1ms).
- **Comprehensive Mouse Support**: Click using **Left**, **Right**, **Middle**, **Mouse 4 (Back)**, or **Mouse 5 (Forward)**.
- **Multiple Click Types**: Choose from **Single Click**, **Double Click**, or **Triple Click** bursts.
- **Target Coordinate Modes**:
  - **Follow Current Cursor**: Dynamically clicks wherever your mouse moves.
  - **Lock to Fixed Coordinates**: Clicks exact screen pixels `(X, Y)`.
  - **Quick Grab Hotkey (F7)**: Freeze and capture mouse coordinates instantly without tabbing out.
- **Humanized Jitter**: Optional random timing variance (±5% to ±30%) to simulate natural finger rhythm and bypass anti-cheat pattern detection.
- **Repeat Limits**: Run infinitely until toggled or stop automatically after $N$ clicks.

### 🪟 2. Target Program & Game Lock (Multi-Monitor Anti-Outside Protection)
- **Front & Center Card 1**: Dedicated active window selector placed prominently at the very top of the Auto Clicker workstation.
- **Multi-Monitor Active Windows Dropdown**: Enumerate all running games and desktop windows across all monitors via `OpenInputDesktop` and `EnumDesktopWindows` (e.g. Roblox on monitor 1, VRChat on monitor 2).
- **Global or Game-Locked**: Choose `🌐 All Windows (Global / Any Application)` for unrestricted clicking, or select your game (`Roblox`, `VRChat`, etc.) to lock clicks exclusively to that window.
- **Quick Preset Chips & Focus Button**: One-click quick presets (`Roblox`, `VRChat`, `🌐 All Windows`) and interactive `🖥️ Focus Game` button to bring your game to the foreground instantly.
- **Multi-Monitor Coordinate Warp Safety**: Protects against cursor warping onto secondary monitors. Even if coordinates were previously saved on an external display (like VRChat), StellarClicker validates bounds and centers within the target window instead of jumping screens.
- **Alt-Tab Unfocus Protection**: Automatically pauses auto-clicking, key spamming, and macros when you switch windows or the game loses foreground focus.
- **Multi-Monitor Boundary Protection**: Prevents stray clicks or keystrokes from firing into secondary monitors, Discord, web browsers, or movie players (e.g. VRChat) if your cursor leaves the game's boundaries.
- **Hardware Cursor Confinement (`ClipCursor`)**: Optionally locks your physical mouse cursor strictly within the game window borders during active sessions, preventing cursor slip in borderless windowed games.
- **Interactive Window Capture (`🎯 Grab Active (3s)`)**: 3-second countdown allows you to click or Alt-Tab into your game, automatically capturing its title and HWND without manual typing.
- **Auto-Resume**: Workers sleep in a lightweight non-blocking loop while outside or unfocused, instantly resuming operations the second you click back into the game.

### 🎯 3. Rapid-Fire Key Spammer
- **DirectInput Hardware Keystrokes**: Injects physical hardware scan codes (`KEYEVENTF_SCANCODE = 0x0008`) via Windows `SendInput`, ensuring games running on DirectX, DirectInput, Vulkan, Unreal, and Unity register the physical key presses rather than dropping text character messages.
- **Game-Safe Hold Duration**: Keystrokes are held down for 35ms–40ms, ensuring game loops running at 30Hz–144Hz reliably sample the key-down state across frame updates.
- **Physical Key Binding (`🎯 Press Key to Bind`)**: Click to capture any physical key on your keyboard or select from quick chips (`E`, `F`, `Space`, `Q`, `R`, `W`, `1`, `2`, `3`, `4`, `Shift`, `Ctrl`, `Tab`, `Enter`).
- **Live Hardware Scan Code Readout**: Real-time badge display showing the registered Make scan code (e.g. `Scan: 0x12` for `E`).
- **Dual Fire Modes**:
  - **Toggle Mode**: Tap your hotkey (`F6`) once to start firing continuously, tap again to disengage.
  - **Hold Trigger Mode**: Fires rapid bursts only while the target trigger key is held physically.
- **Humanized Variance**: Applies micro timing variations between keystrokes.

### 🔒 3. Auto-Hold & Key Lock Toggles
- **Eliminate Hand Fatigue**: Toggle holding buttons down for continuous actions:
  - **Left Click Down**: Endless mining, continuous firing, or chopping.
  - **Right Click Down**: Aim-down-sights (ADS), power charging, or shield blocking.
  - **Key 'W' Down**: Seamless auto-walk and auto-run.
  - **Key 'Shift' Down**: Auto-sprint.
  - **Key 'Space' Down**: Auto-hover, gliders, or swimming.
  - **Custom Key Down**: Hold any keyboard key indefinitely.
- **Safety Auto-Release**: Disengages immediately on toggle or through the Panic Killswitch.

### 📜 4. Multi-Step Action Sequences & Macro Studio
- **Visual Action Builder**: Chain together sequenced steps with precise timings:
  - `Key Tap` / `Key Down` / `Key Up`
  - `Mouse Click` / `Mouse Down` / `Mouse Up`
  - `Delay (ms)`
- **Preset Macro Profiles Included**:
  - **RPG Skill Rotation**: Cast Skill 1 $\rightarrow$ 250ms $\rightarrow$ Skill 2 $\rightarrow$ 250ms $\rightarrow$ LMB Attack $\rightarrow$ Cooldown.
  - **Auto Mine & Collect**: Hold LMB 1.5s $\rightarrow$ Release $\rightarrow$ Tap 'E' $\rightarrow$ Buffer delay.
  - **Double-Jump & Air Dash**: Jump $\rightarrow$ 120ms apex $\rightarrow$ Double Jump $\rightarrow$ 100ms $\rightarrow$ Air Dash (Shift).
- **Profile Management**: Create, edit, and save unlimited custom macro profiles in persistent JSON storage.
- **Loop Controls**: Run continuously or repeat for a fixed number of loops.

### 🛡️ 5. Anti-AFK & Keep-Alive Assistant
- **Prevent Idle Kicks**: Keeps your game or queue lobby active during bio breaks and crafting queues.
- **Humanized Actions**:
  - **Subtle Mouse Jiggle**: Shifts cursor 3 pixels and immediately restores exact original position.
  - **Occasional Jump**: Taps Spacebar once per cycle.
  - **Walk Nudge**: Quick micro-step forward and back.
- **Smart Pause on Activity**: Automatically pauses and resets the idle countdown if you actively move the mouse or type!

### 🪟 6. Compact Floating Mini HUD Mode
- **Multi-Monitor Friendly**: Built specifically for dual/multi-monitor setups.
- **Switch with 1 Click**: Minimize the full workstation window into a sleek, pinned cosmic pill overlay.
- **Essential Controls in View**: Displays the active module, live status badge (`● RUNNING` / `● IDLE`), real-time click counter, Start/Stop button, and Emergency Panic button.
- **Expand Anytime**: Restore the full workstation instantly with `⛶ Full Window`.

### 🛡️ 7. Emergency Safety & DirectInput Compatibility
- **Panic Emergency Killswitch (`F8` / `ESC`)**: Immediately terminates all workers, disengages active locks, releases all held keyboard/mouse inputs, and sounds a warning tone.
- **DirectInput / DirectX Game Support**: Uses hardware scan codes (`MapVirtualKeyW`) so modern DirectX, OpenGL, and Unreal/Unity games recognize simulated keystrokes.
- **High-Precision Windows Multimedia Timer**: Engages `timeBeginPeriod(1)` to enable sub-millisecond timer resolution for 50+ CPS speeds.
- **Audio Sound Cues**: Non-blocking audio chimes announce Start, Stop, and Panic events.

---

## ⌨️ Flexible Global Hotkeys & Normal Key Toggles

StellarClicker lets you assign **any physical keyboard key** — including normal symbol keys like `\`, `]`, `[`, `=`, `-`, and `` ` `` — as your global Start/Stop toggle, coordinate grab, or panic killswitch. Normal symbol keys avoid common Fn-lock issues on laptops and prevent clashing with Windows shortcuts (like Alt+F4 or F11 fullscreen).

| Default Hotkey | Action | Recommended Normal Key Alternatives | Description |
| :---: | :--- | :---: | :--- |
| **`\`** or **`F6`** | **Start / Stop Toggle** | `\`, `]`, `[`, `=`, `-`, `` ` ``, `Insert` | Starts or stops the currently active module (Clicker, Spammer, Macro, Hold Lock, Anti-AFK). |
| **`F7`** | **Grab Mouse Coordinates** | `[`, `]`, `Home`, `PageUp` | Freezes current cursor position and sets Target X, Y coordinates. |
| **`F8`** | **Panic Emergency Killswitch** | `ESC`, `Pause`, `Delete` | Instantly halts all active actions and releases all held keys/mouse buttons. |

> **Interactive Key Binding**: Click **`🎯 Bind Key`** in the **⚙️ Settings** tab to capture any key press physically, or click any of the **Quick Preset Chips** (`\`, `]`, `[`, `=`, `-`, `` ` ``) directly on the **Auto Clicker** tab or Settings!

---

## 🚀 Quick Start & Installation

### Option 1: Run from Source (Python)

1. **Clone or navigate** to the tool directory:
   ```bash
   cd "Python\_DesktopTools\StellarClicker"
   ```

2. **Launch with 1 Click**:
   Double-click `run.bat` or run:
   ```bash
   python app.py
   ```
   *(The launcher automatically resolves `pythonw` for clean background execution).*

---

### Option 2: Compile Standalone Windows Executable (`.exe`)

1. **Install requirements** (Pillow & PyInstaller):
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the build script**:
   ```bash
   build.bat
   ```
   This compiles a standalone `dist\stellarclicker.exe` bundle with embedded multi-resolution icon assets.

---

### Option 3: Install Desktop & Start Menu Shortcuts

To register desktop and Start Menu shortcuts:
```bash
install.bat
```
To cleanly remove them:
```bash
uninstall.bat
```

---

## 📁 Project Structure

```text
StellarClicker/
├── assets/
│   └── app_icon.ico             # Synthesized multi-resolution cosmic clicker icon (256, 48, 32, 16)
├── .github/                     # GitHub issue templates and CI/CD actions
├── app.py                       # Core Tkinter workstation application & Win32 hardware engine
├── build.bat                    # 1-click standalone executable compiler
├── config.json                  # Default user preferences and saved macro profiles
├── generate_icon.py             # Pillow script that synthesizes cosmic cursor & click pulse icon
├── install.bat                  # 1-click shortcut installer
├── uninstall.bat                # 1-click shortcut uninstaller
├── package_release.py           # Release packager with SHA-256 checksums
├── requirements.txt             # Minimal dependencies (pillow, pyinstaller)
├── run.bat                      # Smart launcher (.exe -> pythonw -> python)
├── setup_integration.py         # Windows shortcut & shell integration manager
├── stellarclicker.spec          # PyInstaller build specification
├── CHANGELOG.md                 # Version release tracking
└── README.md                    # This user guide & technical reference
```

---

## 🎨 Cosmic Design System

StellarClicker follows the Cassiopeia Studios **Cosmic Obsidian Theme**:

| Token | Hex | Role |
| :--- | :--- | :--- |
| `BG_MAIN` | `#0d1117` | Deep space obsidian workstation canvas |
| `BG_PANEL` | `#161b22` | Card and module background panels |
| `BG_SURFACE` | `#21262d` | Elevated buttons and input frames |
| `BORDER_COLOR` | `#30363d` | Panel rim borders |
| `BORDER_ACTIVE` | `#58a6ff` | Focused active rims & Starlight Cyan accents |
| `ACCENT_CYAN` | `#58a6ff` | Primary starlight highlights |
| `ACCENT_GOLD` | `#f2cc60` | Celestial gold coordinates & presets |
| `ACCENT_MINT` | `#7ee787` | Active running pulse green |
| `ACCENT_CORAL` | `#f85149` | Panic Emergency Stop red |

---

## 📄 License & Attribution

Licensed under the **MIT License**. Created with ♡ by **MelodyHSong** for **Cassiopeia Studios**.  
*Automate responsibly in games and applications that permit automated inputs.*

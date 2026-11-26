# ⭐ StellarViewer 🛸

> **"Universal zero-dependency asset & file preview workstation — inspect 3D models (.fbx, .obj, .stl, .gltf), textures, fonts, audio waveforms, code, archives, and binary hex in one window."**

**StellarViewer** is a high-DPI Windows desktop utility that lets you preview and inspect game, creative, and developer assets without opening heavy external DCC apps (like Blender, Maya, Photoshop, or Audacity).

---

## ✨ Supported Asset Categories & Features

### 🧊 1. 3D Model Studio (`.fbx`, `.obj`, `.stl`, `.gltf`, `.glb`, `.ply`)
- **Pure-Python Binary & ASCII Kaydara FBX Parser**: Parses FBX 6.x–7.x+ binary nodes (with `zlib` decompression) and ASCII FBX files without requiring Autodesk FBX SDK or external 3D libraries.
- **Interactive 3D Viewport Canvas**:
  - **Orbit** (`Left-Click Drag`), **Pan** (`Right-Click Drag` or `Shift + Left-Click`), and **Zoom** (`MouseWheel`).
  - **4 Render Modes**: `Shaded + Wireframe`, `Solid Shaded` (studio directional + ambient lighting), `Wireframe`, and `Vertices` point cloud.
  - **3D Helpers**: Toggleable 3D Ground Grid, XYZ Orientation Gizmo, Camera Presets (`Iso`, `Front`, `Right`, `Top`), **Auto-Rotate Turntable**, and **PNG Snapshot Export**.
- **FBX & Scene Hierarchy Inspector**:
  - Inspects sub-meshes, vertex/polygon/triangle/edge counts, bounding box dimensions, scene graph nodes, materials, external texture references (with `[✓ Found]` / `[! External]` disk validation), skeleton deformer bones, and animation clips.

### 🖼️ 2. Image & Texture Inspector (`.png`, `.jpg`, `.webp`, `.gif`, `.bmp`, `.ico`, `.tga`, `.dds`, `.tif`, `.svg`)
- **RGBA Channel Isolation**: Switch between `RGBA`, `RGB`, `R`, `G`, `B`, and `A` (Alpha mask) with one click.
- **Background Modes**: Alpha Checkerboard (`🏁`), Dark Obsidian (`🌑`), Pure Black (`⬛`), and Pure White (`⬜`).
- **Live Pixel Eyedropper**: Hover over any pixel to inspect `(X, Y)` coordinates, `HEX (#RRGGBB)`, and `RGBA` values; right-click to copy the HEX color to the clipboard.
- **Animated GIF / WebP Playback**: Play/pause multi-frame animations and inspect EXIF & image telemetry.

### 🔤 3. Font Specimen & Glyph Studio (`.ttf`, `.otf`, `.woff`, `.fon`)
- **Live Type Waterfall**: Type custom specimen text or select presets (`Pangram`, `Alphabet`, `Game HUD`, `Code`) rendered across `12pt` to `82pt`.
- **Interactive Character & Glyph Map**: Browse Unicode blocks (`Basic Latin`, `Latin-1`, `Punctuation & Currency`, `Arrows & Math`, `Geometric Symbols`) and click any glyph to inspect its zoomed bounding box, baseline, and advance width (and copy the character to clipboard).
- **Pure-Python OpenType / TrueType (`SFNT`) Table Inspector**: Reads binary `name`, `head`, `hhea`, `maxp`, `OS/2`, and `post` tables (Copyright, Designer, License, Weight Class, Units Per Em, Ascender/Descender, and table checksums).

### 🎵 4. Audio Waveform & Player (`.wav`, `.mp3`, `.ogg`, `.flac`)
- **Stereo/Mono Peak Waveform Visualizer**: Renders a cosmic waveform envelope with a live clickable seek playhead.
- **Integrated Playback**: Play, Pause, Stop, Loop toggle, and Volume control, plus telemetry cards for Sample Rate (`Hz`), Channels, Bit Depth, Duration, and Peak Amplitude (`dBFS`).

### 📄 5. Code, Config, CSV Data Table & Archive Explorer
- **Syntax-Highlighted Code Viewer**: Supports `.json`, `.xml`, `.yaml`, `.toml`, `.md`, `.py`, `.cs`, `.cpp`, `.js`, `.ts`, `.shader`, `.hlsl`, `.glsl`, `.txt`, and `.log` with line numbers, in-file search (`Ctrl+F`), and 1-click JSON prettifying.
- **Interactive CSV / TSV Data Grid**: Automatically renders `.csv` and `.tsv` files into a multi-column table.
- **Archive Tree Inspector**: Inspect `.zip`, `.tar`, and `.gz` contents and compression ratios without extracting.
- **Universal Binary Hex + ASCII Inspector**: Inspect the raw hexadecimal bytes and ASCII representation of any file.

---

## 🚀 Quick Start

### Launch Directly
Double-click **`run.bat`** or run from Python:
```bash
python app.py
# Or open a specific file directly:
python app.py path/to/model.fbx
```

### Install Windows Explorer Right-Click Context Menu & Shortcuts
Double-click **`install.bat`** (or run `python setup_integration.py --install`) to register **"⭐ Preview with StellarViewer"** in the Windows Explorer right-click menu and create Desktop / Start Menu shortcuts.

### Build Standalone `.exe`
Double-click **`build.bat`** (or run `python package_release.py`) to compile `dist/stellarviewer.exe`.

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + O` | Open File dialog |
| `Alt + Left` / `PageUp` | Preview Previous File in folder |
| `Alt + Right` / `PageDown` | Preview Next File in folder |
| `Ctrl + F` | Switch to Code Search bar |
| `Ctrl + Q` | Quit StellarViewer |

---

## 📜 License

Licensed under the **MIT License** — Created by **MelodyHSong** (Cassiopeia Studios).

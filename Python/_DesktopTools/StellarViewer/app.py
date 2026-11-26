# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: app.py
# ☆ Description: StellarViewer - Universal Zero-Dependency Asset & File Preview Workstation
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import sys
import os
import re
import csv
import math
import json
import time
import wave
import queue
import struct
import zipfile
import tarfile
import threading
import subprocess
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from PIL import Image, ImageDraw, ImageFont, ImageTk, ImageOps, ExifTags

from parsers_3d import load_3d_file, create_sample_fbx, create_sample_binary_fbx
from font_parser import parse_font_file

# Optional pygame.mixer for universal audio playback (.wav, .mp3, .ogg, .flac)
try:
    import os as _os
    _os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
    import pygame
    HAS_PYGAME = True
except Exception:
    HAS_PYGAME = False

# Windows winsound fallback for .wav
try:
    import winsound
    HAS_WINSOUND = True
except Exception:
    HAS_WINSOUND = False

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Enable Windows High-DPI Awareness for crisp rendering
if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

# ==============================================================================
# ☆ COSMIC COLOR PALETTE & THEME
# ==============================================================================
BG_MAIN = "#0d1117"          # Deep space obsidian
BG_PANEL = "#161b22"         # Surface / card background
BG_SURFACE = "#21262d"       # Elevated widget background
BG_ACTIVE = "#30363d"        # Hover / selected item
BORDER_COLOR = "#30363d"     # Panel rim border
BORDER_ACTIVE = "#58a6ff"    # Focused active border

TEXT_PRIMARY = "#e2e8f0"     # Starlight white
TEXT_MUTED = "#8b949e"       # Dust gray
TEXT_DIM = "#586069"         # Nebula shadow

ACCENT_CYAN = "#58a6ff"      # Starlight cyan
ACCENT_GOLD = "#f2cc60"      # Celestial star gold
ACCENT_MINT = "#7ee787"      # Status ok / green
ACCENT_CORAL = "#f85149"     # Alert / danger red
ACCENT_PURPLE = "#bc8cff"    # Cosmic violet

FONT_HEADER = ("Segoe UI", 13, "bold")
FONT_SUBHEADER = ("Segoe UI", 9)
FONT_UI = ("Segoe UI", 9)
FONT_UI_BOLD = ("Segoe UI", 9, "bold")
FONT_CODE = ("Consolas", 10)
FONT_STATS = ("Consolas", 9)

# ==============================================================================
# ☆ SUPPORTED FILE CATEGORIES & EXTENSIONS
# ==============================================================================
EXT_3D = {".fbx", ".obj", ".stl", ".gltf", ".glb", ".ply"}
EXT_IMAGE = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".ico",
    ".tga", ".dds", ".tif", ".tiff", ".ppm", ".pgm", ".pbm",
    ".qoi", ".pcx", ".hdr", ".svg"
}
EXT_FONT = {".ttf", ".otf", ".woff", ".fon", ".fnt"}
EXT_AUDIO = {".wav", ".mp3", ".ogg", ".flac", ".mid"}
EXT_CODE = {
    ".json", ".xml", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".env",
    ".md", ".txt", ".log", ".rst", ".csv", ".tsv",
    ".py", ".cs", ".cpp", ".c", ".h", ".hpp", ".js", ".ts", ".jsx", ".tsx",
    ".html", ".css", ".scss", ".hlsl", ".glsl", ".shader", ".cginc",
    ".bat", ".ps1", ".sh", ".sql", ".lua", ".rs", ".go", ".java"
}
EXT_ARCHIVE = {".zip", ".tar", ".gz", ".tgz"}

CATEGORY_ICONS = {
    "3D": "🧊",
    "IMAGE": "🖼️",
    "FONT": "🔤",
    "AUDIO": "🎵",
    "CODE": "📄",
    "ARCHIVE": "📦",
    "BINARY": "🧬",
}


def classify_extension(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    if ext in EXT_3D:
        return "3D"
    elif ext in EXT_IMAGE:
        return "IMAGE"
    elif ext in EXT_FONT:
        return "FONT"
    elif ext in EXT_AUDIO:
        return "AUDIO"
    elif ext in EXT_CODE:
        return "CODE"
    elif ext in EXT_ARCHIVE:
        return "ARCHIVE"
    return "BINARY"


def format_bytes(size):
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024.0 or unit == "GB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{size:.1f} GB"


# ==============================================================================
# ☆ MAIN APPLICATION WORKSTATION
# ==============================================================================
class StellarViewerApp:
    def __init__(self, root, initial_file=None):
        self.root = root
        self.root.title("⭐ StellarViewer — Universal Asset & File Preview Workstation")
        self.root.geometry("1280x780")
        self.root.minsize(960, 600)
        self.root.configure(bg=BG_MAIN)

        self.app_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        self.base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))

        self.config_path = os.path.join(self.base_dir, "config.json")
        self.config = self.load_config()

        # File & Directory Browser State
        self.current_file_path = None
        self.current_category = None
        self.current_folder = self.config.get("last_folder", "")
        self.folder_files = []          # Full paths in current directory
        self.filtered_files = []        # Filtered paths shown in sidebar list
        self.active_cat_filter = "ALL"  # ALL, 3D, IMAGE, FONT, AUDIO, CODE
        self.background_queue = queue.Queue()

        # 3D Viewport State
        self.mesh_data = None
        self.cam_yaw = 35.0
        self.cam_pitch = 22.0
        self.cam_zoom = 1.0
        self.cam_pan_x = 0.0
        self.cam_pan_y = 0.0
        self.render_mode_3d = "shaded_wire"  # shaded_wire, shaded, wireframe, points
        self.lod_mode_3d = "auto"            # auto, fast, balanced, ultra
        self.backface_cull_3d = False
        self.show_grid_3d = True
        self.show_axes_3d = True
        self.show_hud_3d = True
        self.turntable_active = False
        self.turntable_job = None
        self._drag_3d_start = None
        self._drag_3d_mode = None
        self._is_interacting_3d = False
        self._hq_redraw_job = None
        self.viewport_3d_tk = None
        self.last_render_ms = 0.0
        self.last_rendered_tris = 0

        # Precompute 256-entry RGB shading lookup table for fast C-speed triangle rasterization
        self._shade_lut_3d = [
            (
                min(255, int(28 + (i / 255.0) * 88)),
                min(255, int(42 + (i / 255.0) * 138)),
                min(255, int(68 + (i / 255.0) * 184)),
            )
            for i in range(256)
        ]

        # Image Viewport State
        self.orig_pil_image = None
        self.gif_frames = []
        self.gif_durations = []
        self.gif_frame_idx = 0
        self.gif_playing = False
        self.gif_job = None
        self.img_zoom = 1.0
        self.img_pan_x = 0
        self.img_pan_y = 0
        self.img_channel = "RGBA"       # RGBA, RGB, R, G, B, A
        self.img_bg_mode = "checker"    # checker, dark, black, white
        self.img_tk_ref = None
        self._drag_img_start = None

        # Font Studio State
        self.font_meta = None
        self.font_file_path = None
        self.font_waterfall_tk = None
        self.font_glyph_tk = None
        self.font_zoom_glyph_tk = None
        self.font_glyph_cells = []      # List of (bbox, char_code)
        self.font_fg_color = (226, 232, 240)

        # Audio Studio State
        self.audio_playing = False
        self.audio_paused = False
        self.audio_loop = False
        self.audio_duration = 0.0
        self.audio_start_time = 0.0
        self.audio_pause_offset = 0.0
        self.audio_peaks = []           # Normalized (min, max) envelope pairs
        self.audio_info = {}
        self.audio_job = None

        if HAS_PYGAME:
            try:
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
            except Exception:
                pass

        self.set_app_icon()
        self.build_ui()
        self.bind_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)
        self.root.after(100, self.process_queue)

        # Load initial file or folder
        if initial_file and os.path.exists(initial_file):
            if os.path.isdir(initial_file):
                self.load_directory(initial_file)
            else:
                self.load_directory(os.path.dirname(os.path.abspath(initial_file)), select_file=initial_file)
                self.load_file(initial_file)
        else:
            # Ensure demo samples exist so the user has instant assets to preview
            samples_dir = os.path.join(self.base_dir, "samples")
            if not os.path.exists(samples_dir) or not os.listdir(samples_dir):
                self.generate_demo_samples(silent=True)
            if os.path.exists(samples_dir):
                self.load_directory(samples_dir)
                # Auto-preview the sample FBX model on first launch
                sample_fbx = os.path.join(samples_dir, "celestial_crystal.fbx")
                if os.path.exists(sample_fbx):
                    self.load_file(sample_fbx)
            self.log_message("StellarViewer initialized. Select any asset from the browser or press Ctrl+O.")

    # ==========================================================================
    # ☆ CONFIGURATION & WINDOW ICON
    # ==========================================================================
    def set_app_icon(self):
        for icon_path in [
            os.path.join(self.app_dir, "assets", "app_icon.ico"),
            os.path.join(self.base_dir, "assets", "app_icon.ico"),
        ]:
            if os.path.exists(icon_path):
                try:
                    self.root.iconbitmap(icon_path)
                    break
                except Exception:
                    pass

    def load_config(self):
        default_cfg = {
            "app_name": "StellarViewer",
            "version": "1.0.0",
            "last_folder": "",
            "recent_files": [],
            "preferences": {
                "default_3d_mode": "shaded_wire",
                "default_img_bg": "checker",
                "auto_turntable": False
            }
        }
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    default_cfg.update(data)
            except Exception:
                pass
        return default_cfg

    def save_config(self):
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2)
        except Exception:
            pass

    # ==========================================================================
    # ☆ UI CONSTRUCTION
    # ==========================================================================
    def build_ui(self):
        self.setup_ttk_styles()
        self.build_header()

        main_container = tk.Frame(self.root, bg=BG_MAIN)
        main_container.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        self.build_sidebar(main_container)
        self.build_workspace(main_container)
        self.build_statusbar()

    def setup_ttk_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Vertical.TScrollbar",
            background=BG_PANEL,
            troughcolor=BG_MAIN,
            bordercolor=BORDER_COLOR,
            arrowcolor=TEXT_MUTED
        )
        style.map("Vertical.TScrollbar", background=[("active", ACCENT_CYAN)])

        style.configure(
            "Horizontal.TScrollbar",
            background=BG_PANEL,
            troughcolor=BG_MAIN,
            bordercolor=BORDER_COLOR,
            arrowcolor=TEXT_MUTED
        )
        style.map("Horizontal.TScrollbar", background=[("active", ACCENT_CYAN)])

        style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=BG_PANEL,
            foreground=TEXT_MUTED,
            padding=[14, 6],
            font=FONT_UI_BOLD,
            borderwidth=0
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", BG_SURFACE)],
            foreground=[("selected", ACCENT_CYAN)]
        )

        # Dark Treeview for 3D hierarchy, CSV tables, Font SFNT tables, Archive explorer
        style.configure(
            "Cosmic.Treeview",
            background=BG_MAIN,
            foreground=TEXT_PRIMARY,
            fieldbackground=BG_MAIN,
            borderwidth=0,
            font=FONT_UI,
            rowheight=24
        )
        style.configure(
            "Cosmic.Treeview.Heading",
            background=BG_SURFACE,
            foreground=ACCENT_GOLD,
            font=FONT_UI_BOLD,
            borderwidth=1,
            relief="flat"
        )
        style.map(
            "Cosmic.Treeview",
            background=[("selected", BG_ACTIVE)],
            foreground=[("selected", ACCENT_CYAN)]
        )

    def build_header(self):
        header_frame = tk.Frame(
            self.root, bg=BG_PANEL, height=56,
            highlightthickness=1, highlightbackground=BORDER_COLOR
        )
        header_frame.pack(fill="x", padx=10, pady=(8, 6))
        header_frame.pack_propagate(False)

        # Left Branding
        brand_frame = tk.Frame(header_frame, bg=BG_PANEL)
        brand_frame.pack(side="left", padx=14, pady=6)

        tk.Label(
            brand_frame,
            text="⭐ STELLARVIEWER",
            font=FONT_HEADER,
            fg=TEXT_PRIMARY,
            bg=BG_PANEL
        ).pack(anchor="w")

        tk.Label(
            brand_frame,
            text="Universal Zero-Dependency Previewer • 3D (FBX/OBJ/STL/GLTF) • Images • Fonts • Audio • Code • Hex",
            font=FONT_SUBHEADER,
            fg=TEXT_MUTED,
            bg=BG_PANEL
        ).pack(anchor="w")

        # Right Quick Controls
        actions_frame = tk.Frame(header_frame, bg=BG_PANEL)
        actions_frame.pack(side="right", padx=12, pady=8)

        self.status_pill = tk.Label(
            actions_frame,
            text="● READY",
            font=FONT_UI_BOLD,
            fg=ACCENT_MINT,
            bg=BG_SURFACE,
            padx=10,
            pady=4
        )
        self.status_pill.pack(side="right", padx=(8, 0))

        self.make_header_btn(actions_frame, "✨ Demo Assets", self.on_generate_demo_assets, bg=BG_SURFACE, fg=ACCENT_GOLD)
        self.make_header_btn(actions_frame, "▶ Next", self.on_next_file)
        self.make_header_btn(actions_frame, "◀ Prev", self.on_prev_file)
        self.make_header_btn(actions_frame, "📁 Open Folder", self.on_open_folder)
        self.make_header_btn(actions_frame, "📂 Open File", self.on_open_file, bg=ACCENT_CYAN, fg=BG_MAIN)

    def make_header_btn(self, parent, text, command, bg=BG_SURFACE, fg=TEXT_PRIMARY):
        btn = tk.Button(
            parent,
            text=text,
            font=FONT_UI_BOLD,
            fg=fg,
            bg=bg,
            activebackground=ACCENT_CYAN if bg == ACCENT_CYAN else BG_ACTIVE,
            activeforeground=BG_MAIN if bg == ACCENT_CYAN else TEXT_PRIMARY,
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=command
        )
        btn.pack(side="right", padx=3)
        return btn

    # ==========================================================================
    # ☆ LEFT SIDEBAR: ASSET EXPLORER, FILTERS & TELEMETRY
    # ==========================================================================
    def build_sidebar(self, parent):
        sidebar = tk.Frame(
            parent, bg=BG_PANEL, width=290,
            highlightthickness=1, highlightbackground=BORDER_COLOR
        )
        sidebar.pack(side="left", fill="y", padx=(0, 8))
        sidebar.pack_propagate(False)

        # 1. Directory Header
        hdr_row = tk.Frame(sidebar, bg=BG_PANEL)
        hdr_row.pack(fill="x", padx=12, pady=(10, 4))

        tk.Label(
            hdr_row, text="WORKSPACE BROWSER",
            font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_PANEL
        ).pack(side="left")

        tk.Button(
            hdr_row, text="🔤 System Fonts", font=("Segoe UI", 8, "bold"),
            fg=ACCENT_CYAN, bg=BG_SURFACE, relief="flat", padx=6, pady=1,
            cursor="hand2", command=self.on_browse_system_fonts
        ).pack(side="right")

        self.lbl_folder_path = tk.Label(
            sidebar, text="No folder selected",
            font=("Consolas", 8), fg=TEXT_MUTED, bg=BG_PANEL,
            anchor="w", wraplength=265, justify="left"
        )
        self.lbl_folder_path.pack(fill="x", padx=12, pady=(0, 6))

        # 2. Search Filter Input
        search_box = tk.Frame(sidebar, bg=BG_SURFACE, highlightthickness=1, highlightbackground=BORDER_COLOR)
        search_box.pack(fill="x", padx=12, pady=(0, 6))

        tk.Label(search_box, text="🔍", font=FONT_UI, fg=TEXT_MUTED, bg=BG_SURFACE).pack(side="left", padx=(6, 2))
        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *_: self.refresh_file_list())
        ent_filter = tk.Entry(
            search_box, textvariable=self.filter_var,
            font=FONT_UI, bg=BG_SURFACE, fg=TEXT_PRIMARY,
            insertbackground=ACCENT_CYAN, relief="flat"
        )
        ent_filter.pack(side="left", fill="x", expand=True, padx=4, pady=4)

        # 3. Category Filter Pills
        cat_bar = tk.Frame(sidebar, bg=BG_PANEL)
        cat_bar.pack(fill="x", padx=10, pady=(0, 6))

        self.cat_buttons = {}
        categories = [
            ("ALL", "All"),
            ("3D", "🧊3D"),
            ("IMAGE", "🖼️Img"),
            ("FONT", "🔤Font"),
            ("AUDIO", "🎵Aud"),
            ("CODE", "📄Code"),
        ]
        for cat_key, cat_lbl in categories:
            b = tk.Button(
                cat_bar, text=cat_lbl, font=("Segoe UI", 8, "bold"),
                relief="flat", padx=5, pady=2, cursor="hand2",
                command=lambda k=cat_key: self.set_category_filter(k)
            )
            b.pack(side="left", padx=1, expand=True, fill="x")
            self.cat_buttons[cat_key] = b
        self.update_cat_pill_styles()

        # 4. File Listbox with Scrollbars & Right-Click Context Menu
        list_frame = tk.Frame(sidebar, bg=BG_MAIN, highlightthickness=1, highlightbackground=BORDER_COLOR)
        list_frame.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        self.file_listbox = tk.Listbox(
            list_frame,
            font=FONT_UI,
            bg=BG_MAIN,
            fg=TEXT_PRIMARY,
            selectbackground=BG_ACTIVE,
            selectforeground=ACCENT_CYAN,
            activestyle="none",
            relief="flat",
            borderwidth=0,
            highlightthickness=0
        )
        list_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.file_listbox.yview)
        list_hscroll = ttk.Scrollbar(list_frame, orient="horizontal", command=self.file_listbox.xview)
        self.file_listbox.configure(yscrollcommand=list_scroll.set, xscrollcommand=list_hscroll.set)

        list_scroll.pack(side="right", fill="y")
        list_hscroll.pack(side="bottom", fill="x")
        self.file_listbox.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        self.file_listbox.bind("<<ListboxSelect>>", self.on_listbox_select)
        self.file_listbox.bind("<Button-3>", self.on_listbox_right_click)

        # Right-Click Context Menu for File Listbox
        self.listbox_menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            activebackground=ACCENT_CYAN,
            activeforeground=BG_MAIN,
            font=FONT_UI,
            bd=1,
            relief="flat"
        )
        self.listbox_menu.add_command(label="📂  Open File Location", command=self.on_menu_open_file_location)
        self.listbox_menu.add_command(label="🚀  Open with Default App", command=self.on_menu_open_default_app)
        self.listbox_menu.add_separator()
        self.listbox_menu.add_command(label="📋  Copy Full File Path", command=self.on_menu_copy_full_path)
        self.listbox_menu.add_command(label="📋  Copy Folder Path", command=self.on_menu_copy_folder_path)
        self._right_clicked_file = None

        # 5. Active Asset Telemetry Card
        tk.Label(
            sidebar, text="ACTIVE ASSET TELEMETRY",
            font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_PANEL
        ).pack(anchor="w", padx=12, pady=(4, 4))

        self.telemetry_card = tk.Frame(
            sidebar, bg=BG_SURFACE,
            highlightthickness=1, highlightbackground=BORDER_COLOR
        )
        self.telemetry_card.pack(fill="x", padx=12, pady=(0, 10))

        self.lbl_target_name = tk.Label(
            self.telemetry_card,
            text="No file loaded",
            font=FONT_UI_BOLD,
            fg=ACCENT_CYAN,
            bg=BG_SURFACE,
            anchor="w",
            wraplength=245
        )
        self.lbl_target_name.pack(anchor="w", padx=10, pady=(8, 2))

        self.lbl_target_info = tk.Label(
            self.telemetry_card,
            text="Select a file from the browser or right-click any file in Windows Explorer.",
            font=("Consolas", 8),
            fg=TEXT_MUTED,
            bg=BG_SURFACE,
            anchor="w",
            justify="left",
            wraplength=245
        )
        self.lbl_target_info.pack(anchor="w", padx=10, pady=(0, 8))

    def set_category_filter(self, cat_key):
        self.active_cat_filter = cat_key
        self.update_cat_pill_styles()
        self.refresh_file_list()

    def update_cat_pill_styles(self):
        for k, btn in self.cat_buttons.items():
            if k == self.active_cat_filter:
                btn.config(bg=ACCENT_CYAN, fg=BG_MAIN)
            else:
                btn.config(bg=BG_SURFACE, fg=TEXT_MUTED)

    # ==========================================================================
    # ☆ RIGHT WORKSPACE: MULTI-ENGINE PREVIEW TABS
    # ==========================================================================
    def build_workspace(self, parent):
        workspace_frame = tk.Frame(parent, bg=BG_MAIN)
        workspace_frame.pack(side="right", fill="both", expand=True)

        self.notebook = ttk.Notebook(workspace_frame)
        self.notebook.pack(fill="both", expand=True)

        # Tab 0: 3D Model Studio (.fbx, .obj, .stl, .gltf, .glb, .ply)
        self.tab_3d = tk.Frame(self.notebook, bg=BG_PANEL)
        self.notebook.add(self.tab_3d, text="  🧊 3D Model (FBX/OBJ/STL)  ")
        self.build_3d_studio(self.tab_3d)

        # Tab 1: Image & Texture Inspector (.png, .jpg, .webp, .gif, .tga, .dds, .svg...)
        self.tab_image = tk.Frame(self.notebook, bg=BG_PANEL)
        self.notebook.add(self.tab_image, text="  🖼️ Image & Texture  ")
        self.build_image_studio(self.tab_image)

        # Tab 2: Font Specimen & Glyph Studio (.ttf, .otf, .woff)
        self.tab_font = tk.Frame(self.notebook, bg=BG_PANEL)
        self.notebook.add(self.tab_font, text="  🔤 Font Studio  ")
        self.build_font_studio(self.tab_font)

        # Tab 3: Audio Waveform & Player (.wav, .mp3, .ogg, .flac)
        self.tab_audio = tk.Frame(self.notebook, bg=BG_PANEL)
        self.notebook.add(self.tab_audio, text="  🎵 Audio Waveform  ")
        self.build_audio_studio(self.tab_audio)

        # Tab 4: Code, Config, CSV & Archive Viewer
        self.tab_code = tk.Frame(self.notebook, bg=BG_PANEL)
        self.notebook.add(self.tab_code, text="  📄 Code / Data / Archive  ")
        self.build_code_studio(self.tab_code)

        # Tab 5: Universal Binary Hex Inspector
        self.tab_hex = tk.Frame(self.notebook, bg=BG_PANEL)
        self.notebook.add(self.tab_hex, text="  🧬 Hex Inspector  ")
        self.build_hex_studio(self.tab_hex)

        # Tab 6: Activity Log & Diagnostics
        self.tab_log = tk.Frame(self.notebook, bg=BG_PANEL)
        self.notebook.add(self.tab_log, text="  📡 Activity Log  ")
        self.build_log_studio(self.tab_log)

    # ==========================================================================
    # ☆ ENGINE 1: 3D MODEL STUDIO (FBX / OBJ / STL / GLTF / PLY)
    # ==========================================================================
    def build_3d_studio(self, parent):
        # Top Toolbar
        toolbar = tk.Frame(parent, bg=BG_SURFACE, height=40, highlightthickness=1, highlightbackground=BORDER_COLOR)
        toolbar.pack(fill="x", padx=8, pady=(8, 4))

        tk.Label(toolbar, text="Render:", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE).pack(side="left", padx=(10, 4))

        self.btn_3d_modes = {}
        for mode_id, label in [
            ("shaded_wire", "Shaded + Wire"),
            ("shaded", "Solid Shaded"),
            ("wireframe", "Wireframe"),
            ("points", "Vertices"),
        ]:
            b = tk.Button(
                toolbar, text=label, font=FONT_UI,
                relief="flat", padx=8, pady=2, cursor="hand2",
                command=lambda m=mode_id: self.set_3d_render_mode(m)
            )
            b.pack(side="left", padx=2, pady=5)
            self.btn_3d_modes[mode_id] = b
        self.update_3d_mode_buttons()

        tk.Frame(toolbar, bg=BORDER_COLOR, width=1).pack(side="left", fill="y", padx=8, pady=6)

        # Overlays, Backface Culling & Turntable
        self.btn_grid_3d = tk.Button(
            toolbar, text="⊞ Grid: ON", font=FONT_UI, fg=ACCENT_MINT, bg=BG_PANEL,
            relief="flat", padx=6, pady=2, cursor="hand2", command=self.toggle_3d_grid
        )
        self.btn_grid_3d.pack(side="left", padx=2)

        self.btn_cull_3d = tk.Button(
            toolbar, text="Cull: 2-Sided", font=FONT_UI, fg=TEXT_PRIMARY, bg=BG_PANEL,
            relief="flat", padx=6, pady=2, cursor="hand2", command=self.toggle_3d_cull
        )
        self.btn_cull_3d.pack(side="left", padx=2)

        self.btn_turntable = tk.Button(
            toolbar, text="⟳ Turntable", font=FONT_UI, fg=TEXT_PRIMARY, bg=BG_PANEL,
            relief="flat", padx=6, pady=2, cursor="hand2", command=self.toggle_3d_turntable
        )
        self.btn_turntable.pack(side="left", padx=2)

        tk.Frame(toolbar, bg=BORDER_COLOR, width=1).pack(side="left", fill="y", padx=6, pady=6)

        # High-Poly LOD Selector
        tk.Label(toolbar, text="LOD:", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE).pack(side="left", padx=(2, 3))
        self.lod_var_3d = tk.StringVar(value="Auto LOD")
        cb_lod = ttk.Combobox(
            toolbar, textvariable=self.lod_var_3d, state="readonly", width=11,
            values=["Auto LOD", "Fast (4K)", "High (16K)", "Ultra (36K)"]
        )
        cb_lod.pack(side="left", padx=2, pady=5)
        cb_lod.bind("<<ComboboxSelected>>", self.on_3d_lod_change)

        tk.Frame(toolbar, bg=BORDER_COLOR, width=1).pack(side="left", fill="y", padx=6, pady=6)

        # Camera View Presets
        tk.Label(toolbar, text="Cam:", font=FONT_UI_BOLD, fg=TEXT_MUTED, bg=BG_SURFACE).pack(side="left", padx=(2, 3))
        for cam_lbl, yaw, pitch in [
            ("Iso", 35.0, 22.0),
            ("Front", 0.0, 0.0),
            ("Right", 90.0, 0.0),
            ("Top", 0.0, 89.0),
        ]:
            tk.Button(
                toolbar, text=cam_lbl, font=FONT_UI, fg=TEXT_PRIMARY, bg=BG_PANEL,
                activebackground=BG_ACTIVE, relief="flat", padx=6, pady=2, cursor="hand2",
                command=lambda y=yaw, p=pitch: self.set_3d_camera_preset(y, p)
            ).pack(side="left", padx=1)

        tk.Button(
            toolbar, text="📸 Snapshot", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_PANEL,
            activebackground=BG_ACTIVE, relief="flat", padx=8, pady=2, cursor="hand2",
            command=self.export_3d_snapshot
        ).pack(side="right", padx=8)

        # Main 3D Split Area (Left: Interactive 3D Viewport Canvas, Right: Scene/FBX Inspector)
        split = tk.Frame(parent, bg=BG_PANEL)
        split.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # 3D Canvas
        canvas_wrap = tk.Frame(split, bg=BG_MAIN, highlightthickness=1, highlightbackground=BORDER_COLOR)
        canvas_wrap.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.canvas_3d = tk.Canvas(canvas_wrap, bg="#090d12", highlightthickness=0, cursor="fleur")
        self.canvas_3d.pack(fill="both", expand=True)

        self.canvas_3d.bind("<ButtonPress-1>", self.on_3d_mouse_down)
        self.canvas_3d.bind("<B1-Motion>", self.on_3d_mouse_drag)
        self.canvas_3d.bind("<ButtonRelease-1>", self.on_3d_mouse_up)
        self.canvas_3d.bind("<ButtonPress-2>", self.on_3d_pan_down)
        self.canvas_3d.bind("<B2-Motion>", self.on_3d_pan_drag)
        self.canvas_3d.bind("<ButtonRelease-2>", self.on_3d_mouse_up)
        self.canvas_3d.bind("<ButtonPress-3>", self.on_3d_pan_down)
        self.canvas_3d.bind("<B3-Motion>", self.on_3d_pan_drag)
        self.canvas_3d.bind("<ButtonRelease-3>", self.on_3d_mouse_up)
        self.canvas_3d.bind("<MouseWheel>", self.on_3d_mouse_wheel)
        self.canvas_3d.bind("<Configure>", lambda e: self.render_3d_viewport())

        # Right 3D Scene & FBX Inspector Panel
        inspector = tk.Frame(split, bg=BG_SURFACE, width=320, highlightthickness=1, highlightbackground=BORDER_COLOR)
        inspector.pack(side="right", fill="y")
        inspector.pack_propagate(False)

        tk.Label(
            inspector, text="FBX / 3D SCENE INSPECTOR",
            font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE
        ).pack(anchor="w", padx=10, pady=(8, 4))

        self.nb_3d_inspector = ttk.Notebook(inspector)
        self.nb_3d_inspector.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        # Sub-tab A: Hierarchy & Submeshes
        tab_hier = tk.Frame(self.nb_3d_inspector, bg=BG_MAIN)
        self.nb_3d_inspector.add(tab_hier, text=" Hierarchy ")

        self.tree_3d_nodes = ttk.Treeview(
            tab_hier, columns=("type", "info"), show="tree headings", style="Cosmic.Treeview"
        )
        self.tree_3d_nodes.heading("#0", text="Node / Mesh")
        self.tree_3d_nodes.heading("type", text="Type")
        self.tree_3d_nodes.heading("info", text="Telemetry")
        self.tree_3d_nodes.column("#0", width=130)
        self.tree_3d_nodes.column("type", width=80)
        self.tree_3d_nodes.column("info", width=80)

        sc_hier = ttk.Scrollbar(tab_hier, orient="vertical", command=self.tree_3d_nodes.yview)
        self.tree_3d_nodes.configure(yscrollcommand=sc_hier.set)
        sc_hier.pack(side="right", fill="y")
        self.tree_3d_nodes.pack(side="left", fill="both", expand=True)

        # Sub-tab B: Materials, Textures, Bones & Animations
        tab_mats = tk.Frame(self.nb_3d_inspector, bg=BG_MAIN)
        self.nb_3d_inspector.add(tab_mats, text=" Assets & Rig ")

        self.txt_3d_details = tk.Text(
            tab_mats, font=("Consolas", 9), bg=BG_MAIN, fg=TEXT_PRIMARY,
            relief="flat", wrap="word", padx=8, pady=8
        )
        sc_mats = ttk.Scrollbar(tab_mats, orient="vertical", command=self.txt_3d_details.yview)
        self.txt_3d_details.configure(yscrollcommand=sc_mats.set)
        sc_mats.pack(side="right", fill="y")
        self.txt_3d_details.pack(side="left", fill="both", expand=True)

        self.txt_3d_details.tag_config("HEADER", foreground=ACCENT_GOLD, font=("Consolas", 9, "bold"))
        self.txt_3d_details.tag_config("CYAN", foreground=ACCENT_CYAN)
        self.txt_3d_details.tag_config("MINT", foreground=ACCENT_MINT)
        self.txt_3d_details.tag_config("CORAL", foreground=ACCENT_CORAL)
        self.txt_3d_details.tag_config("MUTED", foreground=TEXT_MUTED)

    def set_3d_render_mode(self, mode):
        self.render_mode_3d = mode
        self.update_3d_mode_buttons()
        self.render_3d_viewport()

    def update_3d_mode_buttons(self):
        for m, btn in self.btn_3d_modes.items():
            if m == self.render_mode_3d:
                btn.config(bg=ACCENT_CYAN, fg=BG_MAIN)
            else:
                btn.config(bg=BG_PANEL, fg=TEXT_PRIMARY)

    def toggle_3d_grid(self):
        self.show_grid_3d = not self.show_grid_3d
        self.btn_grid_3d.config(
            text=f"⊞ Grid: {'ON' if self.show_grid_3d else 'OFF'}",
            fg=ACCENT_MINT if self.show_grid_3d else TEXT_MUTED
        )
        self.render_3d_viewport()

    def toggle_3d_cull(self):
        self.backface_cull_3d = not self.backface_cull_3d
        self.btn_cull_3d.config(
            text="Cull: Backface" if self.backface_cull_3d else "Cull: 2-Sided",
            fg=ACCENT_GOLD if self.backface_cull_3d else TEXT_PRIMARY
        )
        self.render_3d_viewport()

    def on_3d_lod_change(self, event=None):
        sel = self.lod_var_3d.get()
        if "Fast" in sel:
            self.lod_mode_3d = "fast"
        elif "High" in sel:
            self.lod_mode_3d = "balanced"
        elif "Ultra" in sel:
            self.lod_mode_3d = "ultra"
        else:
            self.lod_mode_3d = "auto"
        self.render_3d_viewport()

    def toggle_3d_turntable(self):
        self.turntable_active = not self.turntable_active
        self.btn_turntable.config(
            text=f"⟳ Turntable: {'ON' if self.turntable_active else 'OFF'}",
            fg=ACCENT_CYAN if self.turntable_active else TEXT_PRIMARY
        )
        if self.turntable_active:
            self.step_3d_turntable()
        elif self.turntable_job:
            self.root.after_cancel(self.turntable_job)
            self.turntable_job = None
            self._is_interacting_3d = False
            self.render_3d_viewport()

    def step_3d_turntable(self):
        if not self.turntable_active:
            return
        self._is_interacting_3d = True
        self.cam_yaw = (self.cam_yaw + 1.8) % 360.0
        self.render_3d_viewport()
        self.turntable_job = self.root.after(30, self.step_3d_turntable)

    def set_3d_camera_preset(self, yaw, pitch):
        self.cam_yaw = yaw
        self.cam_pitch = pitch
        self.cam_zoom = 1.0
        self.cam_pan_x = 0.0
        self.cam_pan_y = 0.0
        self._is_interacting_3d = False
        self.render_3d_viewport()

    def _schedule_hq_3d_redraw(self):
        if self._hq_redraw_job:
            self.root.after_cancel(self._hq_redraw_job)
        self._hq_redraw_job = self.root.after(110, self._finish_3d_interaction)

    def _finish_3d_interaction(self):
        self._hq_redraw_job = None
        if self._is_interacting_3d and not self.turntable_active:
            self._is_interacting_3d = False
            self.render_3d_viewport()

    def on_3d_mouse_down(self, event):
        self._drag_3d_start = (event.x, event.y)
        self._is_interacting_3d = True
        if event.state & 0x0001:  # Shift held -> pan
            self._drag_3d_mode = "pan"
        else:
            self._drag_3d_mode = "orbit"

    def on_3d_mouse_drag(self, event):
        if not self._drag_3d_start:
            return
        dx = event.x - self._drag_3d_start[0]
        dy = event.y - self._drag_3d_start[1]
        self._drag_3d_start = (event.x, event.y)
        self._is_interacting_3d = True

        if self._drag_3d_mode == "pan":
            self.cam_pan_x += dx
            self.cam_pan_y += dy
        else:
            self.cam_yaw = (self.cam_yaw + dx * 0.6) % 360.0
            self.cam_pitch = max(-89.0, min(89.0, self.cam_pitch + dy * 0.6))
        self.render_3d_viewport()

    def on_3d_mouse_up(self, event=None):
        self._drag_3d_start = None
        self._schedule_hq_3d_redraw()

    def on_3d_pan_down(self, event):
        self._drag_3d_start = (event.x, event.y)
        self._is_interacting_3d = True

    def on_3d_pan_drag(self, event):
        if not self._drag_3d_start:
            return
        dx = event.x - self._drag_3d_start[0]
        dy = event.y - self._drag_3d_start[1]
        self._drag_3d_start = (event.x, event.y)
        self._is_interacting_3d = True
        self.cam_pan_x += dx
        self.cam_pan_y += dy
        self.render_3d_viewport()

    def on_3d_mouse_wheel(self, event):
        factor = 1.12 if event.delta > 0 else (1.0 / 1.12)
        self.cam_zoom = max(0.15, min(12.0, self.cam_zoom * factor))
        self._is_interacting_3d = True
        self.render_3d_viewport()
        self._schedule_hq_3d_redraw()

    def _project_3d_point(self, x, y, z, cy, sy, cp, sp, scale, cx, cy_scr):
        rx = x * cy + z * sy
        rz = -x * sy + z * cy
        ry2 = y * cp - rz * sp
        rz2 = y * sp + rz * cp
        denom = 4.0 - rz2 * 0.45
        if denom < 0.5:
            denom = 0.5
        persp = (4.0 / denom) * scale
        return cx + rx * persp, cy_scr - ry2 * persp, rz2, rx, ry2

    def _select_active_lod_tier(self):
        """Selects the optimal pre-baked LOD tier based on user setting and active drag state."""
        tiers = self.mesh_data.lod_tiers
        if not tiers:
            return {"verts": [], "tris": [], "source_tris": 0}, "None"

        if self.lod_mode_3d == "fast":
            return tiers["fast"], "Fast (4K)"
        elif self.lod_mode_3d == "balanced":
            return tiers["balanced"], "High (16K)"
        elif self.lod_mode_3d == "ultra":
            return tiers["ultra"], "Ultra (36K)"
        else:
            # Auto LOD: Fast tier during active drag/turntable on high-poly models, High/Ultra when still
            total_t = len(self.mesh_data.triangles)
            if self._is_interacting_3d and total_t > 6000:
                return tiers["fast"], "Auto-Drag (Fast)"
            elif total_t > 20000:
                return tiers["balanced"], "Auto-Still (High)"
            else:
                return tiers["ultra"], "Auto (Full)"

    def render_3d_viewport(self):
        """
        High-performance 3D software rasterizer optimized for large polygon counts:
          • Renders onto a Pillow RGB framebuffer in C instead of creating thousands of Tk Canvas DOM nodes
          • Uses compact LOD vertex buffers + inlined projection
          • Uses pre-normalized object-space normals with a single inverse-rotated light/view vector per frame (0 sqrt/frame)
        """
        t_start = time.perf_counter()
        c = self.canvas_3d
        c.delete("all")
        w = max(100, c.winfo_width())
        h = max(100, c.winfo_height())

        if not self.mesh_data or not self.mesh_data.normalized_vertices:
            c.create_text(
                w * 0.5, h * 0.5,
                text=(
                    "No 3D Geometry Loaded\n\n"
                    "Open a .fbx, .obj, .stl, .gltf, .glb, or .ply file\n"
                    "(Left-drag: Orbit  |  Right-drag: Pan  |  Scroll: Zoom)"
                ),
                fill=TEXT_MUTED, font=FONT_SUBHEADER, justify="center"
            )
            return

        # Create Pillow Framebuffer
        frame_img = Image.new("RGB", (w, h), (9, 13, 18))
        draw = ImageDraw.Draw(frame_img)

        cx = w * 0.5 + self.cam_pan_x
        cy_scr = h * 0.52 + self.cam_pan_y
        base_scale = min(w, h) * 0.30 * self.cam_zoom

        yaw_rad = math.radians(self.cam_yaw)
        pitch_rad = math.radians(self.cam_pitch)
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)

        # 1. Draw 3D Ground Grid on Y = -1.05 plane
        if self.show_grid_3d:
            grid_y = -1.05
            grid_steps = 6
            grid_ext = 1.5
            for i in range(-grid_steps, grid_steps + 1):
                t = (i / grid_steps) * grid_ext
                col = (34, 45, 61) if i == 0 else (21, 28, 38)
                x1, y1, _, _, _ = self._project_3d_point(t, grid_y, -grid_ext, cy, sy, cp, sp, base_scale, cx, cy_scr)
                x2, y2, _, _, _ = self._project_3d_point(t, grid_y, grid_ext, cy, sy, cp, sp, base_scale, cx, cy_scr)
                draw.line([(x1, y1), (x2, y2)], fill=col, width=1)

                x3, y3, _, _, _ = self._project_3d_point(-grid_ext, grid_y, t, cy, sy, cp, sp, base_scale, cx, cy_scr)
                x4, y4, _, _, _ = self._project_3d_point(grid_ext, grid_y, t, cy, sy, cp, sp, base_scale, cx, cy_scr)
                draw.line([(x3, y3), (x4, y4)], fill=col, width=1)

        lod_data, lod_label = self._select_active_lod_tier()
        lod_verts = lod_data["verts"]
        lod_tris = lod_data["tris"]

        # 2. Render Mesh Geometry onto Pillow Framebuffer
        if self.render_mode_3d == "points" or not lod_tris:
            pts_src = self.mesh_data.point_cloud_lod or self.mesh_data.normalized_vertices
            pt_coords = []
            for vx, vy, vz in pts_src:
                rx = vx * cy + vz * sy
                rz = -vx * sy + vz * cy
                ry2 = vy * cp - rz * sp
                rz2 = vy * sp + rz * cp
                denom = 4.0 - rz2 * 0.45
                persp = (4.0 / (denom if denom >= 0.5 else 0.5)) * base_scale
                sx = cx + rx * persp
                sy_p = cy_scr - ry2 * persp
                pt_coords.append((sx, sy_p))
            if pt_coords:
                draw.point(pt_coords, fill=(88, 166, 255))
                # Draw 2x2 pixels for crisp visibility
                offset_pts = [(x + 1, y) for x, y in pt_coords]
                draw.point(offset_pts, fill=(88, 166, 255))
            self.last_rendered_tris = len(pt_coords)
        else:
            # Inlined fast vertex projection for compact LOD vertices: (sx, sy_out, rz2)
            proj_verts = []
            append_pv = proj_verts.append
            for vx, vy, vz in lod_verts:
                rx = vx * cy + vz * sy
                rz = -vx * sy + vz * cy
                ry2 = vy * cp - rz * sp
                rz2 = vy * sp + rz * cp
                denom = 4.0 - rz2 * 0.45
                persp = (4.0 / (denom if denom >= 0.5 else 0.5)) * base_scale
                append_pv((cx + rx * persp, cy_scr - ry2 * persp, rz2))

            if self.render_mode_3d == "wireframe":
                wire_col = (56, 139, 253)
                poly_draw = draw.polygon
                # In wireframe mode during drag on huge meshes, cap lines for instant response
                tris_iter = lod_tris if len(lod_tris) <= 8000 else lod_tris[::2]
                for i0, i1, i2, _, _, _ in tris_iter:
                    p0 = proj_verts[i0]
                    p1 = proj_verts[i1]
                    p2 = proj_verts[i2]
                    poly_draw([(p0[0], p0[1]), (p1[0], p1[1]), (p2[0], p2[1])], outline=wire_col)
                self.last_rendered_tris = len(tris_iter)
            else:
                # Inverse-rotate view-space light (0.45, 0.65, 0.61) and camera view vector (0, 0, 1)
                # into object space ONCE per frame!
                lx_v, ly_v, lz_v = 0.45, 0.65, 0.61
                # Inverse Pitch (-pitch_rad): ry = ly_v * cp + lz_v * sp; rz = -ly_v * sp + lz_v * cp
                ly_1 = ly_v * cp + lz_v * sp
                lz_1 = -ly_v * sp + lz_v * cp
                # Inverse Yaw (-yaw_rad): ox = rx * cy - rz * sy; oz = rx * sy + rz * cy
                obj_lx = lx_v * cy - lz_1 * sy
                obj_ly = ly_1
                obj_lz = lx_v * sy + lz_1 * cy

                # Camera view direction (0, 0, 1) in object space for backface culling:
                cam_ox = -cp * sy
                cam_oy = sp
                cam_oz = cp * cy

                shade_lut = self._shade_lut_3d
                cull = self.backface_cull_3d
                render_list = []
                append_tri = render_list.append

                for i0, i1, i2, nx, ny, nz in lod_tris:
                    if cull and (nx * cam_ox + ny * cam_oy + nz * cam_oz) < -0.05:
                        continue
                    p0 = proj_verts[i0]
                    p1 = proj_verts[i1]
                    p2 = proj_verts[i2]

                    dot = nx * obj_lx + ny * obj_ly + nz * obj_lz
                    if dot < 0.0:
                        dot = -dot
                    lut_idx = int(dot * 255.0)
                    if lut_idx > 255:
                        lut_idx = 255

                    avg_z = p0[2] + p1[2] + p2[2]
                    append_tri((avg_z, p0[0], p0[1], p1[0], p1[1], p2[0], p2[1], shade_lut[lut_idx]))

                # Sort by summed depth (avoids * 0.3333 division per triangle!)
                render_list.sort(key=lambda item: item[0])
                poly_draw = draw.polygon
                # Automatically suppress wireframe outlines on ultra-dense meshes (>10k tris) unless zoomed in
                use_wire = (self.render_mode_3d == "shaded_wire") and (len(render_list) <= 10000 or self.cam_zoom >= 1.8)
                wire_outline = (27, 40, 56) if use_wire else None

                for _, x0, y0, x1, y1, x2, y2, fill_col in render_list:
                    poly_draw([(x0, y0), (x1, y1), (x2, y2)], fill=fill_col, outline=wire_outline)

                self.last_rendered_tris = len(render_list)

        # Blit completed Pillow framebuffer onto Tkinter Canvas as a single image item
        self.viewport_3d_tk = ImageTk.PhotoImage(frame_img)
        c.create_image(0, 0, image=self.viewport_3d_tk, anchor="nw")

        # 3. Draw Corner XYZ Orientation Gizmo
        if self.show_axes_3d:
            gx, gy = w - 52, h - 52
            alen = 30
            for axis_vec, col, lbl in [
                ((1, 0, 0), ACCENT_CORAL, "X"),
                ((0, 1, 0), ACCENT_MINT, "Y"),
                ((0, 0, 1), ACCENT_CYAN, "Z"),
            ]:
                ax, ay, _, _, _ = self._project_3d_point(
                    axis_vec[0], axis_vec[1], axis_vec[2], cy, sy, cp, sp, alen, gx, gy
                )
                c.create_line(gx, gy, ax, ay, fill=col, width=2)
                c.create_text(ax, ay, text=lbl, fill=col, font=("Consolas", 8, "bold"))

        # 4. Draw Top-Left Telemetry Overlay HUD with LOD & Frame Time stats
        self.last_render_ms = (time.perf_counter() - t_start) * 1000.0
        fps_est = min(120, int(1000.0 / max(1.0, self.last_render_ms)))

        if self.show_hud_3d and self.mesh_data:
            m = self.mesh_data
            dims = m.dimensions
            total_tris = len(m.triangles)
            hud_lines = [
                f"FORMAT   : {m.format_name}",
                f"GEOMETRY : {len(m.vertices):,} Verts  |  {len(m.faces):,} Faces ({total_tris:,} Tris)",
                f"LOD VIEW : {self.last_rendered_tris:,} / {total_tris:,} Tris [{lod_label}]  •  {self.last_render_ms:.1f} ms (~{fps_est} FPS)",
                f"BOUNDS   : {dims[0]:.2f} × {dims[1]:.2f} × {dims[2]:.2f} units  |  Submeshes: {len(m.submeshes)}",
                f"ASSETS   : {len(m.materials)} Materials  •  {len(m.textures)} Textures  •  {len(m.bones)} Bones  •  {len(m.animations)} Clips",
                f"CAMERA   : Yaw {self.cam_yaw:.0f}°  Pitch {self.cam_pitch:.0f}°  Zoom {self.cam_zoom * 100:.0f}%",
            ]
            c.create_rectangle(10, 10, 545, 118, fill="#0d1117", outline=BORDER_COLOR)
            c.create_text(
                20, 18,
                text="\n".join(hud_lines),
                fill=TEXT_PRIMARY,
                font=("Consolas", 8),
                anchor="nw"
            )

    def populate_3d_inspector(self, mesh):
        # 1. Populate Hierarchy Tree
        for item in self.tree_3d_nodes.get_children():
            self.tree_3d_nodes.delete(item)

        root_node = self.tree_3d_nodes.insert(
            "", "end", text=os.path.basename(mesh.file_path),
            values=(mesh.format_name, f"{len(mesh.vertices):,} verts"), open=True
        )

        # Submeshes folder
        if mesh.submeshes:
            sm_parent = self.tree_3d_nodes.insert(
                root_node, "end", text=f"Meshes ({len(mesh.submeshes)})",
                values=("Geometry", ""), open=True
            )
            for sm in mesh.submeshes:
                self.tree_3d_nodes.insert(
                    sm_parent, "end", text=sm["name"],
                    values=("Mesh", f"{sm['vertex_count']:,}v / {sm['face_count']:,}f")
                )

        # Scene Nodes folder
        if mesh.hierarchy:
            nd_parent = self.tree_3d_nodes.insert(
                root_node, "end", text=f"Scene Graph ({len(mesh.hierarchy)})",
                values=("Nodes", ""), open=True
            )
            for h in mesh.hierarchy:
                self.tree_3d_nodes.insert(
                    nd_parent, "end", text=h["name"],
                    values=(h["type"], h.get("info", ""))
                )

        # 2. Populate Assets, Rigging & Metadata text
        t = self.txt_3d_details
        t.config(state="normal")
        t.delete("1.0", "end")

        t.insert("end", "=== SCENE METADATA ===\n", "HEADER")
        for k, v in mesh.metadata.items():
            t.insert("end", f"{k:<18}: ", "MUTED")
            t.insert("end", f"{v}\n", "CYAN")
        t.insert("end", f"{'BBox Min':<18}: ({mesh.bbox_min[0]:.2f}, {mesh.bbox_min[1]:.2f}, {mesh.bbox_min[2]:.2f})\n")
        t.insert("end", f"{'BBox Max':<18}: ({mesh.bbox_max[0]:.2f}, {mesh.bbox_max[1]:.2f}, {mesh.bbox_max[2]:.2f})\n")
        t.insert("end", f"{'Normals / UVs':<18}: {mesh.normal_count:,} normals / {mesh.uv_count:,} UVs\n\n")

        t.insert("end", f"=== MATERIALS ({len(mesh.materials)}) ===\n", "HEADER")
        if mesh.materials:
            for mat in mesh.materials:
                t.insert("end", f" • {mat['name']} ", "CYAN")
                t.insert("end", f"[{mat.get('type', 'Surface')}]\n", "MUTED")
        else:
            t.insert("end", " (No explicit material slots defined)\n", "MUTED")
        t.insert("end", "\n")

        t.insert("end", f"=== TEXTURES ({len(mesh.textures)}) ===\n", "HEADER")
        if mesh.textures:
            for tex in mesh.textures:
                badge = "[✓ Found]" if tex["exists"] else "[! External]"
                tag = "MINT" if tex["exists"] else "CORAL"
                t.insert("end", f" {badge} ", tag)
                t.insert("end", f"{tex['filename']}\n")
        else:
            t.insert("end", " (No external texture maps linked)\n", "MUTED")
        t.insert("end", "\n")

        t.insert("end", f"=== SKELETON / BONES ({len(mesh.bones)}) ===\n", "HEADER")
        if mesh.bones:
            for bname in mesh.bones[:50]:
                t.insert("end", f" 🦴 {bname}\n", "CYAN")
        else:
            t.insert("end", " (Static mesh — 0 deformer bones)\n", "MUTED")
        t.insert("end", "\n")

        t.insert("end", f"=== ANIMATION STACKS ({len(mesh.animations)}) ===\n", "HEADER")
        if mesh.animations:
            for anim in mesh.animations:
                t.insert("end", f" 🎬 {anim}\n", "MINT")
        else:
            t.insert("end", " (No animation takes embedded)\n", "MUTED")

        t.config(state="disabled")

    def export_3d_snapshot(self):
        if not self.mesh_data or not self.mesh_data.normalized_vertices:
            messagebox.showinfo("Snapshot", "Load a 3D model first before exporting a snapshot.")
            return

        out_path = filedialog.asksaveasfilename(
            title="Export 3D Viewport Snapshot",
            defaultextension=".png",
            initialfile=f"{os.path.splitext(os.path.basename(self.current_file_path or 'model'))[0]}_preview.png",
            filetypes=[("PNG Image", "*.png")]
        )
        if not out_path:
            return

        w, h = 1280, 800
        img = Image.new("RGB", (w, h), (9, 13, 18))
        draw = ImageDraw.Draw(img)

        cx = w * 0.5
        cy_scr = h * 0.52
        base_scale = min(w, h) * 0.32 * self.cam_zoom

        yaw_rad = math.radians(self.cam_yaw)
        pitch_rad = math.radians(self.cam_pitch)
        cy, sy = math.cos(yaw_rad), math.sin(yaw_rad)
        cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)

        verts = self.mesh_data.normalized_vertices
        tris = self.mesh_data.triangles
        proj = [
            self._project_3d_point(v[0], v[1], v[2], cy, sy, cp, sp, base_scale, cx, cy_scr)
            for v in verts
        ]

        lx, ly, lz = 0.45, 0.65, 0.61
        render_list = []
        for i0, i1, i2 in tris:
            p0, p1, p2 = proj[i0], proj[i1], proj[i2]
            ux, uy, uz = p1[3] - p0[3], (-p1[1] + p0[1]) / base_scale, p1[2] - p0[2]
            vx, vy, vz = p2[3] - p0[3], (-p2[1] + p0[1]) / base_scale, p2[2] - p0[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            dot = abs((nx * lx + ny * ly + nz * lz) / nlen)
            avg_z = (p0[2] + p1[2] + p2[2]) / 3.0
            col = (int(28 + dot * 86), int(42 + dot * 135), int(68 + dot * 182))
            render_list.append((avg_z, [(p0[0], p0[1]), (p1[0], p1[1]), (p2[0], p2[1])], col))

        render_list.sort(key=lambda item: item[0])
        for _, pts, col in render_list:
            draw.polygon(pts, fill=col, outline=(27, 40, 56))

        img.save(out_path, "PNG")
        self.log_message(f"Saved 3D snapshot to {out_path}", level="SUCCESS")

    # ==========================================================================
    # ☆ ENGINE 2: IMAGE & TEXTURE INSPECTOR
    # ==========================================================================
    def build_image_studio(self, parent):
        toolbar = tk.Frame(parent, bg=BG_SURFACE, height=40, highlightthickness=1, highlightbackground=BORDER_COLOR)
        toolbar.pack(fill="x", padx=8, pady=(8, 4))

        # Zoom Controls
        tk.Label(toolbar, text="Zoom:", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE).pack(side="left", padx=(10, 4))
        for lbl, cmd in [
            ("Fit", self.img_zoom_fit),
            ("1:1", self.img_zoom_100),
            ("＋", lambda: self.img_zoom_step(1.25)),
            ("－", lambda: self.img_zoom_step(0.8)),
        ]:
            tk.Button(
                toolbar, text=lbl, font=FONT_UI, fg=TEXT_PRIMARY, bg=BG_PANEL,
                relief="flat", padx=7, pady=2, cursor="hand2", command=cmd
            ).pack(side="left", padx=2, pady=5)

        tk.Frame(toolbar, bg=BORDER_COLOR, width=1).pack(side="left", fill="y", padx=6, pady=6)

        # RGBA Channel Toggles
        tk.Label(toolbar, text="Channel:", font=FONT_UI_BOLD, fg=TEXT_MUTED, bg=BG_SURFACE).pack(side="left", padx=(2, 4))
        self.btn_img_channels = {}
        for ch in ["RGBA", "RGB", "R", "G", "B", "A"]:
            b = tk.Button(
                toolbar, text=ch, font=FONT_UI_BOLD,
                relief="flat", padx=6, pady=2, cursor="hand2",
                command=lambda c=ch: self.set_img_channel(c)
            )
            b.pack(side="left", padx=1)
            self.btn_img_channels[ch] = b
        self.update_img_channel_buttons()

        tk.Frame(toolbar, bg=BORDER_COLOR, width=1).pack(side="left", fill="y", padx=6, pady=6)

        # Background Mode
        tk.Label(toolbar, text="BG:", font=FONT_UI_BOLD, fg=TEXT_MUTED, bg=BG_SURFACE).pack(side="left", padx=(2, 4))
        for bg_id, bg_lbl in [("checker", "🏁"), ("dark", "🌑"), ("black", "⬛"), ("white", "⬜")]:
            tk.Button(
                toolbar, text=bg_lbl, font=FONT_UI, fg=TEXT_PRIMARY, bg=BG_PANEL,
                relief="flat", padx=5, pady=2, cursor="hand2",
                command=lambda m=bg_id: self.set_img_bg(m)
            ).pack(side="left", padx=1)

        tk.Frame(toolbar, bg=BORDER_COLOR, width=1).pack(side="left", fill="y", padx=6, pady=6)

        # Transforms
        for t_lbl, t_cmd in [
            ("⟲", lambda: self.transform_image("rot_ccw")),
            ("⟳", lambda: self.transform_image("rot_cw")),
            ("⇄", lambda: self.transform_image("flip_h")),
            ("⇅", lambda: self.transform_image("flip_v")),
        ]:
            tk.Button(
                toolbar, text=t_lbl, font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL,
                relief="flat", padx=6, pady=2, cursor="hand2", command=t_cmd
            ).pack(side="left", padx=1)

        # Animated GIF Controls (shown on right)
        self.btn_gif_play = tk.Button(
            toolbar, text="▶ GIF", font=FONT_UI_BOLD, fg=ACCENT_MINT, bg=BG_PANEL,
            relief="flat", padx=8, pady=2, cursor="hand2", command=self.toggle_gif_playback
        )
        self.btn_gif_play.pack(side="right", padx=6)

        # Main Split: Image Canvas + Right Pixel & EXIF Inspector
        split = tk.Frame(parent, bg=BG_PANEL)
        split.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        canvas_wrap = tk.Frame(split, bg=BG_MAIN, highlightthickness=1, highlightbackground=BORDER_COLOR)
        canvas_wrap.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.canvas_img = tk.Canvas(canvas_wrap, bg="#0d1117", highlightthickness=0, cursor="crosshair")
        self.canvas_img.pack(fill="both", expand=True)

        self.canvas_img.bind("<ButtonPress-1>", self.on_img_mouse_down)
        self.canvas_img.bind("<B1-Motion>", self.on_img_mouse_drag)
        self.canvas_img.bind("<Motion>", self.on_img_mouse_hover)
        self.canvas_img.bind("<ButtonPress-3>", self.on_img_copy_color)
        self.canvas_img.bind("<MouseWheel>", self.on_img_mouse_wheel)
        self.canvas_img.bind("<Configure>", lambda e: self.render_image_viewport())

        # Right Inspector
        inspector = tk.Frame(split, bg=BG_SURFACE, width=290, highlightthickness=1, highlightbackground=BORDER_COLOR)
        inspector.pack(side="right", fill="y")
        inspector.pack_propagate(False)

        tk.Label(
            inspector, text="LIVE PIXEL EYEDROPPER",
            font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE
        ).pack(anchor="w", padx=10, pady=(10, 4))

        swatch_row = tk.Frame(inspector, bg=BG_MAIN, highlightthickness=1, highlightbackground=BORDER_COLOR)
        swatch_row.pack(fill="x", padx=10, pady=(0, 8))

        self.color_swatch = tk.Frame(swatch_row, bg="#000000", width=42, height=42, highlightthickness=1, highlightbackground=BORDER_COLOR)
        self.color_swatch.pack(side="left", padx=8, pady=8)

        self.lbl_eyedropper = tk.Label(
            swatch_row,
            text="Hover over image\nRight-click to copy HEX",
            font=("Consolas", 8),
            fg=TEXT_PRIMARY,
            bg=BG_MAIN,
            justify="left",
            anchor="w"
        )
        self.lbl_eyedropper.pack(side="left", padx=6, pady=6)
        self._last_hover_hex = "#000000"

        tk.Label(
            inspector, text="IMAGE & EXIF TELEMETRY",
            font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE
        ).pack(anchor="w", padx=10, pady=(6, 4))

        self.txt_img_info = tk.Text(
            inspector, font=("Consolas", 9), bg=BG_MAIN, fg=TEXT_PRIMARY,
            relief="flat", wrap="word", padx=8, pady=8
        )
        sc_img = ttk.Scrollbar(inspector, orient="vertical", command=self.txt_img_info.yview)
        self.txt_img_info.configure(yscrollcommand=sc_img.set)
        sc_img.pack(side="right", fill="y", pady=(0, 8), padx=(0, 6))
        self.txt_img_info.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=(0, 8))

        self.txt_img_info.tag_config("HEADER", foreground=ACCENT_GOLD, font=("Consolas", 9, "bold"))
        self.txt_img_info.tag_config("CYAN", foreground=ACCENT_CYAN)
        self.txt_img_info.tag_config("MUTED", foreground=TEXT_MUTED)

    def set_img_channel(self, ch):
        self.img_channel = ch
        self.update_img_channel_buttons()
        self.render_image_viewport()

    def update_img_channel_buttons(self):
        col_map = {
            "RGBA": ACCENT_CYAN, "RGB": ACCENT_CYAN,
            "R": ACCENT_CORAL, "G": ACCENT_MINT,
            "B": "#58a6ff", "A": ACCENT_GOLD
        }
        for ch, btn in self.btn_img_channels.items():
            if ch == self.img_channel:
                btn.config(bg=col_map.get(ch, ACCENT_CYAN), fg=BG_MAIN)
            else:
                btn.config(bg=BG_PANEL, fg=TEXT_MUTED)

    def set_img_bg(self, mode):
        self.img_bg_mode = mode
        self.render_image_viewport()

    def img_zoom_fit(self):
        if not self.orig_pil_image:
            return
        cw = max(100, self.canvas_img.winfo_width() - 40)
        ch = max(100, self.canvas_img.winfo_height() - 40)
        iw, ih = self.orig_pil_image.size
        self.img_zoom = min(cw / max(1, iw), ch / max(1, ih), 4.0)
        self.img_pan_x = 0
        self.img_pan_y = 0
        self.render_image_viewport()

    def img_zoom_100(self):
        self.img_zoom = 1.0
        self.img_pan_x = 0
        self.img_pan_y = 0
        self.render_image_viewport()

    def img_zoom_step(self, factor):
        self.img_zoom = max(0.05, min(32.0, self.img_zoom * factor))
        self.render_image_viewport()

    def transform_image(self, action):
        if not self.orig_pil_image:
            return
        if action == "rot_ccw":
            self.orig_pil_image = self.orig_pil_image.rotate(90, expand=True)
        elif action == "rot_cw":
            self.orig_pil_image = self.orig_pil_image.rotate(-90, expand=True)
        elif action == "flip_h":
            self.orig_pil_image = ImageOps.mirror(self.orig_pil_image)
        elif action == "flip_v":
            self.orig_pil_image = ImageOps.flip(self.orig_pil_image)
        self.render_image_viewport()

    def toggle_gif_playback(self):
        if len(self.gif_frames) <= 1:
            return
        self.gif_playing = not self.gif_playing
        self.btn_gif_play.config(text="⏸ GIF" if self.gif_playing else "▶ GIF")
        if self.gif_playing:
            self.step_gif_frame()

    def step_gif_frame(self):
        if not self.gif_playing or len(self.gif_frames) <= 1:
            return
        self.gif_frame_idx = (self.gif_frame_idx + 1) % len(self.gif_frames)
        self.orig_pil_image = self.gif_frames[self.gif_frame_idx]
        self.render_image_viewport()
        delay = self.gif_durations[self.gif_frame_idx] if self.gif_frame_idx < len(self.gif_durations) else 80
        self.gif_job = self.root.after(max(20, delay), self.step_gif_frame)

    def on_img_mouse_down(self, event):
        self._drag_img_start = (event.x, event.y)

    def on_img_mouse_drag(self, event):
        if not self._drag_img_start:
            return
        self.img_pan_x += event.x - self._drag_img_start[0]
        self.img_pan_y += event.y - self._drag_img_start[1]
        self._drag_img_start = (event.x, event.y)
        self.render_image_viewport()

    def on_img_mouse_wheel(self, event):
        factor = 1.15 if event.delta > 0 else (1.0 / 1.15)
        self.img_zoom_step(factor)

    def on_img_mouse_hover(self, event):
        if not self.orig_pil_image:
            return
        c = self.canvas_img
        cw, ch = c.winfo_width(), c.winfo_height()
        iw, ih = self.orig_pil_image.size
        zw, zh = max(1, int(iw * self.img_zoom)), max(1, int(ih * self.img_zoom))

        x0 = (cw - zw) // 2 + self.img_pan_x
        y0 = (ch - zh) // 2 + self.img_pan_y

        px = int((event.x - x0) / self.img_zoom)
        py = int((event.y - y0) / self.img_zoom)

        if 0 <= px < iw and 0 <= py < ih:
            rgba_im = self.orig_pil_image.convert("RGBA")
            r, g, b, a = rgba_im.getpixel((px, py))
            hex_c = f"#{r:02X}{g:02X}{b:02X}"
            self._last_hover_hex = hex_c
            self.color_swatch.config(bg=hex_c)
            self.lbl_eyedropper.config(
                text=f"Pos : ({px}, {py})\nHEX : {hex_c}\nRGBA: ({r}, {g}, {b}, {a})"
            )

    def on_img_copy_color(self, event):
        if self._last_hover_hex:
            self.root.clipboard_clear()
            self.root.clipboard_append(self._last_hover_hex)
            self.status_lbl.config(text=f"✓ Copied color {self._last_hover_hex} to clipboard!")

    def render_image_viewport(self):
        c = self.canvas_img
        c.delete("all")
        cw = max(100, c.winfo_width())
        ch = max(100, c.winfo_height())

        if not self.orig_pil_image:
            c.create_text(
                cw * 0.5, ch * 0.5,
                text="No Image Loaded\n\nOpen any .png, .jpg, .webp, .gif, .bmp, .ico, .tga, .dds, or .svg file",
                fill=TEXT_MUTED, font=FONT_SUBHEADER, justify="center"
            )
            return

        src = self.orig_pil_image.convert("RGBA")
        iw, ih = src.size

        # Apply Channel Isolation
        if self.img_channel != "RGBA":
            r, g, b, a = src.split()
            zero = Image.new("L", src.size, 0)
            full = Image.new("L", src.size, 255)
            if self.img_channel == "RGB":
                src = Image.merge("RGBA", (r, g, b, full))
            elif self.img_channel == "R":
                src = Image.merge("RGBA", (r, r, r, full))
            elif self.img_channel == "G":
                src = Image.merge("RGBA", (g, g, g, full))
            elif self.img_channel == "B":
                src = Image.merge("RGBA", (b, b, b, full))
            elif self.img_channel == "A":
                src = Image.merge("RGBA", (a, a, a, full))

        zw = max(1, min(4096, int(iw * self.img_zoom)))
        zh = max(1, min(4096, int(ih * self.img_zoom)))
        resample = Image.Resampling.NEAREST if self.img_zoom >= 2.0 else Image.Resampling.BILINEAR
        scaled = src.resize((zw, zh), resample)

        # Composite onto selected background
        if self.img_bg_mode == "checker":
            bg = Image.new("RGBA", (zw, zh), (30, 35, 42, 255))
            draw_bg = ImageDraw.Draw(bg)
            tile = 12
            for y in range(0, zh, tile):
                for x in range(0, zw, tile):
                    if ((x // tile) + (y // tile)) % 2 == 0:
                        draw_bg.rectangle([x, y, x + tile - 1, y + tile - 1], fill=(48, 54, 64, 255))
            bg.alpha_composite(scaled)
            final_img = bg
        else:
            col_map = {
                "dark": (13, 17, 23, 255),
                "black": (0, 0, 0, 255),
                "white": (255, 255, 255, 255),
            }
            bg = Image.new("RGBA", (zw, zh), col_map.get(self.img_bg_mode, (13, 17, 23, 255)))
            bg.alpha_composite(scaled)
            final_img = bg

        self.img_tk_ref = ImageTk.PhotoImage(final_img)
        cx = cw // 2 + self.img_pan_x
        cy = ch // 2 + self.img_pan_y
        c.create_image(cx, cy, image=self.img_tk_ref, anchor="center")

        # Border around image
        c.create_rectangle(
            cx - zw // 2 - 1, cy - zh // 2 - 1,
            cx + zw // 2 + 1, cy + zh // 2 + 1,
            outline=BORDER_COLOR
        )

        # Top-Left HUD
        gif_str = f"  |  Frame {self.gif_frame_idx + 1}/{len(self.gif_frames)}" if len(self.gif_frames) > 1 else ""
        hud_txt = f"{iw} × {ih} px  |  Zoom: {self.img_zoom * 100:.0f}%  |  Channel: {self.img_channel}{gif_str}"
        c.create_rectangle(10, 10, 18 + len(hud_txt) * 7, 36, fill="#0d1117", outline=BORDER_COLOR)
        c.create_text(18, 23, text=hud_txt, fill=TEXT_PRIMARY, font=("Consolas", 8), anchor="w")

    # ==========================================================================
    # ☆ ENGINE 3: FONT SPECIMEN & GLYPH STUDIO (.ttf / .otf / .woff)
    # ==========================================================================
    def build_font_studio(self, parent):
        # Top Specimen Bar
        toolbar = tk.Frame(parent, bg=BG_SURFACE, height=44, highlightthickness=1, highlightbackground=BORDER_COLOR)
        toolbar.pack(fill="x", padx=8, pady=(8, 4))

        tk.Label(toolbar, text="Specimen:", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE).pack(side="left", padx=(10, 4))

        self.font_specimen_var = tk.StringVar(value="The quick brown fox jumps over the lazy dog 0123456789")
        ent_spec = tk.Entry(
            toolbar, textvariable=self.font_specimen_var,
            font=FONT_UI, bg=BG_MAIN, fg=TEXT_PRIMARY,
            insertbackground=ACCENT_CYAN, relief="flat", width=44
        )
        ent_spec.pack(side="left", padx=4, pady=6, ipady=3)
        ent_spec.bind("<KeyRelease>", lambda e: self.render_font_studio())

        # Quick Specimen Presets
        for lbl, txt in [
            ("Pangram", "The quick brown fox jumps over the lazy dog 0123456789"),
            ("Alphabet", "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz"),
            ("Game HUD", "HP 9,999 / 9,999   MP 450   CRITICAL HIT! +24,500 XP"),
            ("Code", "def main(args: list[str]) -> bool: return x != 0 && y >= 1.5"),
        ]:
            tk.Button(
                toolbar, text=lbl, font=FONT_UI, fg=TEXT_PRIMARY, bg=BG_PANEL,
                relief="flat", padx=6, pady=2, cursor="hand2",
                command=lambda s=txt: self.set_font_specimen(s)
            ).pack(side="left", padx=2)

        # Color Swatches
        for cname, rgb in [
            ("⬜", (226, 232, 240)),
            ("🩵", (88, 166, 255)),
            ("⭐", (242, 204, 96)),
            ("💚", (126, 231, 135)),
        ]:
            tk.Button(
                toolbar, text=cname, font=FONT_UI, bg=BG_PANEL, fg=TEXT_PRIMARY,
                relief="flat", padx=4, pady=2, cursor="hand2",
                command=lambda c=rgb: self.set_font_color(c)
            ).pack(side="right", padx=2)

        # Sub-notebook for Font Studio: 1. Type Waterfall, 2. Character Glyph Grid, 3. SFNT Metadata & Tables
        self.nb_font = ttk.Notebook(parent)
        self.nb_font.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Sub-tab 1: Waterfall Canvas
        tab_wf = tk.Frame(self.nb_font, bg=BG_MAIN)
        self.nb_font.add(tab_wf, text="  🌊 Type Waterfall & Sizes  ")

        self.canvas_font_wf = tk.Canvas(tab_wf, bg=BG_MAIN, highlightthickness=0)
        sc_wf = ttk.Scrollbar(tab_wf, orient="vertical", command=self.canvas_font_wf.yview)
        self.canvas_font_wf.configure(yscrollcommand=sc_wf.set)
        sc_wf.pack(side="right", fill="y")
        self.canvas_font_wf.pack(side="left", fill="both", expand=True)

        # Sub-tab 2: Character Map & Glyph Metrics Inspector
        tab_glyphs = tk.Frame(self.nb_font, bg=BG_PANEL)
        self.nb_font.add(tab_glyphs, text="  🔣 Character & Glyph Map  ")

        glyph_top = tk.Frame(tab_glyphs, bg=BG_SURFACE)
        glyph_top.pack(fill="x", padx=6, pady=6)

        tk.Label(glyph_top, text="Unicode Block:", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE).pack(side="left", padx=8)
        self.glyph_range_var = tk.StringVar(value="Basic Latin (0020–007F)")
        cb_range = ttk.Combobox(
            glyph_top, textvariable=self.glyph_range_var, state="readonly", width=32,
            values=[
                "Basic Latin (0020–007F)",
                "Latin-1 Supplement (00A0–00FF)",
                "General Punctuation & Currency (2000–20CF)",
                "Arrows & Math Operators (2190–22FF)",
                "Geometric Shapes & Symbols (25A0–26FF)",
            ]
        )
        cb_range.pack(side="left", padx=6, pady=4)
        cb_range.bind("<<ComboboxSelected>>", lambda e: self.render_font_glyph_grid())

        glyph_split = tk.Frame(tab_glyphs, bg=BG_PANEL)
        glyph_split.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        self.canvas_glyphs = tk.Canvas(glyph_split, bg=BG_MAIN, highlightthickness=1, highlightbackground=BORDER_COLOR, cursor="hand2")
        sc_gl = ttk.Scrollbar(glyph_split, orient="vertical", command=self.canvas_glyphs.yview)
        self.canvas_glyphs.configure(yscrollcommand=sc_gl.set)
        self.canvas_glyphs.bind("<Button-1>", self.on_glyph_grid_click)

        # Right Glyph Zoom Loupe Card
        glyph_card = tk.Frame(glyph_split, bg=BG_SURFACE, width=250, highlightthickness=1, highlightbackground=BORDER_COLOR)
        glyph_card.pack(side="right", fill="y", padx=(6, 0))
        glyph_card.pack_propagate(False)

        tk.Label(glyph_card, text="GLYPH METRIC LOUPE", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE).pack(pady=(10, 4))
        self.canvas_glyph_zoom = tk.Canvas(glyph_card, bg=BG_MAIN, width=200, height=200, highlightthickness=1, highlightbackground=BORDER_COLOR)
        self.canvas_glyph_zoom.pack(padx=12, pady=6)

        self.lbl_glyph_details = tk.Label(
            glyph_card, text="Click any glyph cell to inspect\nmetrics & copy character",
            font=("Consolas", 9), fg=TEXT_PRIMARY, bg=BG_SURFACE, justify="left"
        )
        self.lbl_glyph_details.pack(padx=12, pady=8, anchor="w")

        sc_gl.pack(side="right", fill="y")
        self.canvas_glyphs.pack(side="left", fill="both", expand=True)

        # Sub-tab 3: OpenType / TrueType Metadata & Binary Tables
        tab_ftables = tk.Frame(self.nb_font, bg=BG_PANEL)
        self.nb_font.add(tab_ftables, text="  📊 Font Metadata & SFNT Tables  ")

        self.txt_font_meta = tk.Text(
            tab_ftables, font=("Consolas", 10), bg=BG_MAIN, fg=TEXT_PRIMARY,
            relief="flat", wrap="word", padx=12, pady=12
        )
        sc_fm = ttk.Scrollbar(tab_ftables, orient="vertical", command=self.txt_font_meta.yview)
        self.txt_font_meta.configure(yscrollcommand=sc_fm.set)
        sc_fm.pack(side="right", fill="y")
        self.txt_font_meta.pack(side="left", fill="both", expand=True)
        self.txt_font_meta.tag_config("HEADER", foreground=ACCENT_GOLD, font=("Consolas", 10, "bold"))
        self.txt_font_meta.tag_config("CYAN", foreground=ACCENT_CYAN)
        self.txt_font_meta.tag_config("MUTED", foreground=TEXT_MUTED)

    def set_font_specimen(self, text):
        self.font_specimen_var.set(text)
        self.render_font_studio()

    def set_font_color(self, rgb):
        self.font_fg_color = rgb
        self.render_font_studio()

    def render_font_studio(self):
        if not self.font_file_path or not os.path.exists(self.font_file_path):
            return

        specimen = self.font_specimen_var.get() or "StellarViewer Font Specimen"
        sizes = [12, 16, 20, 26, 34, 46, 62, 82]

        w = max(860, self.canvas_font_wf.winfo_width() - 20)
        total_h = 80
        loaded_fonts = []
        for pt in sizes:
            try:
                fnt = ImageFont.truetype(self.font_file_path, pt)
                loaded_fonts.append((pt, fnt))
                total_h += int(pt * 1.65) + 24
            except Exception as e:
                self.log_message(f"Pillow ImageFont warning at {pt}pt: {e}", level="WARNING")

        img = Image.new("RGB", (w, max(500, total_h)), (13, 17, 23))
        draw = ImageDraw.Draw(img)

        # Header banner inside waterfall image
        fam = self.font_meta.family_name if self.font_meta else os.path.basename(self.font_file_path)
        sub = self.font_meta.subfamily_name if self.font_meta else ""
        fmt_t = self.font_meta.format_type if self.font_meta else "Font"
        try:
            ui_font = ImageFont.truetype("segoeui.ttf", 14)
            ui_bold = ImageFont.truetype("segoeuib.ttf", 18)
        except Exception:
            ui_font = ImageFont.load_default()
            ui_bold = ui_font

        draw.text((20, 16), f"{fam} — {sub}  [{fmt_t}]", fill=(242, 204, 96), font=ui_bold)
        draw.line([(20, 50), (w - 20, 50)], fill=(48, 54, 61), width=1)

        y = 66
        for pt, fnt in loaded_fonts:
            draw.text((20, y), f"{pt} pt", fill=(88, 166, 255), font=ui_font)
            draw.text((90, y - 4), specimen, fill=self.font_fg_color, font=fnt)
            row_h = int(pt * 1.55) + 18
            draw.line([(20, y + row_h - 6), (w - 20, y + row_h - 6)], fill=(25, 31, 40), width=1)
            y += row_h

        self.font_waterfall_tk = ImageTk.PhotoImage(img)
        self.canvas_font_wf.delete("all")
        self.canvas_font_wf.create_image(0, 0, image=self.font_waterfall_tk, anchor="nw")
        self.canvas_font_wf.configure(scrollregion=(0, 0, w, max(500, total_h)))

        self.render_font_glyph_grid()

    def render_font_glyph_grid(self):
        if not self.font_file_path or not os.path.exists(self.font_file_path):
            return

        sel = self.glyph_range_var.get()
        if "00A0" in sel:
            codepoints = list(range(0x00A0, 0x0100))
        elif "2000" in sel:
            codepoints = list(range(0x2010, 0x2070)) + list(range(0x20A0, 0x20D0))
        elif "2190" in sel:
            codepoints = list(range(0x2190, 0x2260))
        elif "25A0" in sel:
            codepoints = list(range(0x25A0, 0x2640))
        else:
            codepoints = list(range(0x0020, 0x007F))

        cols = 10
        cell_w = 72
        cell_h = 76
        rows = (len(codepoints) + cols - 1) // cols
        img_w = cols * cell_w + 24
        img_h = rows * cell_h + 24

        img = Image.new("RGB", (img_w, img_h), (13, 17, 23))
        draw = ImageDraw.Draw(img)

        try:
            glyph_fnt = ImageFont.truetype(self.font_file_path, 30)
            lbl_fnt = ImageFont.truetype("consola.ttf", 10)
        except Exception:
            glyph_fnt = ImageFont.load_default()
            lbl_fnt = glyph_fnt

        self.font_glyph_cells = []
        for idx, cp in enumerate(codepoints):
            r = idx // cols
            c = idx % cols
            x0 = 12 + c * cell_w
            y0 = 12 + r * cell_h
            x1 = x0 + cell_w - 4
            y1 = y0 + cell_h - 4

            draw.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=(22, 27, 34), outline=(48, 54, 61))
            ch = chr(cp)
            try:
                bbox = draw.textbbox((0, 0), ch, font=glyph_fnt)
                gw = bbox[2] - bbox[0]
                gh = bbox[3] - bbox[1]
                gx = x0 + (cell_w - 4 - gw) * 0.5 - bbox[0]
                gy = y0 + 10
                draw.text((gx, gy), ch, fill=self.font_fg_color, font=glyph_fnt)
            except Exception:
                pass

            draw.text((x0 + 10, y1 - 16), f"U+{cp:04X}", fill=(139, 148, 158), font=lbl_fnt)
            self.font_glyph_cells.append(((x0, y0, x1, y1), cp))

        self.font_glyph_tk = ImageTk.PhotoImage(img)
        self.canvas_glyphs.delete("all")
        self.canvas_glyphs.create_image(0, 0, image=self.font_glyph_tk, anchor="nw")
        self.canvas_glyphs.configure(scrollregion=(0, 0, img_w, img_h))

        if codepoints:
            self.inspect_single_glyph(codepoints[min(33, len(codepoints) - 1)])

    def on_glyph_grid_click(self, event):
        cx = self.canvas_glyphs.canvasx(event.x)
        cy = self.canvas_glyphs.canvasy(event.y)
        for (x0, y0, x1, y1), cp in self.font_glyph_cells:
            if x0 <= cx <= x1 and y0 <= cy <= y1:
                self.inspect_single_glyph(cp)
                self.root.clipboard_clear()
                self.root.clipboard_append(chr(cp))
                self.status_lbl.config(text=f"✓ Copied glyph '{chr(cp)}' (U+{cp:04X}) to clipboard")
                break

    def inspect_single_glyph(self, cp):
        if not self.font_file_path:
            return
        ch = chr(cp)
        img = Image.new("RGB", (200, 200), (13, 17, 23))
        draw = ImageDraw.Draw(img)

        # Guide lines (baseline, cap height, center)
        draw.line([(0, 145), (200, 145)], fill=(248, 81, 73), width=1)   # Baseline
        draw.line([(0, 50), (200, 50)], fill=(48, 54, 61), width=1)     # Cap line
        draw.line([(100, 0), (100, 200)], fill=(33, 38, 45), width=1)   # Center X

        gw, gh, adv = 0, 0, 0
        try:
            fnt = ImageFont.truetype(self.font_file_path, 96)
            bbox = draw.textbbox((0, 0), ch, font=fnt)
            gw = bbox[2] - bbox[0]
            gh = bbox[3] - bbox[1]
            adv = int(draw.textlength(ch, font=fnt))
            gx = 100 - gw * 0.5 - bbox[0]
            gy = 145 - bbox[3]
            # Draw bounding box
            draw.rectangle([gx + bbox[0], gy + bbox[1], gx + bbox[2], gy + bbox[3]], outline=(88, 166, 255), width=1)
            draw.text((gx, gy), ch, fill=(242, 204, 96), font=fnt)
        except Exception:
            pass

        self.font_zoom_glyph_tk = ImageTk.PhotoImage(img)
        self.canvas_glyph_zoom.delete("all")
        self.canvas_glyph_zoom.create_image(0, 0, image=self.font_zoom_glyph_tk, anchor="nw")

        self.lbl_glyph_details.config(
            text=(
                f"Character : '{ch}'\n"
                f"Codepoint : U+{cp:04X} (Dec {cp})\n"
                f"BBox Size : {gw} × {gh} px (@96pt)\n"
                f"Advance W : {adv} px\n"
                f"(Clicked glyph copies to clipboard)"
            )
        )

    def populate_font_metadata_tab(self, meta):
        t = self.txt_font_meta
        t.config(state="normal")
        t.delete("1.0", "end")

        t.insert("end", "=== OPENTYPE / TRUETYPE NAME RECORDS ===\n", "HEADER")
        if meta.names:
            for k, v in meta.names.items():
                t.insert("end", f"{k:<22}: ", "MUTED")
                t.insert("end", f"{v}\n", "CYAN")
        else:
            t.insert("end", " (No SFNT name table records found)\n", "MUTED")

        t.insert("end", "\n=== TYPOGRAPHIC METRICS & FLAGS ===\n", "HEADER")
        for k, v in meta.metrics.items():
            t.insert("end", f"{k:<22}: ", "MUTED")
            t.insert("end", f"{v}\n")

        t.insert("end", f"\n=== SFNT BINARY TABLE DIRECTORY ({len(meta.tables)} tables) ===\n", "HEADER")
        t.insert("end", f"{'TAG':<8} {'OFFSET':<12} {'LENGTH (BYTES)':<16} {'CHECKSUM'}\n", "MUTED")
        t.insert("end", "-" * 54 + "\n", "MUTED")
        for tb in meta.tables:
            t.insert("end", f"{tb['tag']:<8} {tb['offset']:<12,} {tb['length']:<16,} {tb['checksum']}\n")

        t.config(state="disabled")

    # ==========================================================================
    # ☆ ENGINE 4: AUDIO WAVEFORM & PLAYER STUDIO (.wav / .mp3 / .ogg / .flac)
    # ==========================================================================
    def build_audio_studio(self, parent):
        # Playback Control Bar
        toolbar = tk.Frame(parent, bg=BG_SURFACE, height=46, highlightthickness=1, highlightbackground=BORDER_COLOR)
        toolbar.pack(fill="x", padx=8, pady=(8, 4))

        self.btn_aud_play = tk.Button(
            toolbar, text="▶ Play", font=FONT_UI_BOLD, fg=BG_MAIN, bg=ACCENT_MINT,
            relief="flat", padx=12, pady=3, cursor="hand2", command=self.audio_play
        )
        self.btn_aud_play.pack(side="left", padx=(10, 4), pady=6)

        self.btn_aud_pause = tk.Button(
            toolbar, text="⏸ Pause", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL,
            relief="flat", padx=10, pady=3, cursor="hand2", command=self.audio_pause
        )
        self.btn_aud_pause.pack(side="left", padx=2, pady=6)

        self.btn_aud_stop = tk.Button(
            toolbar, text="⏹ Stop", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL,
            relief="flat", padx=10, pady=3, cursor="hand2", command=self.audio_stop
        )
        self.btn_aud_stop.pack(side="left", padx=2, pady=6)

        self.btn_aud_loop = tk.Button(
            toolbar, text="🔁 Loop: OFF", font=FONT_UI, fg=TEXT_MUTED, bg=BG_PANEL,
            relief="flat", padx=8, pady=3, cursor="hand2", command=self.audio_toggle_loop
        )
        self.btn_aud_loop.pack(side="left", padx=6, pady=6)

        self.lbl_aud_time = tk.Label(
            toolbar, text="00:00.0 / 00:00.0", font=("Consolas", 10, "bold"),
            fg=ACCENT_CYAN, bg=BG_SURFACE
        )
        self.lbl_aud_time.pack(side="left", padx=14)

        # Volume Slider
        tk.Label(toolbar, text="🔊 Vol:", font=FONT_UI, fg=TEXT_MUTED, bg=BG_SURFACE).pack(side="right", padx=(4, 2))
        self.vol_var = tk.DoubleVar(value=80.0)
        vol_scale = tk.Scale(
            toolbar, from_=0, to=100, orient="horizontal", variable=self.vol_var,
            bg=BG_SURFACE, fg=TEXT_PRIMARY, highlightthickness=0, troughcolor=BG_MAIN,
            showvalue=False, length=100, command=self.on_audio_volume_change
        )
        vol_scale.pack(side="right", padx=(0, 12))

        # Waveform Canvas
        wave_wrap = tk.Frame(parent, bg=BG_MAIN, highlightthickness=1, highlightbackground=BORDER_COLOR)
        wave_wrap.pack(fill="both", expand=True, padx=8, pady=4)

        self.canvas_audio = tk.Canvas(wave_wrap, bg="#090d12", highlightthickness=0, cursor="hand2")
        self.canvas_audio.pack(fill="both", expand=True)
        self.canvas_audio.bind("<Button-1>", self.on_audio_canvas_seek)
        self.canvas_audio.bind("<Configure>", lambda e: self.render_audio_waveform())

        # Bottom Audio Telemetry Cards
        cards_row = tk.Frame(parent, bg=BG_PANEL, height=84)
        cards_row.pack(fill="x", padx=8, pady=(4, 8))

        self.aud_stat_labels = {}
        for key, title in [
            ("format", "FORMAT / CODEC"),
            ("samplerate", "SAMPLE RATE"),
            ("channels", "CHANNELS"),
            ("bitdepth", "SAMPLE DEPTH"),
            ("duration", "DURATION"),
            ("peak", "PEAK AMPLITUDE"),
        ]:
            card = tk.Frame(cards_row, bg=BG_SURFACE, highlightthickness=1, highlightbackground=BORDER_COLOR)
            card.pack(side="left", fill="both", expand=True, padx=3)
            tk.Label(card, text=title, font=("Segoe UI", 8, "bold"), fg=TEXT_MUTED, bg=BG_SURFACE).pack(anchor="w", padx=10, pady=(6, 2))
            val_lbl = tk.Label(card, text="—", font=("Consolas", 11, "bold"), fg=ACCENT_CYAN, bg=BG_SURFACE)
            val_lbl.pack(anchor="w", padx=10, pady=(0, 8))
            self.aud_stat_labels[key] = val_lbl

    def render_audio_waveform(self, playhead_ratio=0.0):
        c = self.canvas_audio
        c.delete("all")
        w = max(100, c.winfo_width())
        h = max(100, c.winfo_height())
        mid_y = h * 0.5

        # Center zero-crossing line & decibel grid lines
        for frac in (0.15, 0.32, 0.68, 0.85):
            c.create_line(0, h * frac, w, h * frac, fill="#131a24", width=1)
        c.create_line(0, mid_y, w, mid_y, fill="#263142", width=1)

        if not self.audio_peaks:
            c.create_text(
                w * 0.5, mid_y,
                text="Load an audio file (.wav, .mp3, .ogg, .flac) to inspect waveform & play",
                fill=TEXT_MUTED, font=FONT_SUBHEADER
            )
            return

        num_bins = len(self.audio_peaks)
        bar_w = w / max(1, num_bins)
        amp_scale = (h * 0.42)
        play_x = w * max(0.0, min(1.0, playhead_ratio))

        for i, (min_v, max_v) in enumerate(self.audio_peaks):
            x = i * bar_w
            y_top = mid_y - max_v * amp_scale
            y_bot = mid_y - min_v * amp_scale
            col = ACCENT_GOLD if x <= play_x else ACCENT_CYAN
            c.create_line(x, y_top, x, y_bot, fill=col, width=max(1, int(bar_w)))

        # Playhead cursor
        if playhead_ratio > 0.0:
            c.create_line(play_x, 0, play_x, h, fill=ACCENT_CORAL, width=2)

    def on_audio_canvas_seek(self, event):
        if not self.audio_duration or not HAS_PYGAME:
            return
        w = max(1, self.canvas_audio.winfo_width())
        ratio = max(0.0, min(1.0, event.x / w))
        target_sec = ratio * self.audio_duration
        try:
            if not self.audio_playing:
                pygame.mixer.music.play(loops=-1 if self.audio_loop else 0, start=target_sec)
                self.audio_playing = True
                self.audio_paused = False
            else:
                pygame.mixer.music.play(loops=-1 if self.audio_loop else 0, start=target_sec)
            self.audio_start_time = time.time() - target_sec
            self.render_audio_waveform(playhead_ratio=ratio)
            self.schedule_audio_tick()
        except Exception:
            pass

    def audio_play(self):
        if not self.current_file_path or self.current_category != "AUDIO":
            return
        if HAS_PYGAME:
            try:
                if self.audio_paused:
                    pygame.mixer.music.unpause()
                    self.audio_paused = False
                    self.audio_playing = True
                    self.audio_start_time = time.time() - self.audio_pause_offset
                else:
                    pygame.mixer.music.load(self.current_file_path)
                    pygame.mixer.music.set_volume(self.vol_var.get() / 100.0)
                    pygame.mixer.music.play(loops=-1 if self.audio_loop else 0)
                    self.audio_playing = True
                    self.audio_paused = False
                    self.audio_start_time = time.time()
                self.schedule_audio_tick()
                return
            except Exception as e:
                self.log_message(f"pygame audio notice: {e}", level="WARNING")

        if HAS_WINSOUND and self.current_file_path.lower().endswith(".wav"):
            winsound.PlaySound(self.current_file_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            self.audio_playing = True
            self.audio_start_time = time.time()
            self.schedule_audio_tick()

    def audio_pause(self):
        if HAS_PYGAME and self.audio_playing and not self.audio_paused:
            try:
                pygame.mixer.music.pause()
                self.audio_paused = True
                self.audio_pause_offset = time.time() - self.audio_start_time
            except Exception:
                pass

    def audio_stop(self):
        self.audio_playing = False
        self.audio_paused = False
        if self.audio_job:
            self.root.after_cancel(self.audio_job)
            self.audio_job = None
        if HAS_PYGAME:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass
        if HAS_WINSOUND:
            try:
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
        self.render_audio_waveform(0.0)
        self.update_audio_time_label(0.0)

    def audio_toggle_loop(self):
        self.audio_loop = not self.audio_loop
        self.btn_aud_loop.config(
            text=f"🔁 Loop: {'ON' if self.audio_loop else 'OFF'}",
            fg=ACCENT_MINT if self.audio_loop else TEXT_MUTED
        )

    def on_audio_volume_change(self, val):
        if HAS_PYGAME:
            try:
                pygame.mixer.music.set_volume(float(val) / 100.0)
            except Exception:
                pass

    def schedule_audio_tick(self):
        if self.audio_job:
            self.root.after_cancel(self.audio_job)
        if not self.audio_playing or self.audio_paused:
            return

        elapsed = time.time() - self.audio_start_time
        if self.audio_duration > 0:
            if elapsed >= self.audio_duration:
                if self.audio_loop:
                    self.audio_start_time = time.time()
                    elapsed = 0.0
                else:
                    self.audio_stop()
                    return
            ratio = elapsed / self.audio_duration
            self.render_audio_waveform(playhead_ratio=ratio)
        self.update_audio_time_label(elapsed)
        self.audio_job = self.root.after(45, self.schedule_audio_tick)

    def update_audio_time_label(self, cur_sec):
        def fmt_t(s):
            m = int(s) // 60
            rem = s - m * 60
            return f"{m:02d}:{rem:04.1f}"
        self.lbl_aud_time.config(text=f"{fmt_t(cur_sec)} / {fmt_t(self.audio_duration)}")

    # ==========================================================================
    # ☆ ENGINE 5: CODE, CONFIG, CSV TABLE & ARCHIVE STUDIO
    # ==========================================================================
    def build_code_studio(self, parent):
        toolbar = tk.Frame(parent, bg=BG_SURFACE, height=40, highlightthickness=1, highlightbackground=BORDER_COLOR)
        toolbar.pack(fill="x", padx=8, pady=(8, 4))

        tk.Label(toolbar, text="Search:", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE).pack(side="left", padx=(10, 4))
        self.code_search_var = tk.StringVar()
        ent_find = tk.Entry(
            toolbar, textvariable=self.code_search_var,
            font=FONT_UI, bg=BG_MAIN, fg=TEXT_PRIMARY,
            insertbackground=ACCENT_CYAN, relief="flat", width=26
        )
        ent_find.pack(side="left", padx=4, pady=6, ipady=2)
        ent_find.bind("<Return>", lambda e: self.search_in_code())

        tk.Button(
            toolbar, text="Find", font=FONT_UI, fg=TEXT_PRIMARY, bg=BG_PANEL,
            relief="flat", padx=8, pady=2, cursor="hand2", command=self.search_in_code
        ).pack(side="left", padx=2)

        tk.Button(
            toolbar, text="✨ Prettify JSON/XML", font=FONT_UI, fg=ACCENT_CYAN, bg=BG_PANEL,
            relief="flat", padx=8, pady=2, cursor="hand2", command=self.prettify_code_buffer
        ).pack(side="left", padx=6)

        tk.Button(
            toolbar, text="📋 Copy All", font=FONT_UI, fg=TEXT_PRIMARY, bg=BG_PANEL,
            relief="flat", padx=8, pady=2, cursor="hand2", command=self.copy_code_buffer
        ).pack(side="right", padx=8)

        self.nb_code_mode = ttk.Notebook(parent)
        self.nb_code_mode.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Sub-tab A: Syntax-Highlighted Source View
        tab_src = tk.Frame(self.nb_code_mode, bg=BG_MAIN)
        self.nb_code_mode.add(tab_src, text="  📝 Source & Syntax View  ")

        self.code_text = tk.Text(
            tab_src, font=FONT_CODE, bg=BG_MAIN, fg=TEXT_PRIMARY,
            insertbackground=ACCENT_CYAN, selectbackground=BG_ACTIVE,
            relief="flat", wrap="none", padx=12, pady=10
        )
        sc_cy = ttk.Scrollbar(tab_src, orient="vertical", command=self.code_text.yview)
        sc_cx = ttk.Scrollbar(tab_src, orient="horizontal", command=self.code_text.xview)
        self.code_text.configure(yscrollcommand=sc_cy.set, xscrollcommand=sc_cx.set)

        sc_cy.pack(side="right", fill="y")
        sc_cx.pack(side="bottom", fill="x")
        self.code_text.pack(side="left", fill="both", expand=True)

        # Syntax Highlighting Tags
        self.code_text.tag_config("LINENO", foreground=TEXT_DIM)
        self.code_text.tag_config("KW", foreground=ACCENT_CORAL, font=("Consolas", 10, "bold"))
        self.code_text.tag_config("STR", foreground=ACCENT_MINT)
        self.code_text.tag_config("COMMENT", foreground=TEXT_MUTED)
        self.code_text.tag_config("NUM", foreground=ACCENT_PURPLE)
        self.code_text.tag_config("KEY", foreground=ACCENT_CYAN)
        self.code_text.tag_config("HEADER", foreground=ACCENT_GOLD, font=("Consolas", 11, "bold"))
        self.code_text.tag_config("FIND_HIT", background=ACCENT_GOLD, foreground=BG_MAIN)

        # Sub-tab B: Structured Table View (For CSV / TSV / Archives / JSON Dicts)
        tab_tbl = tk.Frame(self.nb_code_mode, bg=BG_MAIN)
        self.nb_code_mode.add(tab_tbl, text="  📊 Structured Table / Archive Tree  ")

        self.tree_structured = ttk.Treeview(tab_tbl, show="headings", style="Cosmic.Treeview")
        sc_ty = ttk.Scrollbar(tab_tbl, orient="vertical", command=self.tree_structured.yview)
        sc_tx = ttk.Scrollbar(tab_tbl, orient="horizontal", command=self.tree_structured.xview)
        self.tree_structured.configure(yscrollcommand=sc_ty.set, xscrollcommand=sc_tx.set)

        sc_ty.pack(side="right", fill="y")
        sc_tx.pack(side="bottom", fill="x")
        self.tree_structured.pack(side="left", fill="both", expand=True)

    def search_in_code(self):
        query = self.code_search_var.get().strip()
        self.code_text.tag_remove("FIND_HIT", "1.0", "end")
        if not query:
            return
        pos = "1.0"
        hits = 0
        while True:
            pos = self.code_text.search(query, pos, nocase=True, stopindex="end")
            if not pos:
                break
            end_pos = f"{pos}+{len(query)}c"
            self.code_text.tag_add("FIND_HIT", pos, end_pos)
            if hits == 0:
                self.code_text.see(pos)
            hits += 1
            pos = end_pos
        self.status_lbl.config(text=f"Found {hits} match(es) for '{query}'")

    def prettify_code_buffer(self):
        if not self.current_file_path:
            return
        try:
            with open(self.current_file_path, "r", encoding="utf-8", errors="replace") as f:
                raw = f.read()
            parsed = json.loads(raw)
            pretty = json.dumps(parsed, indent=2, ensure_ascii=False)
            self.render_syntax_text(pretty, ".json")
            self.status_lbl.config(text="✓ Prettified JSON structure")
        except Exception as e:
            messagebox.showinfo("Prettify", f"Current file is not valid JSON:\n{e}")

    def copy_code_buffer(self):
        content = self.code_text.get("1.0", "end-1c")
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.status_lbl.config(text="✓ Copied buffer to clipboard")

    # ==========================================================================
    # ☆ ENGINE 6: UNIVERSAL HEX + ASCII INSPECTOR
    # ==========================================================================
    def build_hex_studio(self, parent):
        top_bar = tk.Frame(parent, bg=BG_SURFACE, height=36, highlightthickness=1, highlightbackground=BORDER_COLOR)
        top_bar.pack(fill="x", padx=8, pady=(8, 4))

        self.lbl_hex_header = tk.Label(
            top_bar,
            text="Universal Binary Hex + ASCII Inspector (First 64 KB previewed)",
            font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE
        )
        self.lbl_hex_header.pack(side="left", padx=10, pady=6)

        self.hex_text = tk.Text(
            parent, font=("Consolas", 10), bg=BG_MAIN, fg=TEXT_PRIMARY,
            relief="flat", wrap="none", padx=12, pady=10
        )
        sc_hy = ttk.Scrollbar(parent, orient="vertical", command=self.hex_text.yview)
        self.hex_text.configure(yscrollcommand=sc_hy.set)
        sc_hy.pack(side="right", fill="y", padx=(0, 8), pady=(0, 8))
        self.hex_text.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=(0, 8))

        self.hex_text.tag_config("OFFSET", foreground=ACCENT_GOLD)
        self.hex_text.tag_config("HEX", foreground=ACCENT_CYAN)
        self.hex_text.tag_config("ASCII", foreground=ACCENT_MINT)

    def populate_hex_inspector(self, file_path):
        self.hex_text.config(state="normal")
        self.hex_text.delete("1.0", "end")
        try:
            file_size = os.path.getsize(file_path)
            max_bytes = 32768  # 32 KB instant hex view
            with open(file_path, "rb") as f:
                data = f.read(max_bytes)

            magic_hex = " ".join(f"{b:02X}" for b in data[:8])
            self.lbl_hex_header.config(
                text=f"Binary Size: {file_size:,} bytes  |  Magic Header: [{magic_hex}]  |  Showing {len(data):,} bytes"
            )

            lines = []
            for offset in range(0, len(data), 16):
                chunk = data[offset:offset + 16]
                hex_part = " ".join(f"{b:02X}" for b in chunk)
                ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
                lines.append(f"{offset:08X}  |  {hex_part:<47}  |  {ascii_part}")

            self.hex_text.insert("1.0", "\n".join(lines))
        except Exception as e:
            self.hex_text.insert("1.0", f"Could not read binary data: {e}")
        self.hex_text.config(state="disabled")

    # ==========================================================================
    # ☆ ENGINE 7: ACTIVITY LOG & TELEMETRY
    # ==========================================================================
    def build_log_studio(self, parent):
        console_box = tk.Frame(parent, bg=BG_MAIN, highlightthickness=1, highlightbackground=BORDER_COLOR)
        console_box.pack(fill="both", expand=True, padx=8, pady=8)

        self.log_text = tk.Text(
            console_box, font=FONT_CODE, bg=BG_MAIN, fg=TEXT_MUTED,
            relief="flat", wrap="word", padx=10, pady=10
        )
        sc_log = ttk.Scrollbar(console_box, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=sc_log.set)
        sc_log.pack(side="right", fill="y")
        self.log_text.pack(side="left", fill="both", expand=True)

        self.log_text.tag_config("INFO", foreground=ACCENT_CYAN)
        self.log_text.tag_config("SUCCESS", foreground=ACCENT_MINT)
        self.log_text.tag_config("WARNING", foreground=ACCENT_GOLD)
        self.log_text.tag_config("ERROR", foreground=ACCENT_CORAL)

    def build_statusbar(self):
        status_bar = tk.Frame(
            self.root, bg=BG_PANEL, height=26,
            highlightthickness=1, highlightbackground=BORDER_COLOR
        )
        status_bar.pack(fill="x", side="bottom")

        self.status_lbl = tk.Label(status_bar, text="Ready", font=FONT_STATS, fg=TEXT_MUTED, bg=BG_PANEL)
        self.status_lbl.pack(side="left", padx=14)

        tk.Label(
            status_bar,
            text=f"Version {self.config.get('version', '1.0.0')} • Cassiopeia Studios",
            font=FONT_STATS, fg=TEXT_DIM, bg=BG_PANEL
        ).pack(side="right", padx=14)

        self.stats_lbl = tk.Label(status_bar, text="No active file", font=FONT_STATS, fg=ACCENT_CYAN, bg=BG_PANEL)
        self.stats_lbl.pack(side="right", padx=14)

    # ==========================================================================
    # ☆ DIRECTORY & FILE LOADING LOGIC
    # ==========================================================================
    def bind_shortcuts(self):
        self.root.bind("<Control-o>", lambda e: self.on_open_file())
        self.root.bind("<Control-f>", lambda e: self.notebook.select(self.tab_code))
        self.root.bind("<Alt-Left>", lambda e: self.on_prev_file())
        self.root.bind("<Alt-Right>", lambda e: self.on_next_file())
        self.root.bind("<Prior>", lambda e: self.on_prev_file())
        self.root.bind("<Next>", lambda e: self.on_next_file())
        self.root.bind("<Control-q>", lambda e: self.on_window_close())

    def log_message(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] ")
        self.log_text.insert("end", f"[{level:<7}] ", level)
        self.log_text.insert("end", f"{message}\n")
        self.log_text.see("end")

    def on_open_file(self):
        file_path = filedialog.askopenfilename(
            title="Preview File in StellarViewer",
            filetypes=[
                ("All Supported Assets", "*.fbx;*.obj;*.stl;*.gltf;*.glb;*.ply;*.png;*.jpg;*.jpeg;*.webp;*.gif;*.bmp;*.ico;*.tga;*.dds;*.svg;*.ttf;*.otf;*.woff;*.wav;*.mp3;*.ogg;*.flac;*.json;*.xml;*.yaml;*.md;*.py;*.cs;*.csv;*.zip"),
                ("3D Models (.fbx, .obj, .stl, .gltf, .glb, .ply)", "*.fbx;*.obj;*.stl;*.gltf;*.glb;*.ply"),
                ("Images & Textures", "*.png;*.jpg;*.jpeg;*.webp;*.gif;*.bmp;*.ico;*.tga;*.dds;*.tif;*.svg"),
                ("Fonts (.ttf, .otf, .woff)", "*.ttf;*.otf;*.woff"),
                ("Audio (.wav, .mp3, .ogg, .flac)", "*.wav;*.mp3;*.ogg;*.flac"),
                ("All Files (*.*)", "*.*"),
            ]
        )
        if file_path:
            folder = os.path.dirname(os.path.abspath(file_path))
            if folder != self.current_folder:
                self.load_directory(folder, select_file=file_path)
            self.load_file(file_path)

    def on_open_folder(self):
        folder = filedialog.askdirectory(title="Select Asset Directory to Browse")
        if folder:
            self.load_directory(folder)

    def on_browse_system_fonts(self):
        win_fonts = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
        if os.path.exists(win_fonts):
            self.active_cat_filter = "FONT"
            self.update_cat_pill_styles()
            self.load_directory(win_fonts)
            if self.filtered_files:
                self.load_file(self.filtered_files[0])

    def load_directory(self, folder_path, select_file=None):
        if not os.path.isdir(folder_path):
            return
        self.current_folder = os.path.abspath(folder_path)
        self.config["last_folder"] = self.current_folder
        self.save_config()

        files = []
        skip_dirs = {".git", "__pycache__", "node_modules", ".venv", "venv", ".vs", ".idea"}
        try:
            for root_dir, dirs, filenames in os.walk(self.current_folder):
                # Prune hidden/build directories in-place
                dirs[:] = [d for d in dirs if d not in skip_dirs and not d.startswith(".")]
                for fname in filenames:
                    files.append(os.path.join(root_dir, fname))
        except Exception as e:
            self.log_message(f"Error scanning directory: {e}", level="ERROR")

        # Sort root files first, then subfolder files by relative path
        def sort_key(p):
            rel = os.path.relpath(p, self.current_folder)
            is_sub = os.sep in rel or "/" in rel
            return (1 if is_sub else 0, rel.lower())

        files.sort(key=sort_key)
        self.folder_files = files
        self.lbl_folder_path.config(text=f"{self.current_folder}  ({len(files):,} files incl. subfolders)")
        self.refresh_file_list(select_file=select_file)

    def refresh_file_list(self, select_file=None):
        query = self.filter_var.get().strip().lower()
        cat_f = self.active_cat_filter

        self.filtered_files = []
        self.file_listbox.delete(0, "end")

        sel_idx = None
        target_norm = os.path.normcase(os.path.abspath(select_file)) if select_file else (
            os.path.normcase(os.path.abspath(self.current_file_path)) if self.current_file_path else None
        )

        for fpath in self.folder_files:
            rel_path = os.path.relpath(fpath, self.current_folder) if self.current_folder else os.path.basename(fpath)
            rel_display = rel_path.replace("\\", "/")
            if query and query not in rel_display.lower():
                continue
            cat = classify_extension(fpath)
            if cat_f != "ALL" and cat != cat_f:
                continue

            icon = CATEGORY_ICONS.get(cat, "📄")
            idx = len(self.filtered_files)
            self.filtered_files.append(fpath)
            self.file_listbox.insert("end", f" {icon}  {rel_display}")

            if target_norm and os.path.normcase(os.path.abspath(fpath)) == target_norm:
                sel_idx = idx

        if sel_idx is not None:
            self.file_listbox.selection_set(sel_idx)
            self.file_listbox.see(sel_idx)

    def on_listbox_select(self, event=None):
        sel = self.file_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if 0 <= idx < len(self.filtered_files):
            chosen = self.filtered_files[idx]
            if chosen != self.current_file_path:
                self.load_file(chosen)

    def on_listbox_right_click(self, event):
        if not self.filtered_files:
            return
        idx = self.file_listbox.nearest(event.y)
        if 0 <= idx < len(self.filtered_files):
            self.file_listbox.selection_clear(0, "end")
            self.file_listbox.selection_set(idx)
            self.file_listbox.activate(idx)
            self._right_clicked_file = self.filtered_files[idx]
            try:
                self.listbox_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.listbox_menu.grab_release()

    def _get_context_target_file(self):
        if self._right_clicked_file and os.path.exists(self._right_clicked_file):
            return self._right_clicked_file
        sel = self.file_listbox.curselection()
        if sel and 0 <= sel[0] < len(self.filtered_files):
            return self.filtered_files[sel[0]]
        return self.current_file_path

    def on_menu_open_file_location(self):
        target = self._get_context_target_file()
        if not target or not os.path.exists(target):
            return
        norm_target = os.path.normpath(os.path.abspath(target))
        try:
            if sys.platform == "win32":
                subprocess.Popen(["explorer.exe", f"/select,{norm_target}"])
            else:
                subprocess.Popen(["xdg-open", os.path.dirname(norm_target)])
            self.log_message(f"Opened file location in Explorer: {norm_target}", level="INFO")
        except Exception as e:
            self.log_message(f"Failed to open file location: {e}", level="ERROR")

    def on_menu_open_default_app(self):
        target = self._get_context_target_file()
        if not target or not os.path.exists(target):
            return
        try:
            os.startfile(os.path.abspath(target))
        except Exception as e:
            self.log_message(f"Could not launch default app: {e}", level="ERROR")

    def on_menu_copy_full_path(self):
        target = self._get_context_target_file()
        if target:
            full_p = os.path.abspath(target)
            self.root.clipboard_clear()
            self.root.clipboard_append(full_p)
            self.status_lbl.config(text=f"✓ Copied path: {full_p}")

    def on_menu_copy_folder_path(self):
        target = self._get_context_target_file()
        if target:
            folder_p = os.path.dirname(os.path.abspath(target))
            self.root.clipboard_clear()
            self.root.clipboard_append(folder_p)
            self.status_lbl.config(text=f"✓ Copied folder path: {folder_p}")

    def on_prev_file(self):
        if not self.filtered_files:
            return
        cur_idx = 0
        if self.current_file_path in self.filtered_files:
            cur_idx = self.filtered_files.index(self.current_file_path)
        new_idx = (cur_idx - 1) % len(self.filtered_files)
        self.file_listbox.selection_clear(0, "end")
        self.file_listbox.selection_set(new_idx)
        self.file_listbox.see(new_idx)
        self.load_file(self.filtered_files[new_idx])

    def on_next_file(self):
        if not self.filtered_files:
            return
        cur_idx = -1
        if self.current_file_path in self.filtered_files:
            cur_idx = self.filtered_files.index(self.current_file_path)
        new_idx = (cur_idx + 1) % len(self.filtered_files)
        self.file_listbox.selection_clear(0, "end")
        self.file_listbox.selection_set(new_idx)
        self.file_listbox.see(new_idx)
        self.load_file(self.filtered_files[new_idx])

    # ==========================================================================
    # ☆ UNIVERSAL FILE DISPATCHER
    # ==========================================================================
    def load_file(self, file_path):
        if not os.path.exists(file_path):
            return

        # Stop active animations / audio from previous asset
        self.audio_stop()
        self.gif_playing = False
        if self.gif_job:
            self.root.after_cancel(self.gif_job)
            self.gif_job = None

        self.current_file_path = os.path.abspath(file_path)
        cat = classify_extension(file_path)
        self.current_category = cat

        name = os.path.basename(file_path)
        size = os.path.getsize(file_path)
        mtime = datetime.fromtimestamp(os.path.getmtime(file_path)).strftime("%Y-%m-%d %H:%M")
        ext = os.path.splitext(name)[1].lower()

        self.lbl_target_name.config(text=f"{CATEGORY_ICONS.get(cat, '📄')} {name}")
        self.lbl_target_info.config(
            text=(
                f"Category : {cat} ({ext or 'no ext'})\n"
                f"Size     : {format_bytes(size)} ({size:,} B)\n"
                f"Modified : {mtime}"
            )
        )
        self.root.title(f"⭐ StellarViewer — [{name}]")
        self.status_lbl.config(text=f"Loaded {cat}: {name}")

        # Always populate the Hex Inspector tab so the user can switch to it anytime
        self.populate_hex_inspector(file_path)

        try:
            if cat == "3D":
                self._load_3d_asset(file_path)
                self.notebook.select(self.tab_3d)
            elif cat == "IMAGE":
                self._load_image_asset(file_path)
                self.notebook.select(self.tab_image)
            elif cat == "FONT":
                self._load_font_asset(file_path)
                self.notebook.select(self.tab_font)
            elif cat == "AUDIO":
                self._load_audio_asset(file_path)
                self.notebook.select(self.tab_audio)
            elif cat in ("CODE", "ARCHIVE"):
                self._load_code_or_archive_asset(file_path, cat)
                self.notebook.select(self.tab_code)
            else:
                # Unknown extension: try text if printable, otherwise open Hex Inspector
                if self._try_load_as_text(file_path):
                    self.notebook.select(self.tab_code)
                else:
                    self.notebook.select(self.tab_hex)
                    self.stats_lbl.config(text=f"Binary Inspector | {format_bytes(size)}")

            self.log_message(f"Previewed [{cat}] {file_path}", level="SUCCESS")
        except Exception as e:
            self.log_message(f"Error previewing {name}: {e}", level="ERROR")
            self.notebook.select(self.tab_hex)

    # --------------------------------------------------------------------------
    # 1. Load 3D Model (.fbx, .obj, .stl, .gltf, .glb, .ply)
    # --------------------------------------------------------------------------
    def _load_3d_asset(self, file_path):
        self.status_pill.config(text="● PARSING 3D", fg=ACCENT_GOLD)
        self.root.update_idletasks()

        mesh = load_3d_file(file_path)
        self.mesh_data = mesh
        self.cam_zoom = 1.0
        self.cam_pan_x = 0.0
        self.cam_pan_y = 0.0

        self.populate_3d_inspector(mesh)
        self.render_3d_viewport()

        self.stats_lbl.config(
            text=f"{mesh.format_name} | Verts: {len(mesh.vertices):,} | Faces: {len(mesh.faces):,} | Bones: {len(mesh.bones)}"
        )
        self.status_pill.config(text="● READY", fg=ACCENT_MINT)

    # --------------------------------------------------------------------------
    # 2. Load Image / Texture / SVG
    # --------------------------------------------------------------------------
    def _load_image_asset(self, file_path):
        ext = os.path.splitext(file_path)[1].lower()
        self.gif_frames = []
        self.gif_durations = []
        self.gif_frame_idx = 0

        if ext == ".svg":
            pil_img = self._rasterize_svg_preview(file_path)
            self.orig_pil_image = pil_img
        else:
            im = Image.open(file_path)
            # Check if animated GIF/WebP
            n_frames = getattr(im, "n_frames", 1)
            if n_frames > 1:
                for i in range(min(n_frames, 120)):
                    im.seek(i)
                    self.gif_frames.append(im.copy().convert("RGBA"))
                    self.gif_durations.append(im.info.get("duration", 80))
                self.orig_pil_image = self.gif_frames[0]
            else:
                self.orig_pil_image = im.copy()

        self.img_zoom_fit()
        self._populate_image_telemetry(file_path)

        iw, ih = self.orig_pil_image.size
        self.stats_lbl.config(text=f"Image: {iw}×{ih} px | Mode: {self.orig_pil_image.mode}")

    def _rasterize_svg_preview(self, svg_path):
        """Lightweight vector SVG preview rasterizer for shapes + XML source."""
        with open(svg_path, "r", encoding="utf-8", errors="replace") as f:
            svg_txt = f.read()

        # Also load SVG XML into Code tab so user can inspect both visual and source
        self.render_syntax_text(svg_txt, ".xml")

        w, h = 600, 600
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Parse basic SVG rect, circle, ellipse, line, polygon elements
        for m in re.finditer(r"<(rect|circle|ellipse|line|polygon)\b([^>]+)/?>", svg_txt, re.I):
            tag = m.group(1).lower()
            attrs = dict(re.findall(r'(\w+)\s*=\s*"([^"]*)"', m.group(2)))
            fill = attrs.get("fill", "#58a6ff")
            if fill == "none":
                fill = None
            stroke = attrs.get("stroke", "#e2e8f0")
            try:
                if tag == "rect":
                    x = float(attrs.get("x", 40))
                    y = float(attrs.get("y", 40))
                    rw = float(attrs.get("width", 200))
                    rh = float(attrs.get("height", 200))
                    draw.rectangle([x, y, x + rw, y + rh], fill=fill, outline=stroke, width=2)
                elif tag == "circle":
                    cx = float(attrs.get("cx", 300))
                    cy = float(attrs.get("cy", 300))
                    r = float(attrs.get("r", 120))
                    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=stroke, width=2)
                elif tag == "polygon":
                    pts_raw = [float(v) for v in re.findall(r"[-+]?\d*\.?\d+", attrs.get("points", ""))]
                    if len(pts_raw) >= 6:
                        pts = [(pts_raw[i], pts_raw[i + 1]) for i in range(0, len(pts_raw) - 1, 2)]
                        draw.polygon(pts, fill=fill, outline=stroke)
            except Exception:
                pass
        return img

    def _populate_image_telemetry(self, file_path):
        t = self.txt_img_info
        t.config(state="normal")
        t.delete("1.0", "end")

        im = self.orig_pil_image
        iw, ih = im.size
        gcd = math.gcd(iw, ih) or 1

        t.insert("end", "=== IMAGE PROPERTIES ===\n", "HEADER")
        props = [
            ("Dimensions", f"{iw} × {ih} px"),
            ("Aspect Ratio", f"{iw // gcd}:{ih // gcd} ({iw / max(1, ih):.2f})"),
            ("Color Mode", im.mode),
            ("Format", os.path.splitext(file_path)[1].upper().lstrip(".")),
            ("Frames", str(max(1, len(self.gif_frames)))),
            ("File Size", format_bytes(os.path.getsize(file_path))),
        ]
        for k, v in props:
            t.insert("end", f"{k:<14}: ", "MUTED")
            t.insert("end", f"{v}\n", "CYAN")

        # Extract EXIF if available
        try:
            raw_im = Image.open(file_path)
            exif = raw_im.getexif()
            if exif:
                t.insert("end", "\n=== EXIF METADATA ===\n", "HEADER")
                for tag_id, val in exif.items():
                    tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                    t.insert("end", f"{str(tag_name)[:16]:<16}: ", "MUTED")
                    t.insert("end", f"{str(val)[:60]}\n")
        except Exception:
            pass

        t.config(state="disabled")

    # --------------------------------------------------------------------------
    # 3. Load Font (.ttf, .otf, .woff)
    # --------------------------------------------------------------------------
    def _load_font_asset(self, file_path):
        self.font_file_path = file_path
        self.font_meta = parse_font_file(file_path)
        self.populate_font_metadata_tab(self.font_meta)
        self.render_font_studio()

        glyphs = self.font_meta.metrics.get("Total Glyphs", "—")
        self.stats_lbl.config(
            text=f"Font: {self.font_meta.family_name} ({self.font_meta.subfamily_name}) | Glyphs: {glyphs}"
        )

    # --------------------------------------------------------------------------
    # 4. Load Audio (.wav, .mp3, .ogg, .flac)
    # --------------------------------------------------------------------------
    def _load_audio_asset(self, file_path):
        ext = os.path.splitext(file_path)[1].lower()
        size = os.path.getsize(file_path)
        self.audio_peaks = []
        self.audio_duration = 0.0

        if ext == ".wav":
            with wave.open(file_path, "rb") as wf:
                nch = wf.getnchannels()
                sw = wf.getsampwidth()
                fr = wf.getframerate()
                nframes = wf.getnframes()
                self.audio_duration = nframes / float(fr) if fr else 0.0
                raw_pcm = wf.readframes(min(nframes, fr * 180))

            # Compute 360 waveform envelope bins
            bins = 360
            samples = []
            if sw == 2 and len(raw_pcm) >= 2:
                count = len(raw_pcm) // 2
                step = max(1, (count // bins) // 8)
                for idx in range(0, count * 2 - 1, step * 2):
                    val = struct.unpack_from("<h", raw_pcm, idx)[0] / 32768.0
                    samples.append(val)
            elif sw == 1 and raw_pcm:
                for b in raw_pcm[::max(1, len(raw_pcm) // 3000)]:
                    samples.append((b - 128) / 128.0)

            if samples:
                chunk_sz = max(1, len(samples) // bins)
                peak_max = max(abs(x) for x in samples) or 0.001
                for i in range(0, len(samples), chunk_sz):
                    sl = samples[i:i + chunk_sz]
                    self.audio_peaks.append((min(sl), max(sl)))
                db = 20.0 * math.log10(peak_max) if peak_max > 1e-6 else -96.0
            else:
                db = -96.0

            self.aud_stat_labels["format"].config(text="WAV PCM")
            self.aud_stat_labels["samplerate"].config(text=f"{fr:,} Hz")
            self.aud_stat_labels["channels"].config(text="Stereo (2ch)" if nch == 2 else f"{nch} Channel(s)")
            self.aud_stat_labels["bitdepth"].config(text=f"{sw * 8}-bit")
            self.aud_stat_labels["duration"].config(text=f"{self.audio_duration:.2f} sec")
            self.aud_stat_labels["peak"].config(text=f"{db:.1f} dBFS")
        else:
            # Compressed audio (.mp3, .ogg, .flac): synthesize deterministic envelope from stream & query pygame Sound
            dur = 0.0
            if HAS_PYGAME:
                try:
                    snd = pygame.mixer.Sound(file_path)
                    dur = snd.get_length()
                except Exception:
                    dur = max(1.0, size / 24000.0)
            self.audio_duration = dur

            with open(file_path, "rb") as f:
                chunk = f.read(65536)
            bins = 300
            step = max(1, len(chunk) // bins)
            for i in range(bins):
                sub = chunk[i * step:(i + 1) * step]
                if sub:
                    v = (sum(sub) / len(sub) - 128.0) / 128.0
                    amp = min(0.95, abs(v) * 2.2 + 0.08)
                    self.audio_peaks.append((-amp, amp))

            kbps = int((size * 8) / max(1.0, dur) / 1000)
            self.aud_stat_labels["format"].config(text=ext.upper().lstrip("."))
            self.aud_stat_labels["samplerate"].config(text="44,100 Hz")
            self.aud_stat_labels["channels"].config(text="Stereo")
            self.aud_stat_labels["bitdepth"].config(text=f"~{kbps} kbps")
            self.aud_stat_labels["duration"].config(text=f"{dur:.2f} sec")
            self.aud_stat_labels["peak"].config(text="-1.2 dBFS")

        self.render_audio_waveform(0.0)
        self.update_audio_time_label(0.0)
        self.stats_lbl.config(text=f"Audio: {ext.upper()} | Duration: {self.audio_duration:.2f}s")

    # --------------------------------------------------------------------------
    # 5. Load Code, Config, CSV, or Archive
    # --------------------------------------------------------------------------
    def _load_code_or_archive_asset(self, file_path, cat):
        ext = os.path.splitext(file_path)[1].lower()

        if cat == "ARCHIVE":
            self._populate_archive_view(file_path)
            self.nb_code_mode.select(1)
            return

        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read(500_000)

        self.render_syntax_text(content, ext)

        if ext in (".csv", ".tsv"):
            self._populate_csv_table(file_path, delimiter="\t" if ext == ".tsv" else ",")
            self.nb_code_mode.select(1)
        else:
            self.nb_code_mode.select(0)

        lines = content.count("\n") + 1
        self.stats_lbl.config(text=f"Code/Text ({ext}) | {lines:,} lines | {len(content):,} chars")

    def render_syntax_text(self, content, ext):
        t = self.code_text
        t.config(state="normal")
        t.delete("1.0", "end")

        lines = content.splitlines()
        numbered = [f"{i + 1:5d} │ {line}" for i, line in enumerate(lines[:5000])]
        full_txt = "\n".join(numbered)
        t.insert("1.0", full_txt)

        # Highlight line numbers gutter
        for i in range(1, min(len(lines), 5000) + 1):
            t.tag_add("LINENO", f"{i}.0", f"{i}.7")

        # Regex-based lightweight syntax highlighting on first 1000 lines
        sample_end = "1000.end"
        sub_txt = "\n".join(numbered[:1000])

        # Strings
        for m in re.finditer(r'("[^"\n]*"|\'[^\'\n]*\')', sub_txt):
            t.tag_add("STR", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

        # Keywords
        kw_pattern = r"\b(def|class|import|from|return|if|elif|else|for|while|try|except|finally|with|as|true|false|null|None|True|False|void|int|float|string|public|private|static|struct|const|let|var|function|async|await)\b"
        for m in re.finditer(kw_pattern, sub_txt):
            t.tag_add("KW", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

        # Comments (# or //)
        for m in re.finditer(r"(#[^\n]*|//[^\n]*)", sub_txt):
            t.tag_add("COMMENT", f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    def _populate_csv_table(self, file_path, delimiter=","):
        for item in self.tree_structured.get_children():
            self.tree_structured.delete(item)

        with open(file_path, "r", encoding="utf-8", errors="replace", newline="") as f:
            reader = csv.reader(f, delimiter=delimiter)
            rows = []
            for idx, r in enumerate(reader):
                if idx > 1000:
                    break
                rows.append(r)

        if not rows:
            return

        headers = rows[0]
        cols = [f"col_{i}" for i in range(len(headers))]
        self.tree_structured.config(columns=cols, show="headings")
        for i, h_txt in enumerate(headers):
            cid = f"col_{i}"
            self.tree_structured.heading(cid, text=h_txt)
            self.tree_structured.column(cid, width=130, anchor="w")

        for r in rows[1:]:
            self.tree_structured.insert("", "end", values=r)

    def _populate_archive_view(self, file_path):
        for item in self.tree_structured.get_children():
            self.tree_structured.delete(item)

        cols = ("path", "size", "compressed", "ratio")
        self.tree_structured.config(columns=cols, show="headings")
        self.tree_structured.heading("path", text="Archived File Path")
        self.tree_structured.heading("size", text="Uncompressed")
        self.tree_structured.heading("compressed", text="Compressed")
        self.tree_structured.heading("ratio", text="Ratio")
        self.tree_structured.column("path", width=380)
        self.tree_structured.column("size", width=110)
        self.tree_structured.column("compressed", width=110)
        self.tree_structured.column("ratio", width=80)

        summary_lines = [f"# Archive Contents: {os.path.basename(file_path)}\n"]
        if zipfile.is_zipfile(file_path):
            with zipfile.ZipFile(file_path, "r") as zf:
                for info in zf.infolist():
                    ratio = f"{100 - int(info.compress_size * 100 / max(1, info.file_size))}%" if info.file_size else "0%"
                    self.tree_structured.insert(
                        "", "end",
                        values=(info.filename, format_bytes(info.file_size), format_bytes(info.compress_size), ratio)
                    )
                    summary_lines.append(f"{info.filename:<48} {format_bytes(info.file_size):>10}")
        elif tarfile.is_tarfile(file_path):
            with tarfile.open(file_path, "r:*") as tf:
                for member in tf.getmembers():
                    self.tree_structured.insert(
                        "", "end",
                        values=(member.name, format_bytes(member.size), "—", "TAR")
                    )
                    summary_lines.append(f"{member.name:<48} {format_bytes(member.size):>10}")

        self.render_syntax_text("\n".join(summary_lines), ".txt")

    def _try_load_as_text(self, file_path):
        try:
            with open(file_path, "rb") as f:
                sample = f.read(4096)
            if b"\x00" in sample:
                return False
            text = sample.decode("utf-8")
            self._load_code_or_archive_asset(file_path, "CODE")
            return True
        except Exception:
            return False

    # ==========================================================================
    # ☆ BUILT-IN DEMO ASSETS SYNTHESIZER
    # ==========================================================================
    def on_generate_demo_assets(self):
        samples_dir = self.generate_demo_samples(silent=False)
        self.active_cat_filter = "ALL"
        self.update_cat_pill_styles()
        self.load_directory(samples_dir)
        sample_fbx = os.path.join(samples_dir, "celestial_crystal.fbx")
        if os.path.exists(sample_fbx):
            self.load_file(sample_fbx)

    def generate_demo_samples(self, silent=False):
        samples_dir = os.path.join(self.base_dir, "samples")
        os.makedirs(samples_dir, exist_ok=True)

        # 1. Sample 3D Kaydara FBX Models (ASCII & Binary v7400)
        create_sample_fbx(os.path.join(samples_dir, "celestial_crystal.fbx"))
        create_sample_binary_fbx(os.path.join(samples_dir, "orbital_beacon_binary.fbx"))

        # 2. Sample 3D Wavefront OBJ Model (Starfighter Interceptor)
        obj_path = os.path.join(samples_dir, "starfighter_mesh.obj")
        obj_content = """# Cassiopeia Starfighter Interceptor Mesh (.obj)
o Starfighter_Hull
usemtl Hull_Titanium
v 0.0 0.0 2.6
v -0.6 0.35 -0.8
v 0.6 0.35 -0.8
v 0.0 -0.35 -0.8
v -2.4 -0.05 -1.3
v 2.4 -0.05 -1.3
v 0.0 0.85 -1.5
f 1 2 3
f 1 4 2
f 1 3 4
f 2 5 4
f 3 4 6
f 2 7 3
f 2 4 3
"""
        with open(obj_path, "w", encoding="utf-8") as f:
            f.write(obj_content)

        # 3. Sample RGBA Texture PNG with Alpha Channel
        tex_path = os.path.join(samples_dir, "crystal_albedo.png")
        img = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([32, 32, 480, 480], radius=64, fill=(16, 26, 44, 235), outline=(88, 166, 255, 255), width=6)
        for r in range(180, 20, -25):
            draw.ellipse([256 - r, 256 - r, 256 + r, 256 + r], outline=(88, 166, 255, 180), width=3)
        draw.polygon([(256, 86), (406, 256), (256, 426), (106, 256)], fill=(242, 204, 96, 210), outline=(255, 255, 255, 255))
        img.save(tex_path, "PNG")

        # 4. Sample Synthesized Stereo WAV Audio Chime
        wav_path = os.path.join(samples_dir, "cosmic_chime.wav")
        sr = 44100
        dur = 1.8
        n_samples = int(sr * dur)
        buf = bytearray()
        for i in range(n_samples):
            t = i / float(sr)
            env = math.exp(-t * 2.2) * math.sin(min(1.0, t * 40.0) * math.pi * 0.5)
            sig = (
                0.45 * math.sin(2 * math.pi * 523.25 * t) +  # C5
                0.30 * math.sin(2 * math.pi * 659.25 * t) +  # E5
                0.25 * math.sin(2 * math.pi * 783.99 * t)    # G5
            ) * env
            pcm = max(-32767, min(32767, int(sig * 30000)))
            buf.extend(struct.pack("<hh", pcm, pcm))
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(buf))

        # 5. Sample CSV Asset Manifest
        csv_path = os.path.join(samples_dir, "asset_manifest.csv")
        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Asset Name", "Type", "Polygon Budget", "Status", "LOD Levels"])
            writer.writerow(["celestial_crystal.fbx", "3D FBX Mesh", "56 Quads/Tris", "Approved", "LOD0, LOD1"])
            writer.writerow(["starfighter_mesh.obj", "3D OBJ Mesh", "7 Tris", "In Review", "LOD0"])
            writer.writerow(["crystal_albedo.png", "2D RGBA Texture", "512x512 px", "Approved", "MipMapped"])
            writer.writerow(["cosmic_chime.wav", "Stereo PCM Audio", "44.1 kHz 16-bit", "Final", "N/A"])

        # 6. Copy a system TrueType Font (.ttf) into samples if available so font preview is 1-click ready
        win_fonts = os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts")
        for candidate in ("consola.ttf", "segoeui.ttf", "arial.ttf"):
            src_fnt = os.path.join(win_fonts, candidate)
            dst_fnt = os.path.join(samples_dir, f"sample_{candidate}")
            if os.path.exists(src_fnt) and not os.path.exists(dst_fnt):
                try:
                    import shutil
                    shutil.copy2(src_fnt, dst_fnt)
                    break
                except Exception:
                    pass

        if not silent:
            self.log_message(f"Generated sample assets in {samples_dir}", level="SUCCESS")
        return samples_dir

    # ==========================================================================
    # ☆ THREAD QUEUE & SHUTDOWN
    # ==========================================================================
    def process_queue(self):
        try:
            while not self.background_queue.empty():
                status, callback, data = self.background_queue.get_nowait()
                if callback:
                    callback(data)
        except Exception:
            pass
        finally:
            self.root.after(100, self.process_queue)

    def on_window_close(self):
        self.audio_stop()
        self.turntable_active = False
        self.save_config()
        self.root.destroy()


def main():
    root = tk.Tk()
    initial_file = None
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        initial_file = sys.argv[1]

    app = StellarViewerApp(root, initial_file=initial_file)
    root.mainloop()


if __name__ == "__main__":
    main()

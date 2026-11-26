# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: app.py
# ☆ Description: Custom Resolution Adapter - Advanced Windows Display Mode Manager & Timing Synthesizer
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import sys
import os
import json
import time
import queue
import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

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

# Import custom core modules
from display_api import DisplayManager, MonitorInfo, DisplayModeInfo
from timing_calc import (
    calculate_cvt_rb,
    calculate_cvt_standard,
    analyze_aspect_ratio,
    encode_dtd,
    format_hex_pretty,
    generate_edid_override_reg,
    DisplayTimings,
)
from presets import PresetManager
from safety_dialog import ResolutionSafetyModal


# ==============================================================================
# ☆ COSMIC COLOR PALETTE & THEME CONSTANTS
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

FONT_HEADER = ("Segoe UI", 12, "bold")
FONT_SUBHEADER = ("Segoe UI", 10, "bold")
FONT_UI = ("Segoe UI", 9)
FONT_UI_BOLD = ("Segoe UI", 9, "bold")
FONT_CODE = ("Consolas", 10)
FONT_STATS = ("Consolas", 9)


class CustomResolutionAdapterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("⭐ Custom Resolution Adapter - [Windows Display Studio]")
        self.root.geometry("1160x780")
        self.root.minsize(920, 620)
        self.root.configure(bg=BG_MAIN)

        # Asset & Path Resolution
        self.app_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        self.base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        self.config_path = os.path.join(self.base_dir, "config.json")

        # Load Configuration & Presets
        self.config = self.load_config()
        self.preset_manager = PresetManager(self.config.get("user_presets", []))

        # Runtime State
        self.monitors: list[MonitorInfo] = []
        self.selected_monitor: MonitorInfo | None = None
        self.original_mode: DisplayModeInfo | None = None
        self.background_queue = queue.Queue()
        self.updating_aspect_lock = False

        # Set Window Icon
        self.set_app_icon()

        # Build UI & Styling
        self.setup_styles()
        self.build_ui()

        # Keyboard Bindings & Protocol
        self.bind_shortcuts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)

        # Periodic Queue Checker
        self.root.after(100, self.process_queue)

        # Initial Display Scan
        self.refresh_display_devices()

    # ==========================================================================
    # ☆ ASSET & CONFIG MANAGEMENT
    # ==========================================================================
    def set_app_icon(self):
        icon_path = os.path.join(self.app_dir, "assets", "app_icon.ico")
        if os.path.exists(icon_path):
            try:
                self.root.iconbitmap(icon_path)
            except Exception:
                pass

    def load_config(self) -> dict:
        default_cfg = {
            "window": {"width": 1160, "height": 780},
            "preferences": {
                "safety_timeout_seconds": 15,
                "confirm_permanent_apply": True,
                "default_timing_standard": "CVT-RB",
                "lock_aspect_ratio": False,
            },
            "last_custom_mode": {
                "width": 1440,
                "height": 1080,
                "refresh_rate": 144,
                "bits_per_pel": 32,
                "standard": "CVT-RB",
            },
            "user_presets": [],
        }
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                    default_cfg.update(cfg)
            except Exception:
                pass
        return default_cfg

    def save_config(self):
        self.config["user_presets"] = self.preset_manager.user_presets
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            self.log(f"Failed to persist configuration: {e}", level="warn")

    # ==========================================================================
    # ☆ THEME & TTK STYLES
    # ==========================================================================
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(".", background=BG_MAIN, foreground=TEXT_PRIMARY, font=FONT_UI)

        # Notebook tabs
        style.configure(
            "TNotebook",
            background=BG_MAIN,
            borderwidth=0,
            tabmargins=[10, 6, 10, 0],
        )
        style.configure(
            "TNotebook.Tab",
            background=BG_PANEL,
            foreground=TEXT_MUTED,
            font=FONT_SUBHEADER,
            padding=[16, 7],
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", BG_SURFACE), ("active", BG_ACTIVE)],
            foreground=[("selected", ACCENT_CYAN), ("active", TEXT_PRIMARY)],
        )

        # Combobox
        style.configure(
            "TCombobox",
            fieldbackground=BG_SURFACE,
            background=BG_PANEL,
            foreground=TEXT_PRIMARY,
            arrowcolor=ACCENT_CYAN,
            borderwidth=1,
            relief="flat",
        )
        style.map("TCombobox", fieldbackground=[("readonly", BG_SURFACE)])

        # Treeview
        style.configure(
            "Treeview",
            background=BG_PANEL,
            foreground=TEXT_PRIMARY,
            fieldbackground=BG_PANEL,
            rowheight=26,
            font=FONT_UI,
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=BG_SURFACE,
            foreground=ACCENT_CYAN,
            font=FONT_UI_BOLD,
            relief="flat",
            borderwidth=1,
        )
        style.map(
            "Treeview",
            background=[("selected", BG_ACTIVE)],
            foreground=[("selected", ACCENT_GOLD)],
        )

        # Scrollbar
        style.configure(
            "Vertical.TScrollbar",
            background=BG_SURFACE,
            troughcolor=BG_MAIN,
            arrowcolor=TEXT_MUTED,
            relief="flat",
            borderwidth=0,
        )

    # ==========================================================================
    # ☆ MAIN UI LAYOUT
    # ==========================================================================
    def build_ui(self):
        # 1. Header Bar
        self.build_header()

        # 2. Main Tabbed Notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=(6, 4))

        # Tab 1: Resolution Studio
        self.tab_studio = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_studio, text=" 🖥️ Resolution Studio ")
        self.build_studio_tab()

        # Tab 2: Timing Synthesizer
        self.tab_timing = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_timing, text=" ⏱️ Timing Synthesizer ")
        self.build_timing_tab()

        # Tab 3: EDID & Driver Overrides
        self.tab_edid = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_edid, text=" 🛠️ EDID & Driver Overrides ")
        self.build_edid_tab()

        # Tab 4: Mode Explorer & Presets
        self.tab_modes = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_modes, text=" 📚 Mode Explorer & Presets ")
        self.build_modes_tab()

        # 3. Footer & Activity Log Console
        self.build_footer()

    # ──────────────────────────────────────────────────────────────────────────
    # ☆ HEADER COMPONENT
    # ──────────────────────────────────────────────────────────────────────────
    def build_header(self):
        hdr = tk.Frame(self.root, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        hdr.pack(fill="x", padx=12, pady=(10, 4))

        # Left: App Brand & Icon
        brand_box = tk.Frame(hdr, bg=BG_PANEL)
        brand_box.pack(side="left", padx=12, pady=8)

        lbl_logo = tk.Label(brand_box, text="⭐", font=("Segoe UI", 20), bg=BG_PANEL, fg=ACCENT_GOLD)
        lbl_logo.pack(side="left", padx=(0, 8))

        text_box = tk.Frame(brand_box, bg=BG_PANEL)
        text_box.pack(side="left")

        lbl_title = tk.Label(text_box, text="Custom Resolution Adapter", font=FONT_HEADER, bg=BG_PANEL, fg=TEXT_PRIMARY)
        lbl_title.pack(anchor="w")

        lbl_sub = tk.Label(
            text_box,
            text="Advanced Windows Display Mode Manager & Timing Synthesizer",
            font=("Segoe UI", 8),
            bg=BG_PANEL,
            fg=TEXT_MUTED,
        )
        lbl_sub.pack(anchor="w")

        # Right: Display Device Selector & Quick Actions
        actions_box = tk.Frame(hdr, bg=BG_PANEL)
        actions_box.pack(side="right", padx=12, pady=8)

        lbl_dev = tk.Label(actions_box, text="Active Display:", font=FONT_UI_BOLD, bg=BG_PANEL, fg=ACCENT_CYAN)
        lbl_dev.pack(side="left", padx=(0, 6))

        self.combo_displays = ttk.Combobox(actions_box, width=44, state="readonly")
        self.combo_displays.pack(side="left", padx=(0, 8))
        self.combo_displays.bind("<<ComboboxSelected>>", self.on_display_selected)

        btn_rescan = tk.Button(
            actions_box,
            text="🔄 Rescan",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            activebackground=BG_ACTIVE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
            command=self.refresh_display_devices,
        )
        btn_rescan.pack(side="left", padx=4)

        btn_restart = tk.Button(
            actions_box,
            text="⚡ Restart Driver",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=ACCENT_GOLD,
            activebackground=BG_ACTIVE,
            activeforeground=ACCENT_GOLD,
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
            command=self.prompt_restart_driver,
        )
        btn_restart.pack(side="left", padx=4)

        btn_win_settings = tk.Button(
            actions_box,
            text="⚙️ Windows Display Settings",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=ACCENT_CYAN,
            activebackground=BG_ACTIVE,
            activeforeground=ACCENT_CYAN,
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
            command=self.open_windows_display_settings,
        )
        btn_win_settings.pack(side="left", padx=4)

        btn_reset = tk.Button(
            actions_box,
            text="↩ Native Reset",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=ACCENT_CORAL,
            activebackground=BG_ACTIVE,
            activeforeground=ACCENT_CORAL,
            relief="flat",
            padx=10,
            pady=3,
            cursor="hand2",
            command=self.reset_to_native,
        )
        btn_reset.pack(side="left", padx=(4, 0))

    # ──────────────────────────────────────────────────────────────────────────
    # ☆ TAB 1: RESOLUTION STUDIO
    # ──────────────────────────────────────────────────────────────────────────
    def build_studio_tab(self):
        container = tk.Frame(self.tab_studio, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=4, pady=6)

        # Left Column: Custom Mode Creator (Inputs & Controls)
        left_col = tk.Frame(container, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 6))

        # Right Column: Visual Preview & Monitor Hardware Inspector
        right_col = tk.Frame(container, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        right_col.pack(side="right", fill="both", expand=True, padx=(6, 0))

        # ── Left Column Contents ──────────────────────────────────────
        lbl_c_hdr = tk.Label(
            left_col,
            text="⚙️ Custom Display Mode Creator",
            font=FONT_HEADER,
            bg=BG_PANEL,
            fg=ACCENT_CYAN,
        )
        lbl_c_hdr.pack(anchor="w", padx=16, pady=(14, 8))

        form_frame = tk.Frame(left_col, bg=BG_PANEL)
        form_frame.pack(fill="x", padx=16, pady=4)

        # Width Input + Quick Chips
        f_w = tk.Frame(form_frame, bg=BG_PANEL)
        f_w.pack(fill="x", pady=4)
        tk.Label(f_w, text="Width (Horizontal Pixels):", width=22, anchor="w", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_PRIMARY).pack(side="left")
        self.var_width = tk.IntVar(value=1440)
        self.entry_width = tk.Entry(f_w, textvariable=self.var_width, font=FONT_CODE, width=8, bg=BG_SURFACE, fg=ACCENT_GOLD, insertbackground=TEXT_PRIMARY, relief="flat")
        self.entry_width.pack(side="left", padx=(0, 8))
        self.var_width.trace_add("write", self.on_dimension_change)

        # Quick chips for width
        for w_chip in [1920, 1440, 1280, 2560, 3840]:
            btn = tk.Button(f_w, text=str(w_chip), font=("Segoe UI", 7), bg=BG_SURFACE, fg=TEXT_MUTED, relief="flat", padx=4, pady=1, cursor="hand2", command=lambda v=w_chip: self.set_width(v))
            btn.pack(side="left", padx=2)

        # Height Input + Quick Chips
        f_h = tk.Frame(form_frame, bg=BG_PANEL)
        f_h.pack(fill="x", pady=4)
        tk.Label(f_h, text="Height (Vertical Pixels):", width=22, anchor="w", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_PRIMARY).pack(side="left")
        self.var_height = tk.IntVar(value=1080)
        self.entry_height = tk.Entry(f_h, textvariable=self.var_height, font=FONT_CODE, width=8, bg=BG_SURFACE, fg=ACCENT_GOLD, insertbackground=TEXT_PRIMARY, relief="flat")
        self.entry_height.pack(side="left", padx=(0, 8))
        self.var_height.trace_add("write", self.on_dimension_change)

        # Quick chips for height
        for h_chip in [1080, 960, 1440, 810, 2160]:
            btn = tk.Button(f_h, text=str(h_chip), font=("Segoe UI", 7), bg=BG_SURFACE, fg=TEXT_MUTED, relief="flat", padx=4, pady=1, cursor="hand2", command=lambda v=h_chip: self.set_height(v))
            btn.pack(side="left", padx=2)

        # Refresh Rate Input
        f_r = tk.Frame(form_frame, bg=BG_PANEL)
        f_r.pack(fill="x", pady=4)
        tk.Label(f_r, text="Refresh Rate (Hz):", width=22, anchor="w", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_PRIMARY).pack(side="left")
        self.var_refresh = tk.IntVar(value=144)
        self.entry_refresh = tk.Entry(f_r, textvariable=self.var_refresh, font=FONT_CODE, width=8, bg=BG_SURFACE, fg=ACCENT_GOLD, insertbackground=TEXT_PRIMARY, relief="flat")
        self.entry_refresh.pack(side="left", padx=(0, 8))
        self.var_refresh.trace_add("write", lambda *args: self.update_timing_and_aspect())

        # Quick chips for Hz
        for hz_chip in [60, 120, 144, 165, 240, 360]:
            btn = tk.Button(f_r, text=f"{hz_chip}Hz", font=("Segoe UI", 7), bg=BG_SURFACE, fg=TEXT_MUTED, relief="flat", padx=4, pady=1, cursor="hand2", command=lambda v=hz_chip: self.var_refresh.set(v))
            btn.pack(side="left", padx=2)

        # Color Depth & Orientation
        f_opts = tk.Frame(form_frame, bg=BG_PANEL)
        f_opts.pack(fill="x", pady=6)
        tk.Label(f_opts, text="Color Depth:", width=12, anchor="w", font=FONT_UI, bg=BG_PANEL, fg=TEXT_MUTED).pack(side="left")
        self.var_bpp = tk.StringVar(value="32-bit (True Color)")
        cb_bpp = ttk.Combobox(f_opts, textvariable=self.var_bpp, values=["32-bit (True Color)", "24-bit", "16-bit (High Color)"], width=18, state="readonly")
        cb_bpp.pack(side="left", padx=(0, 16))

        tk.Label(f_opts, text="Orientation:", width=11, anchor="w", font=FONT_UI, bg=BG_PANEL, fg=TEXT_MUTED).pack(side="left")
        self.var_orient = tk.StringVar(value="Landscape (0°)")
        cb_orient = ttk.Combobox(f_opts, textvariable=self.var_orient, values=["Landscape (0°)", "Portrait (90°)", "Inverted (180°)", "Portrait Inv (270°)"], width=16, state="readonly")
        cb_orient.pack(side="left")

        # Aspect Ratio & Scaling Tools Card
        aspect_card = tk.Frame(left_col, bg=BG_SURFACE, highlightbackground=BORDER_COLOR, highlightthickness=1)
        aspect_card.pack(fill="x", padx=16, pady=10)

        f_asp_top = tk.Frame(aspect_card, bg=BG_SURFACE)
        f_asp_top.pack(fill="x", padx=12, pady=(10, 4))

        self.lbl_aspect_badge = tk.Label(
            f_asp_top,
            text="Aspect Ratio: 4:3 — Competitive Stretched",
            font=FONT_SUBHEADER,
            bg=BG_SURFACE,
            fg=ACCENT_CYAN,
        )
        self.lbl_aspect_badge.pack(side="left")

        self.var_lock_aspect = tk.BooleanVar(value=False)
        chk_lock = tk.Checkbutton(
            f_asp_top,
            text="🔒 Lock Ratio",
            variable=self.var_lock_aspect,
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=ACCENT_GOLD,
            selectcolor=BG_PANEL,
            activebackground=BG_SURFACE,
            activeforeground=ACCENT_GOLD,
            cursor="hand2",
        )
        chk_lock.pack(side="right")

        self.lbl_aspect_details = tk.Label(
            aspect_card,
            text="Decimal Ratio: 1.333 | Pixels: 1.56 MP | Estimated CVT-RB Clock: 251.8 MHz",
            font=FONT_STATS,
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
        )
        self.lbl_aspect_details.pack(anchor="w", padx=12, pady=(0, 10))

        # Quick Scale Multipliers
        f_scale = tk.Frame(aspect_card, bg=BG_SURFACE)
        f_scale.pack(fill="x", padx=12, pady=(0, 10))
        tk.Label(f_scale, text="Quick Adjust:", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_MUTED).pack(side="left", padx=(0, 8))

        btn_m10 = tk.Button(f_scale, text="Scale -10%", font=("Segoe UI", 8), bg=BG_PANEL, fg=TEXT_PRIMARY, relief="flat", padx=6, pady=2, cursor="hand2", command=lambda: self.scale_resolution(0.9))
        btn_m10.pack(side="left", padx=2)
        btn_p10 = tk.Button(f_scale, text="Scale +10%", font=("Segoe UI", 8), bg=BG_PANEL, fg=TEXT_PRIMARY, relief="flat", padx=6, pady=2, cursor="hand2", command=lambda: self.scale_resolution(1.1))
        btn_p10.pack(side="left", padx=2)
        btn_match_w = tk.Button(f_scale, text="Match Native Width", font=("Segoe UI", 8), bg=BG_PANEL, fg=TEXT_PRIMARY, relief="flat", padx=6, pady=2, cursor="hand2", command=self.match_native_width)
        btn_match_w.pack(side="left", padx=2)
        btn_match_h = tk.Button(f_scale, text="Match Native Height", font=("Segoe UI", 8), bg=BG_PANEL, fg=TEXT_PRIMARY, relief="flat", padx=6, pady=2, cursor="hand2", command=self.match_native_height)
        btn_match_h.pack(side="left", padx=2)

        # Action Buttons
        btn_panel = tk.Frame(left_col, bg=BG_PANEL)
        btn_panel.pack(fill="x", padx=16, pady=12)

        btn_test = tk.Button(
            btn_panel,
            text="⚡ Test Mode (Safe 15s Revert)",
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_GOLD,
            fg="#0d1117",
            activebackground="#ffe082",
            activeforeground="#0d1117",
            relief="flat",
            padx=14,
            pady=8,
            cursor="hand2",
            command=self.test_custom_mode,
        )
        btn_test.pack(fill="x", pady=3)

        f_apply_row = tk.Frame(btn_panel, bg=BG_PANEL)
        f_apply_row.pack(fill="x", pady=3)

        btn_apply_session = tk.Button(
            f_apply_row,
            text="▶ Apply for Session",
            font=FONT_UI_BOLD,
            bg=ACCENT_CYAN,
            fg="#0d1117",
            activebackground="#90caf9",
            activeforeground="#0d1117",
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self.apply_mode_session,
        )
        btn_apply_session.pack(side="left", expand=True, fill="x", padx=(0, 4))

        btn_apply_perm = tk.Button(
            f_apply_row,
            text="💾 Save Permanent (Boot)",
            font=FONT_UI_BOLD,
            bg=ACCENT_MINT,
            fg="#0d1117",
            activebackground="#a5d6a7",
            activeforeground="#0d1117",
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self.apply_mode_permanent,
        )
        btn_apply_perm.pack(side="right", expand=True, fill="x", padx=(4, 0))

        btn_save_preset = tk.Button(
            btn_panel,
            text="⭐ Save as Custom Preset...",
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            activebackground=BG_ACTIVE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            pady=5,
            cursor="hand2",
            command=self.prompt_save_preset,
        )
        btn_save_preset.pack(fill="x", pady=3)

        # ── Right Column Contents (Visual Preview & Hardware Details) ─
        lbl_r_hdr = tk.Label(
            right_col,
            text="🔍 Active Display & Hardware Inspector",
            font=FONT_HEADER,
            bg=BG_PANEL,
            fg=ACCENT_CYAN,
        )
        lbl_r_hdr.pack(anchor="w", padx=16, pady=(14, 8))

        # Visual Aspect Ratio Simulation Canvas
        preview_box = tk.Frame(right_col, bg=BG_SURFACE, highlightbackground=BORDER_COLOR, highlightthickness=1)
        preview_box.pack(fill="x", padx=16, pady=4)

        tk.Label(preview_box, text="Display Framing Preview (Native vs Custom Aspect):", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=TEXT_MUTED).pack(anchor="w", padx=10, pady=(6, 2))

        self.canvas_preview = tk.Canvas(preview_box, height=130, bg="#0a0d12", highlightthickness=0)
        self.canvas_preview.pack(fill="x", padx=10, pady=(0, 8))
        self.canvas_preview.bind("<Configure>", lambda e: self.draw_display_preview())

        # Hardware & Driver Status Details
        self.txt_hw_details = tk.Text(
            right_col,
            font=FONT_STATS,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            relief="flat",
            padx=10,
            pady=8,
            wrap="word",
        )
        self.txt_hw_details.pack(fill="both", expand=True, padx=16, pady=10)
        self.txt_hw_details.config(state="disabled")

    # ──────────────────────────────────────────────────────────────────────────
    # ☆ TAB 2: TIMING SYNTHESIZER
    # ──────────────────────────────────────────────────────────────────────────
    def build_timing_tab(self):
        container = tk.Frame(self.tab_timing, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=4, pady=6)

        card = tk.Frame(container, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        card.pack(fill="both", expand=True)

        lbl_t_hdr = tk.Label(
            card,
            text="⏱️ VESA Timing Calculation Engine & DTD Hex Synthesizer",
            font=FONT_HEADER,
            bg=BG_PANEL,
            fg=ACCENT_CYAN,
        )
        lbl_t_hdr.pack(anchor="w", padx=16, pady=(14, 8))

        # Controls & Standard Selector
        f_top = tk.Frame(card, bg=BG_PANEL)
        f_top.pack(fill="x", padx=16, pady=4)

        tk.Label(f_top, text="Timing Standard:", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_PRIMARY).pack(side="left", padx=(0, 10))
        self.var_timing_std = tk.StringVar(value="CVT-RB")
        rb_cvtrb = tk.Radiobutton(
            f_top,
            text="CVT-RB (Reduced Blanking - Recommended for High Refresh LCD/OLED)",
            variable=self.var_timing_std,
            value="CVT-RB",
            font=FONT_UI,
            bg=BG_PANEL,
            fg=ACCENT_GOLD,
            selectcolor=BG_MAIN,
            activebackground=BG_PANEL,
            activeforeground=ACCENT_GOLD,
            command=self.update_timing_and_aspect,
        )
        rb_cvtrb.pack(side="left", padx=(0, 14))

        rb_cvtstd = tk.Radiobutton(
            f_top,
            text="CVT Standard (CRT / Legacy)",
            variable=self.var_timing_std,
            value="CVT-Standard",
            font=FONT_UI,
            bg=BG_PANEL,
            fg=TEXT_MUTED,
            selectcolor=BG_MAIN,
            activebackground=BG_PANEL,
            activeforeground=TEXT_PRIMARY,
            command=self.update_timing_and_aspect,
        )
        rb_cvtstd.pack(side="left")

        # Two-column timing grid
        grid_frame = tk.Frame(card, bg=BG_SURFACE, highlightbackground=BORDER_COLOR, highlightthickness=1)
        grid_frame.pack(fill="x", padx=16, pady=10)

        # Col 1: Horizontal Timings
        f_h_timings = tk.Frame(grid_frame, bg=BG_SURFACE)
        f_h_timings.pack(side="left", expand=True, fill="both", padx=14, pady=12)
        tk.Label(f_h_timings, text="HORIZONTAL TIMINGS (PIXELS)", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN).pack(anchor="w", pady=(0, 6))

        self.lbl_h_active = tk.Label(f_h_timings, text="Active: 1440 px", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_h_active.pack(anchor="w")
        self.lbl_h_fp = tk.Label(f_h_timings, text="Front Porch: 48 px", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_h_fp.pack(anchor="w")
        self.lbl_h_sync = tk.Label(f_h_timings, text="Sync Pulse Width: 32 px", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_h_sync.pack(anchor="w")
        self.lbl_h_bp = tk.Label(f_h_timings, text="Back Porch: 80 px", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_h_bp.pack(anchor="w")
        self.lbl_h_blank = tk.Label(f_h_timings, text="Total Blanking: 160 px", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED)
        self.lbl_h_blank.pack(anchor="w")
        self.lbl_h_total = tk.Label(f_h_timings, text="Total: 1600 px", font=FONT_STATS, bg=BG_SURFACE, fg=ACCENT_GOLD)
        self.lbl_h_total.pack(anchor="w")
        self.lbl_h_pol = tk.Label(f_h_timings, text="Sync Polarity: + (Positive)", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED)
        self.lbl_h_pol.pack(anchor="w")

        # Col 2: Vertical Timings
        f_v_timings = tk.Frame(grid_frame, bg=BG_SURFACE)
        f_v_timings.pack(side="left", expand=True, fill="both", padx=14, pady=12)
        tk.Label(f_v_timings, text="VERTICAL TIMINGS (LINES)", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN).pack(anchor="w", pady=(0, 6))

        self.lbl_v_active = tk.Label(f_v_timings, text="Active: 1080 lines", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_v_active.pack(anchor="w")
        self.lbl_v_fp = tk.Label(f_v_timings, text="Front Porch: 3 lines", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_v_fp.pack(anchor="w")
        self.lbl_v_sync = tk.Label(f_v_timings, text="Sync Pulse Width: 4 lines", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_v_sync.pack(anchor="w")
        self.lbl_v_bp = tk.Label(f_v_timings, text="Back Porch: 6 lines", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_v_bp.pack(anchor="w")
        self.lbl_v_blank = tk.Label(f_v_timings, text="Total Blanking: 13 lines", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED)
        self.lbl_v_blank.pack(anchor="w")
        self.lbl_v_total = tk.Label(f_v_timings, text="Total: 1093 lines", font=FONT_STATS, bg=BG_SURFACE, fg=ACCENT_GOLD)
        self.lbl_v_total.pack(anchor="w")
        self.lbl_v_pol = tk.Label(f_v_timings, text="Sync Polarity: - (Negative)", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED)
        self.lbl_v_pol.pack(anchor="w")

        # Col 3: Clocks & Rates
        f_clocks = tk.Frame(grid_frame, bg=BG_SURFACE)
        f_clocks.pack(side="right", expand=True, fill="both", padx=14, pady=12)
        tk.Label(f_clocks, text="SIGNAL FREQUENCIES & BANDWIDTH", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN).pack(anchor="w", pady=(0, 6))

        self.lbl_pclk = tk.Label(f_clocks, text="Pixel Clock: 251.827 MHz", font=FONT_STATS, bg=BG_SURFACE, fg=ACCENT_GOLD)
        self.lbl_pclk.pack(anchor="w")
        self.lbl_hfreq = tk.Label(f_clocks, text="H-Frequency: 157.39 kHz", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_hfreq.pack(anchor="w")
        self.lbl_vfreq = tk.Label(f_clocks, text="V-Frequency: 144.00 Hz", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_vfreq.pack(anchor="w")
        self.lbl_bandwidth = tk.Label(f_clocks, text="Est. Uncompressed Rate: ~6.04 Gbps", font=FONT_STATS, bg=BG_SURFACE, fg=ACCENT_MINT)
        self.lbl_bandwidth.pack(anchor="w")
        self.lbl_link_status = tk.Label(f_clocks, text="Interface Fit: DP 1.2+ / HDMI 2.0+", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED)
        self.lbl_link_status.pack(anchor="w")

        # 18-Byte DTD Hex Block Card
        dtd_card = tk.Frame(card, bg=BG_SURFACE, highlightbackground=BORDER_COLOR, highlightthickness=1)
        dtd_card.pack(fill="x", padx=16, pady=6)

        f_dtd_top = tk.Frame(dtd_card, bg=BG_SURFACE)
        f_dtd_top.pack(fill="x", padx=12, pady=(10, 4))

        tk.Label(f_dtd_top, text="VESA 18-Byte Detailed Timing Descriptor (DTD Hex):", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN).pack(side="left")

        btn_copy_dtd = tk.Button(
            f_dtd_top,
            text="📋 Copy DTD Hex",
            font=FONT_UI,
            bg=BG_PANEL,
            fg=TEXT_PRIMARY,
            activebackground=BG_ACTIVE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=8,
            pady=2,
            cursor="hand2",
            command=self.copy_dtd_hex,
        )
        btn_copy_dtd.pack(side="right")

        self.entry_dtd_hex = tk.Entry(
            dtd_card,
            font=("Consolas", 12, "bold"),
            bg="#0a0d12",
            fg=ACCENT_GOLD,
            insertbackground=TEXT_PRIMARY,
            relief="flat",
        )
        self.entry_dtd_hex.pack(fill="x", padx=12, pady=(0, 10))

    # ──────────────────────────────────────────────────────────────────────────
    # ☆ TAB 3: EDID & DRIVER OVERRIDES
    # ──────────────────────────────────────────────────────────────────────────
    def build_edid_tab(self):
        container = tk.Frame(self.tab_edid, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=4, pady=6)

        card = tk.Frame(container, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        card.pack(fill="both", expand=True)

        lbl_e_hdr = tk.Label(
            card,
            text="🛠️ Windows Registry EDID Override Generator",
            font=FONT_HEADER,
            bg=BG_PANEL,
            fg=ACCENT_CYAN,
        )
        lbl_e_hdr.pack(anchor="w", padx=16, pady=(14, 4))

        lbl_desc = tk.Label(
            card,
            text="Export an official Windows .reg EDID override file to inject custom timings at the driver level without third-party software.",
            font=FONT_UI,
            bg=BG_PANEL,
            fg=TEXT_MUTED,
        )
        lbl_desc.pack(anchor="w", padx=16, pady=(0, 8))

        # Top Button Toolbar for EDID
        bar = tk.Frame(card, bg=BG_PANEL)
        bar.pack(fill="x", padx=16, pady=4)

        btn_save_reg = tk.Button(
            bar,
            text="💾 Save .reg File...",
            font=FONT_UI_BOLD,
            bg=ACCENT_CYAN,
            fg="#0d1117",
            activebackground="#90caf9",
            activeforeground="#0d1117",
            relief="flat",
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.save_reg_file,
        )
        btn_save_reg.pack(side="left", padx=(0, 6))

        btn_copy_reg = tk.Button(
            bar,
            text="📋 Copy .reg Code",
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            activebackground=BG_ACTIVE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.copy_reg_code,
        )
        btn_copy_reg.pack(side="left", padx=4)

        btn_backup_edid = tk.Button(
            bar,
            text="📥 Backup Original EDID (bin)",
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            activebackground=BG_ACTIVE,
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.backup_raw_edid,
        )
        btn_backup_edid.pack(side="left", padx=4)

        btn_cru_copy = tk.Button(
            bar,
            text="📐 Export CRU Timing Info",
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=ACCENT_GOLD,
            activebackground=BG_ACTIVE,
            activeforeground=ACCENT_GOLD,
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.copy_cru_info,
        )
        btn_cru_copy.pack(side="right")

        # Registry Script Code View
        self.txt_reg_view = tk.Text(
            card,
            font=FONT_CODE,
            bg="#0a0d12",
            fg=TEXT_PRIMARY,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            relief="flat",
            padx=12,
            pady=10,
            wrap="none",
        )
        self.txt_reg_view.pack(fill="both", expand=True, padx=16, pady=10)

    # ──────────────────────────────────────────────────────────────────────────
    # ☆ TAB 4: MODE EXPLORER & PRESETS
    # ──────────────────────────────────────────────────────────────────────────
    def build_modes_tab(self):
        container = tk.Frame(self.tab_modes, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=4, pady=6)

        # Left Sub-panel: Driver Supported Modes
        p_left = tk.Frame(container, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        p_left.pack(side="left", fill="both", expand=True, padx=(0, 6))

        # Right Sub-panel: Presets Library
        p_right = tk.Frame(container, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        p_right.pack(side="right", fill="both", expand=True, padx=(6, 0))

        # ── Left Pane: Supported Modes Table ──────────────────────────
        lbl_m_hdr = tk.Label(p_left, text="📋 Native Driver Supported Modes", font=FONT_HEADER, bg=BG_PANEL, fg=ACCENT_CYAN)
        lbl_m_hdr.pack(anchor="w", padx=12, pady=(12, 4))

        # Filter bar
        f_filter = tk.Frame(p_left, bg=BG_PANEL)
        f_filter.pack(fill="x", padx=12, pady=4)

        tk.Label(f_filter, text="Search:", font=FONT_UI, bg=BG_PANEL, fg=TEXT_MUTED).pack(side="left", padx=(0, 4))
        self.entry_mode_search = tk.Entry(f_filter, font=FONT_UI, width=12, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY, relief="flat")
        self.entry_mode_search.pack(side="left", padx=(0, 8))
        self.entry_mode_search.bind("<KeyRelease>", lambda e: self.filter_supported_modes())

        tk.Label(f_filter, text="Hz Filter:", font=FONT_UI, bg=BG_PANEL, fg=TEXT_MUTED).pack(side="left", padx=(0, 4))
        self.var_hz_filter = tk.StringVar(value="All")
        cb_hz = ttk.Combobox(f_filter, textvariable=self.var_hz_filter, values=["All", "60 Hz", "120 Hz", "144 Hz+"], width=10, state="readonly")
        cb_hz.pack(side="left")
        cb_hz.bind("<<ComboboxSelected>>", lambda e: self.filter_supported_modes())

        # Treeview for supported modes
        cols = ("width", "height", "aspect", "refresh", "bpp")
        self.tree_modes = ttk.Treeview(p_left, columns=cols, show="headings", height=14)
        self.tree_modes.heading("width", text="Width")
        self.tree_modes.heading("height", text="Height")
        self.tree_modes.heading("aspect", text="Aspect")
        self.tree_modes.heading("refresh", text="Refresh")
        self.tree_modes.heading("bpp", text="Depth")

        self.tree_modes.column("width", width=70, anchor="center")
        self.tree_modes.column("height", width=70, anchor="center")
        self.tree_modes.column("aspect", width=65, anchor="center")
        self.tree_modes.column("refresh", width=80, anchor="center")
        self.tree_modes.column("bpp", width=75, anchor="center")
        self.tree_modes.pack(fill="both", expand=True, padx=12, pady=6)
        self.tree_modes.bind("<Double-1>", lambda e: self.load_selected_driver_mode())

        btn_load_mode = tk.Button(
            p_left,
            text="⚡ Load Mode into Studio",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=ACCENT_CYAN,
            relief="flat",
            pady=4,
            cursor="hand2",
            command=self.load_selected_driver_mode,
        )
        btn_load_mode.pack(fill="x", padx=12, pady=(0, 10))

        # ── Right Pane: Preset Library ────────────────────────────────
        lbl_p_hdr = tk.Label(p_right, text="⭐ Curated & User Presets Library", font=FONT_HEADER, bg=BG_PANEL, fg=ACCENT_GOLD)
        lbl_p_hdr.pack(anchor="w", padx=12, pady=(12, 4))

        # Category Filter
        f_p_cat = tk.Frame(p_right, bg=BG_PANEL)
        f_p_cat.pack(fill="x", padx=12, pady=4)
        tk.Label(f_p_cat, text="Category:", font=FONT_UI, bg=BG_PANEL, fg=TEXT_MUTED).pack(side="left", padx=(0, 4))
        self.var_preset_cat = tk.StringVar(value="All Categories")
        cb_cat = ttk.Combobox(
            f_p_cat,
            textvariable=self.var_preset_cat,
            values=["All Categories", "Picture-by-Picture (PBP)", "Competitive / Stretched", "Ultrawide / Cinema", "Super Resolution (DSR)", "Streaming & Creator", "User Presets"],
            width=24,
            state="readonly",
        )
        cb_cat.pack(side="left")
        cb_cat.bind("<<ComboboxSelected>>", lambda e: self.render_presets_list())

        # Presets Listbox
        self.list_presets = tk.Listbox(
            p_right,
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            selectbackground=BG_ACTIVE,
            selectforeground=ACCENT_GOLD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            relief="flat",
            height=10,
        )
        self.list_presets.pack(fill="both", expand=True, padx=12, pady=6)
        self.list_presets.bind("<<ListboxSelect>>", self.on_preset_selected)
        self.list_presets.bind("<Double-1>", lambda e: self.load_preset_to_studio())

        # Preset Description Box
        self.lbl_preset_desc = tk.Label(
            p_right,
            text="Select a preset above to inspect recommended refresh rates and details.",
            font=FONT_UI,
            bg=BG_PANEL,
            fg=TEXT_MUTED,
            wraplength=380,
            justify="left",
            anchor="w",
        )
        self.lbl_preset_desc.pack(fill="x", padx=12, pady=4)

        # Preset Action Buttons
        f_p_btns = tk.Frame(p_right, bg=BG_PANEL)
        f_p_btns.pack(fill="x", padx=12, pady=(4, 10))

        btn_load_p = tk.Button(
            f_p_btns,
            text="Load Preset",
            font=FONT_UI_BOLD,
            bg=ACCENT_GOLD,
            fg="#0d1117",
            activebackground="#ffe082",
            activeforeground="#0d1117",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.load_preset_to_studio,
        )
        btn_load_p.pack(side="left", padx=(0, 4))

        btn_del_p = tk.Button(
            f_p_btns,
            text="Delete User Preset",
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=ACCENT_CORAL,
            relief="flat",
            padx=8,
            pady=4,
            cursor="hand2",
            command=self.delete_user_preset,
        )
        btn_del_p.pack(side="left", padx=4)

        btn_imp_p = tk.Button(
            f_p_btns,
            text="Import...",
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            relief="flat",
            padx=8,
            pady=4,
            cursor="hand2",
            command=self.import_presets,
        )
        btn_imp_p.pack(side="right", padx=(4, 0))

        btn_exp_p = tk.Button(
            f_p_btns,
            text="Export...",
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            relief="flat",
            padx=8,
            pady=4,
            cursor="hand2",
            command=self.export_presets,
        )
        btn_exp_p.pack(side="right", padx=4)

    # ──────────────────────────────────────────────────────────────────────────
    # ☆ FOOTER & ACTIVITY LOG CONSOLE
    # ──────────────────────────────────────────────────────────────────────────
    def build_footer(self):
        foot = tk.Frame(self.root, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        foot.pack(fill="x", padx=12, pady=(4, 10))

        # Activity Log (Collapsible / 3-line console)
        log_bar = tk.Frame(foot, bg=BG_PANEL)
        log_bar.pack(fill="x", padx=10, pady=(6, 2))

        lbl_log_title = tk.Label(log_bar, text="Activity Log:", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_MUTED)
        lbl_log_title.pack(side="left")

        btn_clear = tk.Button(
            log_bar,
            text="Clear Log",
            font=("Segoe UI", 7),
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            relief="flat",
            padx=6,
            pady=1,
            cursor="hand2",
            command=self.clear_log,
        )
        btn_clear.pack(side="right")

        self.txt_log = tk.Text(
            foot,
            height=3,
            font=FONT_STATS,
            bg="#0a0d12",
            fg=TEXT_PRIMARY,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            relief="flat",
            padx=8,
            pady=4,
        )
        self.txt_log.pack(fill="x", padx=10, pady=(0, 6))
        self.txt_log.config(state="disabled")

        # Bottom Status Bar Strip
        status_strip = tk.Frame(foot, bg=BG_SURFACE)
        status_strip.pack(fill="x")

        self.lbl_status = tk.Label(
            status_strip,
            text="● Ready",
            font=FONT_UI,
            bg=BG_SURFACE,
            fg=ACCENT_MINT,
            padx=8,
            pady=2,
        )
        self.lbl_status.pack(side="left")

        self.lbl_mon_status = tk.Label(
            status_strip,
            text="Displays: 0 active",
            font=FONT_STATS,
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            padx=8,
        )
        self.lbl_mon_status.pack(side="right")

    # ==========================================================================
    # ☆ LOGGING & THREAD-SAFE QUEUE
    # ==========================================================================
    def log(self, message: str, level: str = "info"):
        ts = datetime.now().strftime("%H:%M:%S")
        prefix = "ℹ️"
        color = TEXT_PRIMARY
        if level == "warn":
            prefix = "⚠️"
            color = ACCENT_GOLD
        elif level == "error":
            prefix = "❌"
            color = ACCENT_CORAL
        elif level == "success":
            prefix = "✓"
            color = ACCENT_MINT

        formatted = f"[{ts}] {prefix} {message}\n"
        self.background_queue.put(("log", formatted, color))

    def clear_log(self):
        self.txt_log.config(state="normal")
        self.txt_log.delete("1.0", "end")
        self.txt_log.config(state="disabled")

    def process_queue(self):
        try:
            while True:
                item = self.background_queue.get_nowait()
                action = item[0]
                if action == "log":
                    _, text, color = item
                    self.txt_log.config(state="normal")
                    self.txt_log.insert("end", text)
                    self.txt_log.see("end")
                    self.txt_log.config(state="disabled")
                elif action == "status":
                    _, status_text, color = item
                    self.lbl_status.config(text=status_text, fg=color)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.process_queue)

    # ==========================================================================
    # ☆ DISPLAY ENUMERATION & EVENT HANDLERS
    # ==========================================================================
    def refresh_display_devices(self):
        """Scans Windows for all active and attached display devices."""
        self.log("Scanning Windows display adapters and attached monitors...")
        try:
            self.monitors = DisplayManager.get_all_displays()
        except Exception as e:
            self.log(f"Display scan failed: {e}", level="error")
            return

        if not self.monitors:
            self.log("No active display monitors detected.", level="warn")
            self.combo_displays["values"] = ["No Displays Detected"]
            return

        display_options = []
        primary_idx = 0
        for i, mon in enumerate(self.monitors):
            prim_badge = "★ Primary" if mon.is_primary else ""
            cur = mon.current_mode.label if mon.current_mode else "Unknown"
            opt = f"{mon.device_name}: {mon.monitor_name} [{mon.adapter_name}] {prim_badge} ({cur})"
            display_options.append(opt)
            if mon.is_primary:
                primary_idx = i

        self.combo_displays["values"] = display_options
        self.combo_displays.current(primary_idx)
        self.selected_monitor = self.monitors[primary_idx]
        self.original_mode = self.selected_monitor.current_mode

        self.lbl_mon_status.config(text=f"Displays: {len(self.monitors)} active | Selected: {self.selected_monitor.device_name}")
        self.log(f"Successfully identified {len(self.monitors)} display device(s). Primary: {self.selected_monitor.device_name}", level="success")

        # Update Studio, Hardware details & Driver Modes
        self.populate_monitor_details()
        self.render_supported_modes()
        self.render_presets_list()
        self.update_timing_and_aspect()
        self.draw_display_preview()

    def on_display_selected(self, event=None):
        idx = self.combo_displays.current()
        if 0 <= idx < len(self.monitors):
            self.selected_monitor = self.monitors[idx]
            self.original_mode = self.selected_monitor.current_mode
            self.lbl_mon_status.config(text=f"Displays: {len(self.monitors)} active | Selected: {self.selected_monitor.device_name}")
            self.log(f"Switched active display context to: {self.selected_monitor.device_name} ({self.selected_monitor.monitor_name})")
            self.populate_monitor_details()
            self.render_supported_modes()
            self.update_timing_and_aspect()
            self.draw_display_preview()

    def populate_monitor_details(self):
        if not self.selected_monitor:
            return

        mon = self.selected_monitor
        self.txt_hw_details.config(state="normal")
        self.txt_hw_details.delete("1.0", "end")

        edid_p = mon.edid_parsed
        lines = [
            f"Device Name:        {mon.device_name} ({'★ Primary' if mon.is_primary else 'Secondary'})",
            f"Display Adapter:    {mon.adapter_name}",
            f"Monitor Model:      {mon.monitor_name}",
            f"Hardware ID:        {mon.hardware_id or 'N/A'}",
            f"Registry Path:      {mon.registry_path or 'N/A'}",
            "",
            f"Current Resolution: {mon.current_mode.label if mon.current_mode else 'Unknown'}",
            f"Registry Default:   {mon.registry_mode.label if mon.registry_mode else 'Unknown'}",
            f"Supported Modes:    {len(mon.supported_modes)} driver-exposed modes",
            "",
            "EDID METADATA:",
            f" - Manufacturer:    {edid_p.get('manufacturer', 'N/A')}",
            f" - Model Descriptor: {edid_p.get('model_name', 'N/A')}",
            f" - Serial Number:   {edid_p.get('serial_number', 'N/A')}",
            f" - Screen Size:     {edid_p.get('max_h_size_cm', 0)}cm x {edid_p.get('max_v_size_cm', 0)}cm",
            f" - Gamma Curve:     {edid_p.get('gamma', 'N/A')}",
            f" - Raw EDID Size:   {len(mon.edid_raw) if mon.edid_raw else 0} bytes",
        ]
        self.txt_hw_details.insert("1.0", "\n".join(lines))
        self.txt_hw_details.config(state="disabled")

    # ==========================================================================
    # ☆ REAL-TIME TIMING & ASPECT CALCULATIONS
    # ==========================================================================
    def set_width(self, val: int):
        self.var_width.set(val)

    def set_height(self, val: int):
        self.var_height.set(val)

    def on_dimension_change(self, *args):
        if self.updating_aspect_lock:
            return

        if self.var_lock_aspect.get() and self.selected_monitor and self.selected_monitor.current_mode:
            self.updating_aspect_lock = True
            try:
                # Lock to original monitor aspect ratio
                native_w = self.selected_monitor.current_mode.width
                native_h = self.selected_monitor.current_mode.height
                ratio = native_w / float(native_h)
                w = self.var_width.get()
                new_h = int(round(w / ratio))
                self.var_height.set(new_h)
            except Exception:
                pass
            finally:
                self.updating_aspect_lock = False

        self.update_timing_and_aspect()
        self.draw_display_preview()

    def update_timing_and_aspect(self):
        try:
            w = self.var_width.get()
            h = self.var_height.get()
            hz = self.var_refresh.get()
        except Exception:
            return

        if w <= 0 or h <= 0 or hz <= 0:
            return

        # 1. Aspect Ratio Analysis
        asp = analyze_aspect_ratio(w, h)
        self.lbl_aspect_badge.config(text=f"Aspect Ratio: {asp['ratio_str']} — {asp['category']}")

        # 2. Timing Calculations (CVT-RB or CVT Standard)
        std = self.var_timing_std.get()
        if std == "CVT-Standard":
            timings = calculate_cvt_standard(w, h, float(hz))
        else:
            timings = calculate_cvt_rb(w, h, float(hz))

        # Update Aspect card stats
        self.lbl_aspect_details.config(
            text=f"Decimal: {asp['decimal_ratio']} | Pixels: {asp['megapixels']} MP | Pixel Clock: {timings.pixel_clock_mhz} MHz | DTD: {format_hex_pretty(timings.dtd_hex)[:20]}..."
        )

        # Update Timing Grid
        self.lbl_h_active.config(text=f"Active: {timings.h_active} px")
        self.lbl_h_fp.config(text=f"Front Porch: {timings.h_front_porch} px")
        self.lbl_h_sync.config(text=f"Sync Pulse Width: {timings.h_sync_pulse} px")
        self.lbl_h_bp.config(text=f"Back Porch: {timings.h_back_porch} px")
        self.lbl_h_blank.config(text=f"Total Blanking: {timings.h_blanking} px")
        self.lbl_h_total.config(text=f"Total: {timings.h_total} px")
        self.lbl_h_pol.config(text=f"Sync Polarity: {'+ (Positive)' if timings.h_polarity_pos else '- (Negative)'}")

        self.lbl_v_active.config(text=f"Active: {timings.v_active} lines")
        self.lbl_v_fp.config(text=f"Front Porch: {timings.v_front_porch} lines")
        self.lbl_v_sync.config(text=f"Sync Pulse Width: {timings.v_sync_pulse} lines")
        self.lbl_v_bp.config(text=f"Back Porch: {timings.v_back_porch} lines")
        self.lbl_v_blank.config(text=f"Total Blanking: {timings.v_blanking} lines")
        self.lbl_v_total.config(text=f"Total: {timings.v_total} lines")
        self.lbl_v_pol.config(text=f"Sync Polarity: {'+ (Positive)' if timings.v_polarity_pos else '- (Negative)'}")

        self.lbl_pclk.config(text=f"Pixel Clock: {timings.pixel_clock_mhz} MHz")
        self.lbl_hfreq.config(text=f"H-Frequency: {timings.h_freq_khz} kHz")
        self.lbl_vfreq.config(text=f"V-Frequency: {timings.v_freq} Hz")

        # Bandwidth calculation: bits_per_pixel = 24 or 30 (8/10 bpc) * 1.25 (8b/10b encoding)
        raw_bw = round((timings.pixel_clock_mhz * 24.0 * 1.25) / 1000.0, 2)
        self.lbl_bandwidth.config(text=f"Est. Data Rate: ~{raw_bw} Gbps (8bpc)")

        if raw_bw < 4.5:
            fit = "HDMI 1.4+ / DP 1.1+"
        elif raw_bw < 14.4:
            fit = "HDMI 2.0+ / DP 1.2+"
        elif raw_bw < 25.92:
            fit = "HDMI 2.1 / DP 1.4+"
        else:
            fit = "DP 2.0 / DSC Required"
        self.lbl_link_status.config(text=f"Interface Fit: {fit}")

        # Update DTD Hex Entry
        pretty_dtd = format_hex_pretty(timings.dtd_hex)
        self.entry_dtd_hex.delete(0, "end")
        self.entry_dtd_hex.insert(0, pretty_dtd)

        # Update EDID Registry Script View
        self.update_reg_view(timings)

    def update_reg_view(self, timings: DisplayTimings):
        reg_path = self.selected_monitor.registry_path if self.selected_monitor else r"SYSTEM\CurrentControlSet\Enum\DISPLAY\..."
        orig_edid = self.selected_monitor.edid_raw if self.selected_monitor else None
        reg_code = generate_edid_override_reg(reg_path, orig_edid, timings)

        self.txt_reg_view.delete("1.0", "end")
        self.txt_reg_view.insert("1.0", reg_code)

    def scale_resolution(self, factor: float):
        try:
            w = int(round(self.var_width.get() * factor))
            h = int(round(self.var_height.get() * factor))
            # Round to even numbers for video encoder compatibility
            w = (w // 2) * 2
            h = (h // 2) * 2
            self.var_width.set(w)
            self.var_height.set(h)
        except Exception:
            pass

    def match_native_width(self):
        if self.selected_monitor and self.selected_monitor.current_mode:
            self.var_width.set(self.selected_monitor.current_mode.width)

    def match_native_height(self):
        if self.selected_monitor and self.selected_monitor.current_mode:
            self.var_height.set(self.selected_monitor.current_mode.height)

    # ──────────────────────────────────────────────────────────────────────────
    # ☆ VISUAL ASPECT RATIO PREVIEW CANVAS
    # ──────────────────────────────────────────────────────────────────────────
    def draw_display_preview(self):
        self.canvas_preview.delete("all")
        cw = self.canvas_preview.winfo_width()
        ch = self.canvas_preview.winfo_height()
        if cw <= 1 or ch <= 1:
            return

        # Native Monitor Dimensions
        nat_w = self.selected_monitor.current_mode.width if self.selected_monitor and self.selected_monitor.current_mode else 1920
        nat_h = self.selected_monitor.current_mode.height if self.selected_monitor and self.selected_monitor.current_mode else 1080

        # Custom Mode Dimensions
        try:
            cust_w = self.var_width.get()
            cust_h = self.var_height.get()
        except Exception:
            cust_w, cust_h = nat_w, nat_h

        # Compute max bounding box on canvas
        pad = 20
        max_box_w = cw - (pad * 2)
        max_box_h = ch - (pad * 2)

        # Base scale on native monitor
        scale = min(max_box_w / float(nat_w), max_box_h / float(nat_h))
        base_w = nat_w * scale
        base_h = nat_h * scale
        bx1 = (cw - base_w) / 2.0
        by1 = (ch - base_h) / 2.0
        bx2 = bx1 + base_w
        by2 = by1 + base_h

        # Draw Native Monitor Frame (Cyan border)
        self.canvas_preview.create_rectangle(bx1, by1, bx2, by2, outline=BORDER_COLOR, fill="#121820", width=2)
        self.canvas_preview.create_text(bx1 + 8, by1 + 10, text=f"Native: {nat_w}x{nat_h}", font=("Segoe UI", 7), fill=TEXT_MUTED, anchor="w")

        # Draw Custom Resolution Aspect Simulation
        cust_ratio = cust_w / float(cust_h)
        nat_ratio = nat_w / float(nat_h)

        if abs(cust_ratio - nat_ratio) < 0.01:
            # Identical ratio
            cx1, cy1, cx2, cy2 = bx1, by1, bx2, by2
            fill_col = "#1b2a3a"
            tag = "1:1 Native Ratio"
        elif cust_ratio < nat_ratio:
            # Narrower (e.g. 4:3 stretched on 16:9)
            sim_w = base_h * cust_ratio
            cx1 = bx1 + (base_w - sim_w) / 2.0
            cx2 = cx1 + sim_w
            cy1, cy2 = by1, by2
            fill_col = "#2a2818"
            tag = "Stretched / Pillarbox"
        else:
            # Wider (e.g. 21:9 ultrawide letterbox on 16:9)
            sim_h = base_w / cust_ratio
            cx1, cx2 = bx1, bx2
            cy1 = by1 + (base_h - sim_h) / 2.0
            cy2 = cy1 + sim_h
            fill_col = "#1a2a22"
            tag = "Cinematic / Letterbox"

        self.canvas_preview.create_rectangle(cx1, cy1, cx2, cy2, outline=ACCENT_GOLD, fill=fill_col, width=2)
        self.canvas_preview.create_text((cx1 + cx2) / 2.0, (cy1 + cy2) / 2.0, text=f"Custom: {cust_w}x{cust_h} ({tag})", font=("Segoe UI", 8, "bold"), fill=ACCENT_GOLD)

    # ==========================================================================
    # ☆ RESOLUTION TESTING, APPLYING & REVERTING
    # ==========================================================================
    def get_parsed_bpp(self) -> int:
        val = self.var_bpp.get()
        if "16" in val:
            return 16
        if "24" in val:
            return 24
        return 32

    def test_custom_mode(self):
        """Test the custom resolution with the 15-second black-screen safety countdown modal."""
        if not self.selected_monitor:
            messagebox.showwarning("No Display Selected", "Please select a target display device first.")
            return

        w = self.var_width.get()
        h = self.var_height.get()
        hz = self.var_refresh.get()
        bpp = self.get_parsed_bpp()
        dev_name = self.selected_monitor.device_name

        self.log(f"Testing resolution: {w}x{h} @ {hz}Hz ({bpp}-bit) on {dev_name}...")

        # Save previous mode for rollback
        current = self.selected_monitor.current_mode
        prev_w = current.width if current else 1920
        prev_h = current.height if current else 1080
        prev_hz = current.refresh_rate if current else 60
        prev_bpp = current.bits_per_pel if current else 32

        # Step 1: Pre-test with CDS_TEST
        code, msg = DisplayManager.set_display_resolution(dev_name, w, h, hz, bpp, test_only=True)
        if code != 0:
            self.log(f"Driver warning: CDS_TEST returned {code} ({msg}). Attempting temporary switch...", level="warn")

        # Step 2: Switch to temporary session mode
        code, msg = DisplayManager.set_display_resolution(dev_name, w, h, hz, bpp, test_only=False)
        if code != 0:
            self.log(f"Failed to switch resolution: {msg} (Code: {code})", level="error")
            messagebox.showerror("Resolution Rejection", f"Windows display driver rejected mode:\n\n{w}x{h} @ {hz}Hz\n\nDriver Reason: {msg}")
            return

        self.log(f"Successfully switched display to: {w}x{h} @ {hz}Hz. Launching safety countdown modal...", level="success")

        # Step 3: Launch 15s Safety Modal
        def on_keep():
            self.log(f"User confirmed custom resolution {w}x{h} @ {hz}Hz. Keeping changes.", level="success")
            self.lbl_status.config(text=f"● Applied: {w}x{h} @ {hz}Hz", fg=ACCENT_MINT)
            self.refresh_display_devices()

        def on_revert():
            self.log(f"Reverting display back to original mode: {prev_w}x{prev_h} @ {prev_hz}Hz...", level="warn")
            DisplayManager.set_display_resolution(dev_name, prev_w, prev_h, prev_hz, prev_bpp, test_only=False)
            self.lbl_status.config(text="● Reverted to previous mode", fg=ACCENT_CORAL)
            self.refresh_display_devices()

        timeout = self.config.get("preferences", {}).get("safety_timeout_seconds", 15)
        ResolutionSafetyModal(
            parent=self.root,
            mode_label=f"{w}x{h} @ {hz}Hz ({bpp}-bit)",
            timeout_seconds=timeout,
            on_keep=on_keep,
            on_revert=on_revert,
        )

    def apply_mode_session(self):
        """Apply custom resolution immediately for current Windows session."""
        if not self.selected_monitor:
            return
        w = self.var_width.get()
        h = self.var_height.get()
        hz = self.var_refresh.get()
        bpp = self.get_parsed_bpp()
        dev_name = self.selected_monitor.device_name

        self.log(f"Applying session mode: {w}x{h} @ {hz}Hz on {dev_name}...")
        code, msg = DisplayManager.set_display_resolution(dev_name, w, h, hz, bpp, test_only=False, permanent=False)
        if code == 0:
            self.log(f"Mode applied successfully for current session.", level="success")
            self.lbl_status.config(text=f"● Session: {w}x{h} @ {hz}Hz", fg=ACCENT_CYAN)
            self.refresh_display_devices()
        else:
            self.log(f"Failed to apply session mode: {msg}", level="error")
            messagebox.showerror("Mode Switch Error", f"Failed to apply resolution: {msg}")

    def apply_mode_permanent(self):
        """Apply custom resolution and write changes permanently to the Windows registry."""
        if not self.selected_monitor:
            return
        w = self.var_width.get()
        h = self.var_height.get()
        hz = self.var_refresh.get()
        bpp = self.get_parsed_bpp()
        dev_name = self.selected_monitor.device_name

        if self.config.get("preferences", {}).get("confirm_permanent_apply", True):
            resp = messagebox.askyesno(
                "Confirm Permanent Display Setting",
                f"Are you sure you want to permanently write this display mode to the Windows registry?\n\n"
                f"Mode: {w}x{h} @ {hz}Hz ({bpp}-bit)\nTarget: {dev_name}\n\n"
                f"This resolution will persist after system reboots.",
            )
            if not resp:
                return

        self.log(f"Writing permanent mode {w}x{h} @ {hz}Hz to Windows registry...", level="info")
        code, msg = DisplayManager.set_display_resolution(dev_name, w, h, hz, bpp, test_only=False, permanent=True)
        if code == 0:
            self.log("Permanent resolution registered successfully in Windows registry.", level="success")
            self.lbl_status.config(text=f"● Permanent: {w}x{h} @ {hz}Hz", fg=ACCENT_MINT)
            messagebox.showinfo("Success", f"Custom resolution {w}x{h} @ {hz}Hz has been permanently saved to the Windows display registry.")
            self.refresh_display_devices()
        else:
            self.log(f"Failed to write permanent settings: {msg}", level="error")
            messagebox.showerror("Registry Error", f"Could not write permanent resolution to Windows registry:\n\n{msg}")

    def reset_to_native(self):
        """Reset display resolution to default configuration stored in the registry."""
        if not self.selected_monitor:
            return
        dev_name = self.selected_monitor.device_name
        self.log(f"Resetting {dev_name} to native registry default...")
        code, msg = DisplayManager.reset_display_resolution(dev_name)
        if code == 0:
            self.log("Display successfully restored to native registry default.", level="success")
            self.lbl_status.config(text="● Restored Native Default", fg=ACCENT_MINT)
            self.refresh_display_devices()
        else:
            self.log(f"Reset returned code {code}: {msg}", level="warn")

    def prompt_restart_driver(self):
        """Prompt user and trigger Windows graphics driver reload sequence (Win+Ctrl+Shift+B)."""
        resp = messagebox.askyesno(
            "Restart Graphics Driver",
            "This will trigger the Windows graphics driver reload sequence (Win + Ctrl + Shift + B).\n\n"
            "Your screen will momentarily flash as the display driver re-initializes and reloads all EDID overrides.\n\n"
            "Do you want to proceed?",
        )
        if resp:
            self.log("Triggering Windows graphics driver reload (Win + Ctrl + Shift + B)...", level="warn")
            ok = DisplayManager.restart_graphics_driver()
            if ok:
                self.log("Graphics driver reset sequence issued successfully.", level="success")
                self.root.after(1200, self.refresh_display_devices)
            else:
                self.log("Failed to issue driver reset sequence.", level="error")

    def open_windows_display_settings(self):
        """Open native Windows Display Settings (ms-settings:display)."""
        self.log("Opening Windows 11 Display Settings page...", level="info")
        try:
            import subprocess
            subprocess.Popen(["explorer.exe", "ms-settings:display"])
        except Exception as e:
            self.log(f"Failed to open Windows Display Settings: {e}", level="error")

    # ==========================================================================
    # ☆ MODE EXPLORER & PRESET LIBRARY HANDLERS
    # ==========================================================================
    def render_supported_modes(self):
        for item in self.tree_modes.get_children():
            self.tree_modes.delete(item)

        if not self.selected_monitor:
            return

        for m in self.selected_monitor.supported_modes:
            self.tree_modes.insert(
                "",
                "end",
                values=(m.width, m.height, m.aspect_ratio_str, f"{m.refresh_rate} Hz", f"{m.bits_per_pel}-bit"),
            )

    def filter_supported_modes(self):
        query = self.entry_mode_search.get().strip().lower()
        hz_filter = self.var_hz_filter.get()

        for item in self.tree_modes.get_children():
            self.tree_modes.delete(item)

        if not self.selected_monitor:
            return

        for m in self.selected_monitor.supported_modes:
            # Check Hz filter
            if hz_filter == "60 Hz" and m.refresh_rate != 60:
                continue
            if hz_filter == "120 Hz" and m.refresh_rate != 120:
                continue
            if hz_filter == "144 Hz+" and m.refresh_rate < 144:
                continue

            # Check query string (e.g. 1920 or 1080)
            row_str = f"{m.width} {m.height} {m.aspect_ratio_str} {m.refresh_rate}".lower()
            if query and query not in row_str:
                continue

            self.tree_modes.insert(
                "",
                "end",
                values=(m.width, m.height, m.aspect_ratio_str, f"{m.refresh_rate} Hz", f"{m.bits_per_pel}-bit"),
            )

    def load_selected_driver_mode(self):
        selected = self.tree_modes.selection()
        if not selected:
            return
        vals = self.tree_modes.item(selected[0], "values")
        w = int(vals[0])
        h = int(vals[1])
        hz = int(vals[3].replace("Hz", "").strip())
        self.var_width.set(w)
        self.var_height.set(h)
        self.var_refresh.set(hz)
        self.notebook.select(self.tab_studio)
        self.log(f"Loaded driver mode {w}x{h} @ {hz}Hz into Studio.", level="info")

    def render_presets_list(self):
        self.list_presets.delete(0, "end")
        cat = self.var_preset_cat.get()
        all_presets = self.preset_manager.get_all_presets()

        self.filtered_presets = []
        for p in all_presets:
            if cat == "All Categories" or p.get("category") == cat:
                self.filtered_presets.append(p)
                label = f"[{p.get('category')[:12]}] {p.get('name')}"
                self.list_presets.insert("end", label)

    def on_preset_selected(self, event=None):
        sel = self.list_presets.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx < len(self.filtered_presets):
            p = self.filtered_presets[idx]
            hz_str = ", ".join(f"{h}Hz" for h in p.get("recommended_hz", []))
            desc = f"Name: {p.get('name')}\nResolution: {p.get('width')}x{p.get('height')} ({p.get('aspect')})\nRecommended Refresh: {hz_str}\n\nDescription: {p.get('description')}"
            self.lbl_preset_desc.config(text=desc)

    def load_preset_to_studio(self):
        sel = self.list_presets.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx < len(self.filtered_presets):
            p = self.filtered_presets[idx]
            self.var_width.set(p.get("width"))
            self.var_height.set(p.get("height"))
            rec_hz = p.get("recommended_hz", [60])
            self.var_refresh.set(rec_hz[0] if rec_hz else 60)
            self.notebook.select(self.tab_studio)
            self.log(f"Loaded preset '{p.get('name')}' into Studio.", level="info")

    def prompt_save_preset(self):
        w = self.var_width.get()
        h = self.var_height.get()
        hz = self.var_refresh.get()

        dialog = tk.Toplevel(self.root)
        dialog.title("Save Custom Preset")
        dialog.geometry("420x220")
        dialog.resizable(False, False)
        dialog.configure(bg=BG_MAIN)
        dialog.transient(self.root)
        dialog.grab_set()

        card = tk.Frame(dialog, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(card, text="Save Preset", font=FONT_HEADER, bg=BG_PANEL, fg=ACCENT_GOLD).pack(anchor="w", padx=12, pady=(8, 4))
        tk.Label(card, text="Preset Name:", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_PRIMARY).pack(anchor="w", padx=12, pady=(4, 2))

        var_name = tk.StringVar(value=f"{w}x{h} @ {hz}Hz")
        ent_name = tk.Entry(card, textvariable=var_name, font=FONT_UI, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY, relief="flat")
        ent_name.pack(fill="x", padx=12, pady=(0, 6))

        tk.Label(card, text="Description (Optional):", font=FONT_UI, bg=BG_PANEL, fg=TEXT_MUTED).pack(anchor="w", padx=12, pady=(2, 2))
        var_desc = tk.StringVar(value="Custom user-defined resolution preset.")
        ent_desc = tk.Entry(card, textvariable=var_desc, font=FONT_UI, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY, relief="flat")
        ent_desc.pack(fill="x", padx=12, pady=(0, 10))

        def on_save():
            name = var_name.get().strip()
            if not name:
                return
            self.preset_manager.add_user_preset(name, w, h, hz, var_desc.get().strip())
            self.save_config()
            self.render_presets_list()
            self.log(f"Saved custom preset: '{name}'", level="success")
            dialog.destroy()

        btn_save = tk.Button(card, text="Save Preset", font=FONT_UI_BOLD, bg=ACCENT_MINT, fg="#0d1117", relief="flat", padx=12, pady=4, cursor="hand2", command=on_save)
        btn_save.pack(side="left", padx=12)

        btn_cancel = tk.Button(card, text="Cancel", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_PRIMARY, relief="flat", padx=10, pady=4, cursor="hand2", command=dialog.destroy)
        btn_cancel.pack(side="right", padx=12)

    def delete_user_preset(self):
        sel = self.list_presets.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx < len(self.filtered_presets):
            p = self.filtered_presets[idx]
            if p.get("category") != "User Presets":
                messagebox.showinfo("Builtin Preset", "Built-in curated presets cannot be deleted.")
                return
            name = p.get("name")
            if messagebox.askyesno("Delete Preset", f"Are you sure you want to delete user preset '{name}'?"):
                self.preset_manager.remove_user_preset(name)
                self.save_config()
                self.render_presets_list()
                self.log(f"Deleted user preset '{name}'", level="warn")

    def export_presets(self):
        fpath = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export Presets to JSON",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
            initialfile="custom_resolution_presets.json",
        )
        if fpath:
            self.preset_manager.export_presets_json(fpath)
            self.log(f"Successfully exported user presets to: {fpath}", level="success")
            messagebox.showinfo("Export Successful", f"Presets exported to:\n{fpath}")

    def import_presets(self):
        fpath = filedialog.askopenfilename(
            parent=self.root,
            title="Import Presets from JSON",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
        )
        if fpath:
            try:
                count = self.preset_manager.import_presets_json(fpath)
                self.save_config()
                self.render_presets_list()
                self.log(f"Imported {count} preset(s) from: {fpath}", level="success")
                messagebox.showinfo("Import Successful", f"Successfully imported {count} preset(s).")
            except Exception as e:
                self.log(f"Failed to import presets: {e}", level="error")
                messagebox.showerror("Import Error", f"Failed to parse presets file: {e}")

    # ==========================================================================
    # ☆ EXPORT & CLIPBOARD UTILITIES
    # ==========================================================================
    def copy_dtd_hex(self):
        dtd = self.entry_dtd_hex.get().strip()
        if dtd:
            self.root.clipboard_clear()
            self.root.clipboard_append(dtd)
            self.log(f"Copied 18-byte DTD Hex to clipboard: {dtd}", level="info")

    def copy_reg_code(self):
        reg = self.txt_reg_view.get("1.0", "end").strip()
        if reg:
            self.root.clipboard_clear()
            self.root.clipboard_append(reg)
            self.log("Copied Windows .reg script to clipboard.", level="info")

    def save_reg_file(self):
        reg = self.txt_reg_view.get("1.0", "end").strip()
        if not reg:
            return
        fpath = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save Windows Registry Override Script",
            defaultextension=".reg",
            filetypes=[("Registry Script", "*.reg"), ("All Files", "*.*")],
            initialfile="CustomResolutionOverride.reg",
        )
        if fpath:
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(reg)
            self.log(f"Saved EDID override registry script to: {fpath}", level="success")
            messagebox.showinfo("Registry Script Saved", f"Successfully saved registry file:\n\n{fpath}\n\nYou can double-click this file with Administrator privileges to install the override.")

    def backup_raw_edid(self):
        if not self.selected_monitor or not self.selected_monitor.edid_raw:
            messagebox.showwarning("No EDID Available", "No raw EDID binary data was discovered for the selected display.")
            return

        dev_clean = self.selected_monitor.device_name.replace("\\", "").replace(".", "")
        fpath = filedialog.asksaveasfilename(
            parent=self.root,
            title="Backup Original Monitor EDID",
            defaultextension=".bin",
            filetypes=[("EDID Binary", "*.bin"), ("All Files", "*.*")],
            initialfile=f"{dev_clean}_EDID.bin",
        )
        if fpath:
            with open(fpath, "wb") as f:
                f.write(self.selected_monitor.edid_raw)
            self.log(f"Backed up raw EDID ({len(self.selected_monitor.edid_raw)} bytes) to: {fpath}", level="success")
            messagebox.showinfo("EDID Backup Successful", f"Saved {len(self.selected_monitor.edid_raw)} bytes EDID to:\n{fpath}")

    def copy_cru_info(self):
        w = self.var_width.get()
        h = self.var_height.get()
        hz = self.var_refresh.get()
        timings = calculate_cvt_rb(w, h, float(hz))

        cru_text = f"""=== Custom Resolution Utility (CRU) Parameters ===
Resolution: {w} x {h} @ {hz} Hz
Timing Standard: VESA CVT-RB (Reduced Blanking)
Pixel Clock: {timings.pixel_clock_mhz} MHz

Horizontal Timings:
  Active: {timings.h_active} px
  Front Porch: {timings.h_front_porch} px
  Sync Width: {timings.h_sync_pulse} px
  Back Porch: {timings.h_back_porch} px
  Blanking: {timings.h_blanking} px
  Total: {timings.h_total} px
  Polarity: {'+' if timings.h_polarity_pos else '-'}

Vertical Timings:
  Active: {timings.v_active} lines
  Front Porch: {timings.v_front_porch} lines
  Sync Width: {timings.v_sync_pulse} lines
  Back Porch: {timings.v_back_porch} lines
  Blanking: {timings.v_blanking} lines
  Total: {timings.v_total} lines
  Polarity: {'+' if timings.v_polarity_pos else '-'}

VESA DTD 18-Byte Hex:
  {format_hex_pretty(timings.dtd_hex)}
"""
        self.root.clipboard_clear()
        self.root.clipboard_append(cru_text)
        self.log("Copied CRU-compatible detailed timing parameters to clipboard.", level="info")
        messagebox.showinfo("CRU Parameters Copied", "Detailed timing parameters formatted for Custom Resolution Utility (CRU) have been copied to your clipboard.")

    # ==========================================================================
    # ☆ KEYBOARD SHORTCUTS & CLOSE PROTOCOL
    # ==========================================================================
    def bind_shortcuts(self):
        self.root.bind("<F5>", lambda e: self.refresh_display_devices())
        self.root.bind("<Control-r>", lambda e: self.refresh_display_devices())
        self.root.bind("<Control-t>", lambda e: self.test_custom_mode())
        self.root.bind("<Control-s>", lambda e: self.apply_mode_session())

    def on_window_close(self):
        # Save last used resolution to config
        try:
            self.config["last_custom_mode"] = {
                "width": self.var_width.get(),
                "height": self.var_height.get(),
                "refresh_rate": self.var_refresh.get(),
                "bits_per_pel": self.get_parsed_bpp(),
                "standard": self.var_timing_std.get(),
            }
            self.save_config()
        except Exception:
            pass
        self.root.destroy()


def main():
    root = tk.Tk()
    app = CustomResolutionAdapterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

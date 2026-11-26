# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: app.py
# ☆ Description: StellarKeymapper - Ultra-low-latency Xbox One wired controller keymapper.
# ☆ Features: JoyToKey-grade 250-1000Hz polling, SendInput scancodes, live interactive controller schematic.
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import os
import sys
import json
import time
import queue
import threading
from typing import Dict, Any, Optional, Set, List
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

# Import Core Subsystems
from xinput_core import XInputController
from input_sender import InputSender, VK_DATABASE
from profiles import ProfileManager, CONTROLLER_INPUTS
from mapper_engine import MapperEngine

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
ACCENT_MINT = "#7ee787"      # Status ok / Button A / green
ACCENT_CORAL = "#f85149"     # Alert / Button B / danger red
ACCENT_PURPLE = "#bc8cff"    # Nebula purple

FONT_HEADER = ("Segoe UI", 12, "bold")
FONT_TITLE = ("Segoe UI", 14, "bold")
FONT_SUBHEADER = ("Segoe UI", 10, "bold")
FONT_UI = ("Segoe UI", 9)
FONT_UI_BOLD = ("Segoe UI", 9, "bold")
FONT_CODE = ("Consolas", 9)
FONT_STATS = ("Consolas", 8)

# Input Display Metadata
INPUT_DISPLAY_NAMES = {
    "A": "A Button (Bottom)",
    "B": "B Button (Right)",
    "X": "X Button (Left)",
    "Y": "Y Button (Top)",
    "LB": "Left Bumper (LB)",
    "RB": "Right Bumper (RB)",
    "LT": "Left Trigger (LT)",
    "RT": "Right Trigger (RT)",
    "LS_Click": "Left Stick Click (L3)",
    "RS_Click": "Right Stick Click (R3)",
    "Back": "View / Back (⧉)",
    "Start": "Menu / Start (☰)",
    "Guide": "Xbox Guide Button",
    "DPad_Up": "D-Pad Up",
    "DPad_Down": "D-Pad Down",
    "DPad_Left": "D-Pad Left",
    "DPad_Right": "D-Pad Right",
    "LS_Up": "Left Stick Up",
    "LS_Down": "Left Stick Down",
    "LS_Left": "Left Stick Left",
    "LS_Right": "Left Stick Right",
    "RS_Up": "Right Stick Up",
    "RS_Down": "Right Stick Down",
    "RS_Left": "Right Stick Left",
    "RS_Right": "Right Stick Right",
}


class StellarKeymapperApp:
    """Flagship Xbox One Controller to Keyboard & Mouse Workstation."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("⭐ StellarKeymapper — Xbox Controller to Keyboard & Mouse")
        self.root.geometry("1240x780")
        self.root.minsize(1040, 680)
        self.root.configure(bg=BG_MAIN)

        # Asset & Path Resolution
        self.app_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        self.base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
        self.config_path = os.path.join(self.base_dir, "config.json")

        # Load Configuration & Profile Manager
        self.config = self.load_config()
        self.profile_mgr = ProfileManager(self.config)

        # Thread-safe queue for engine updates
        self.ui_queue = queue.Queue(maxsize=100)

        # Initialize Mapper Engine
        prefs = self.config.get("preferences", {})
        slot = prefs.get("controller_slot", 0)
        hz = prefs.get("polling_rate_hz", 250)

        self.engine = MapperEngine(
            controller_index=slot,
            polling_rate_hz=hz,
            on_ui_update=self._on_engine_ui_update,
            on_log=self.log_message
        )
        self.engine.set_profile(self.profile_mgr.get_active_profile())

        # State Variables
        self.selected_input: str = "A"
        self.is_listening_for_key: bool = False
        self.last_state_summary: Optional[Dict[str, Any]] = None
        self._rumble_timer = None

        # Build UI
        self.set_app_icon()
        self.setup_ttk_styles()
        self.build_ui()
        self.bind_shortcuts()

        # Window Protocols
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)

        # Start periodic UI poll loop (~60 FPS)
        self.root.after(16, self.process_ui_queue)

        # Check if auto-start mapping is enabled
        if prefs.get("auto_start_mapping", False):
            self.toggle_engine(force_state=True)

        self.log_message(f"StellarKeymapper initialized. Controller Slot: {slot}, Polling: {hz} Hz.")

    # ==========================================================================
    # ☆ ICON & CONFIGURATION PERSISTENCE
    # ==========================================================================
    def set_app_icon(self):
        icon_candidates = [
            os.path.join(self.app_dir, "assets", "app_icon.ico"),
            os.path.join(self.base_dir, "assets", "app_icon.ico"),
        ]
        for icon_path in icon_candidates:
            if os.path.exists(icon_path):
                try:
                    self.root.iconbitmap(icon_path)
                    break
                except Exception:
                    pass

    def load_config(self) -> Dict[str, Any]:
        default_config = {
            "app_name": "StellarKeymapper",
            "version": "1.0.0",
            "preferences": {
                "controller_slot": 0,
                "polling_rate_hz": 250,
                "auto_start_mapping": False,
                "pause_hotkey": "F9"
            },
            "active_profile": "FPS & Action (WASD + Mouse)",
            "profiles": {}
        }
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    default_config.update(data)
            except Exception as e:
                print(f"[!] Warning: Could not parse config.json: {e}")
        return default_config

    def save_config(self):
        try:
            self.config["active_profile"] = self.profile_mgr.active_profile_name
            self.config["profiles"] = self.profile_mgr.profiles
            self.config["preferences"]["controller_slot"] = self.engine.controller_index
            self.config["preferences"]["polling_rate_hz"] = self.engine.polling_rate_hz

            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2)
            self.log_message("Configuration and profiles saved successfully.")
        except Exception as e:
            self.log_message(f"Error saving config: {e}", level="ERROR")

    # ==========================================================================
    # ☆ STYLING & WIDGET THEME
    # ==========================================================================
    def setup_ttk_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # Global Frame and Notebook styles
        style.configure(".", background=BG_MAIN, foreground=TEXT_PRIMARY, font=FONT_UI)
        style.configure("TFrame", background=BG_MAIN)
        style.configure("Panel.TFrame", background=BG_PANEL)
        style.configure("Surface.TFrame", background=BG_SURFACE)

        # Tabs
        style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG_PANEL, foreground=TEXT_MUTED, padding=[14, 7], font=FONT_UI_BOLD, borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", BG_SURFACE), ("active", BG_ACTIVE)],
                  foreground=[("selected", ACCENT_CYAN), ("active", TEXT_PRIMARY)])

        # Treeview (Mapping Table)
        style.configure("Treeview",
                        background=BG_PANEL,
                        foreground=TEXT_PRIMARY,
                        fieldbackground=BG_PANEL,
                        borderwidth=0,
                        font=FONT_UI,
                        rowheight=26)
        style.map("Treeview",
                  background=[("selected", BG_ACTIVE)],
                  foreground=[("selected", ACCENT_CYAN)])
        style.configure("Treeview.Heading",
                        background=BG_SURFACE,
                        foreground=TEXT_PRIMARY,
                        font=FONT_UI_BOLD,
                        borderwidth=0,
                        padding=[6, 6])
        style.map("Treeview.Heading",
                  background=[("active", BG_ACTIVE)])

        # Combobox
        style.configure("TCombobox",
                        fieldbackground=BG_SURFACE,
                        background=BG_SURFACE,
                        foreground=TEXT_PRIMARY,
                        darkcolor=BG_SURFACE,
                        lightcolor=BG_SURFACE,
                        arrowcolor=ACCENT_CYAN,
                        borderwidth=1)
        style.map("TCombobox",
                  fieldbackground=[("readonly", BG_SURFACE)],
                  selectbackground=[("readonly", BG_SURFACE)],
                  selectforeground=[("readonly", TEXT_PRIMARY)])

        # Buttons
        style.configure("TButton",
                        background=BG_SURFACE,
                        foreground=TEXT_PRIMARY,
                        borderwidth=1,
                        focuscolor=ACCENT_CYAN,
                        padding=[10, 5],
                        font=FONT_UI)
        style.map("TButton",
                  background=[("active", BG_ACTIVE), ("pressed", BG_PANEL)],
                  foreground=[("active", ACCENT_CYAN)])

        style.configure("Accent.TButton",
                        background="#1f6feb",
                        foreground="#ffffff",
                        font=FONT_UI_BOLD,
                        borderwidth=0,
                        padding=[12, 6])
        style.map("Accent.TButton",
                  background=[("active", "#388bfd"), ("pressed", "#1158c7")])

        # Scrollbar
        style.configure("Vertical.TScrollbar",
                        background=BG_SURFACE,
                        troughcolor=BG_PANEL,
                        bordercolor=BG_PANEL,
                        arrowcolor=TEXT_MUTED,
                        borderwidth=0)

    # ==========================================================================
    # ☆ GUI LAYOUT ARCHITECTURE
    # ==========================================================================
    def build_ui(self):
        # 1. TOP HEADER BAR
        self.build_header()

        # 2. MAIN SPLIT CONTAINER
        main_container = tk.Frame(self.root, bg=BG_MAIN)
        main_container.pack(fill=tk.BOTH, expand=True, padx=14, pady=(6, 8))

        # Left Column: Controller Visualization & Live Meters (Width ~500)
        left_frame = tk.Frame(main_container, bg=BG_PANEL, relief=tk.FLAT, highlightbackground=BORDER_COLOR, highlightthickness=1)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 8), pady=0)
        left_frame.config(width=490)
        left_frame.pack_propagate(False)
        self.build_left_visualizer(left_frame)

        # Right Column: Tabbed Workstation (Mappings, Sticks, Profiles, Diagnostics)
        right_frame = tk.Frame(main_container, bg=BG_PANEL, relief=tk.FLAT, highlightbackground=BORDER_COLOR, highlightthickness=1)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=0, pady=0)
        self.build_right_workstation(right_frame)

        # 3. BOTTOM STATUS BAR
        self.build_status_bar()

    # --------------------------------------------------------------------------
    # 1. HEADER BAR
    # --------------------------------------------------------------------------
    def build_header(self):
        header = tk.Frame(self.root, bg=BG_PANEL, height=58, highlightbackground=BORDER_COLOR, highlightthickness=1)
        header.pack(fill=tk.X, side=tk.TOP, padx=14, pady=(10, 0))
        header.pack_propagate(False)

        # Left Title & Badge
        title_box = tk.Frame(header, bg=BG_PANEL)
        title_box.pack(side=tk.LEFT, padx=12, pady=8)

        lbl_logo = tk.Label(title_box, text="⭐ StellarKeymapper", font=FONT_TITLE, bg=BG_PANEL, fg=TEXT_PRIMARY)
        lbl_logo.pack(side=tk.LEFT, padx=(0, 10))

        # Controller Connection Status Pill
        self.lbl_conn_status = tk.Label(
            title_box,
            text="● Checking Controller...",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            padx=10,
            pady=3,
            relief=tk.FLAT
        )
        self.lbl_conn_status.pack(side=tk.LEFT, padx=4)

        # Center Controls: Profile Picker & Controller Slot
        center_box = tk.Frame(header, bg=BG_PANEL)
        center_box.pack(side=tk.LEFT, padx=20, pady=8)

        tk.Label(center_box, text="Profile:", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=(0, 5))
        self.profile_var = tk.StringVar(value=self.profile_mgr.active_profile_name)
        self.cbo_profile = ttk.Combobox(
            center_box,
            textvariable=self.profile_var,
            values=self.profile_mgr.list_profile_names(),
            state="readonly",
            width=24,
            font=FONT_UI
        )
        self.cbo_profile.pack(side=tk.LEFT, padx=(0, 15))
        self.cbo_profile.bind("<<ComboboxSelected>>", self.on_profile_dropdown_change)

        tk.Label(center_box, text="Slot:", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=(0, 4))
        self.slot_var = tk.StringVar(value=f"Slot {self.engine.controller_index + 1}")
        self.cbo_slot = ttk.Combobox(
            center_box,
            textvariable=self.slot_var,
            values=["Slot 1", "Slot 2", "Slot 3", "Slot 4"],
            state="readonly",
            width=8,
            font=FONT_UI
        )
        self.cbo_slot.pack(side=tk.LEFT, padx=(0, 15))
        self.cbo_slot.bind("<<ComboboxSelected>>", self.on_slot_change)

        tk.Label(center_box, text="Poll:", font=FONT_UI_BOLD, bg=BG_PANEL, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=(0, 4))
        self.poll_var = tk.StringVar(value=f"{self.engine.polling_rate_hz} Hz")
        self.cbo_poll = ttk.Combobox(
            center_box,
            textvariable=self.poll_var,
            values=["125 Hz", "250 Hz", "500 Hz", "1000 Hz"],
            state="readonly",
            width=9,
            font=FONT_UI
        )
        self.cbo_poll.pack(side=tk.LEFT)
        self.cbo_poll.bind("<<ComboboxSelected>>", self.on_polling_rate_change)

        # Right Action: Big Master Toggle Button
        right_box = tk.Frame(header, bg=BG_PANEL)
        right_box.pack(side=tk.RIGHT, padx=12, pady=8)

        self.btn_master_toggle = tk.Button(
            right_box,
            text="▶ START MAPPING (F9)",
            font=FONT_UI_BOLD,
            bg="#238636",
            fg="#ffffff",
            activebackground="#2ea043",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=16,
            pady=6,
            cursor="hand2",
            command=self.toggle_engine
        )
        self.btn_master_toggle.pack(side=tk.RIGHT)

    # --------------------------------------------------------------------------
    # 2. LEFT PANEL: INTERACTIVE CONTROLLER VISUALIZER
    # --------------------------------------------------------------------------
    def build_left_visualizer(self, parent: tk.Frame):
        # Header inside panel
        hdr = tk.Frame(parent, bg=BG_PANEL)
        hdr.pack(fill=tk.X, padx=12, pady=(10, 4))
        tk.Label(hdr, text="🎮 LIVE CONTROLLER SCHEMATIC", font=FONT_SUBHEADER, bg=BG_PANEL, fg=TEXT_PRIMARY).pack(side=tk.LEFT)
        tk.Label(hdr, text="(Click any button to remap)", font=FONT_STATS, bg=BG_PANEL, fg=TEXT_MUTED).pack(side=tk.RIGHT)

        # Interactive Controller Canvas (470 x 360)
        self.canvas_w = 470
        self.canvas_h = 360
        self.canvas = tk.Canvas(
            parent,
            width=self.canvas_w,
            height=self.canvas_h,
            bg=BG_PANEL,
            highlightthickness=0,
            cursor="hand2"
        )
        self.canvas.pack(padx=10, pady=4)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Draw Controller Schematic Elements
        self.controller_canvas_items: Dict[str, int] = {}
        self.draw_controller_schematic()

        # Separator line
        sep = tk.Frame(parent, bg=BORDER_COLOR, height=1)
        sep.pack(fill=tk.X, padx=12, pady=6)

        # Analog Telemetry Section
        tele_frame = tk.Frame(parent, bg=BG_PANEL)
        tele_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 8))

        # Stick Telemetry Readouts
        stick_box = tk.Frame(tele_frame, bg=BG_SURFACE, padx=10, pady=6)
        stick_box.pack(fill=tk.X, pady=(0, 6))

        self.lbl_tele_ls = tk.Label(stick_box, text="LS: (X: +0.00, Y: +0.00) Mag: 0.00", font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_tele_ls.pack(anchor="w")

        self.lbl_tele_rs = tk.Label(stick_box, text="RS: (X: +0.00, Y: +0.00) Mag: 0.00", font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_tele_rs.pack(anchor="w")

        # Trigger Pressure Meters
        trig_box = tk.Frame(tele_frame, bg=BG_PANEL)
        trig_box.pack(fill=tk.X, pady=(0, 6))

        # LT Meter
        lt_box = tk.Frame(trig_box, bg=BG_PANEL)
        lt_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        self.lbl_lt_val = tk.Label(lt_box, text="LT: 0% (0)", font=FONT_STATS, bg=BG_PANEL, fg=TEXT_MUTED)
        self.lbl_lt_val.pack(anchor="w")
        self.prog_lt = ttk.Progressbar(lt_box, orient=tk.HORIZONTAL, length=100, mode="determinate")
        self.prog_lt.pack(fill=tk.X)

        # RT Meter
        rt_box = tk.Frame(trig_box, bg=BG_PANEL)
        rt_box.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(4, 0))
        self.lbl_rt_val = tk.Label(rt_box, text="RT: 0% (0)", font=FONT_STATS, bg=BG_PANEL, fg=TEXT_MUTED)
        self.lbl_rt_val.pack(anchor="w")
        self.prog_rt = ttk.Progressbar(rt_box, orient=tk.HORIZONTAL, length=100, mode="determinate")
        self.prog_rt.pack(fill=tk.X)

        # Rumble Test Subpanel
        rumble_box = tk.Frame(tele_frame, bg=BG_SURFACE, padx=8, pady=6)
        rumble_box.pack(fill=tk.X)

        tk.Label(rumble_box, text="Vibration Motors Test:", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=(0, 8))
        self.btn_rumble = tk.Button(
            rumble_box,
            text="📳 Pulse Motors",
            font=FONT_STATS,
            bg=BG_ACTIVE,
            fg=ACCENT_CYAN,
            relief=tk.FLAT,
            padx=8,
            pady=2,
            command=self.pulse_vibration
        )
        self.btn_rumble.pack(side=tk.LEFT)

        self.lbl_actual_hz = tk.Label(rumble_box, text="⚡ 0.0 Hz", font=FONT_CODE, bg=BG_SURFACE, fg=ACCENT_GOLD)
        self.lbl_actual_hz.pack(side=tk.RIGHT)

    def draw_controller_schematic(self):
        """Draws the Xbox One controller vector schematic onto the canvas."""
        c = self.canvas
        c.delete("all")
        self.controller_canvas_items.clear()

        cx = self.canvas_w / 2.0
        cy = 185.0

        # 1. Base Controller Silhouette (Handles and Center Bridge)
        # Handle left
        c.create_polygon(
            cx - 180, cy + 130,
            cx - 195, cy + 40,
            cx - 150, cy - 60,
            cx - 60, cy - 75,
            cx - 30, cy + 10,
            cx - 100, cy + 130,
            fill="#1c2128", outline=BORDER_COLOR, width=2, smooth=True
        )
        # Handle right
        c.create_polygon(
            cx + 180, cy + 130,
            cx + 195, cy + 40,
            cx + 150, cy - 60,
            cx + 60, cy - 75,
            cx + 30, cy + 10,
            cx + 100, cy + 130,
            fill="#1c2128", outline=BORDER_COLOR, width=2, smooth=True
        )
        # Center chassis bridge
        c.create_rectangle(
            cx - 110, cy - 75, cx + 110, cy + 60,
            fill="#21262d", outline="#30363d", width=2
        )

        # 2. Left and Right Triggers (LT / RT) at top
        lt_rect = c.create_rectangle(cx - 165, cy - 110, cx - 105, cy - 80, fill="#21262d", outline=BORDER_COLOR, width=2, tags="LT")
        c.create_text(cx - 135, cy - 95, text="LT", font=FONT_UI_BOLD, fill=TEXT_MUTED, tags="LT")
        self.controller_canvas_items["LT"] = lt_rect

        rt_rect = c.create_rectangle(cx + 105, cy - 110, cx + 165, cy - 80, fill="#21262d", outline=BORDER_COLOR, width=2, tags="RT")
        c.create_text(cx + 135, cy - 95, text="RT", font=FONT_UI_BOLD, fill=TEXT_MUTED, tags="RT")
        self.controller_canvas_items["RT"] = rt_rect

        # 3. Left and Right Bumpers (LB / RB)
        lb_rect = c.create_rectangle(cx - 160, cy - 75, cx - 75, cy - 50, fill="#30363d", outline=BORDER_COLOR, width=2, tags="LB")
        c.create_text(cx - 118, cy - 63, text="LB", font=FONT_UI_BOLD, fill=TEXT_PRIMARY, tags="LB")
        self.controller_canvas_items["LB"] = lb_rect

        rb_rect = c.create_rectangle(cx + 75, cy - 75, cx + 160, cy - 50, fill="#30363d", outline=BORDER_COLOR, width=2, tags="RB")
        c.create_text(cx + 118, cy - 63, text="RB", font=FONT_UI_BOLD, fill=TEXT_PRIMARY, tags="RB")
        self.controller_canvas_items["RB"] = rb_rect

        # 4. Center Xbox Guide Button
        guide_oval = c.create_oval(cx - 24, cy - 42, cx + 24, cy + 6, fill="#161b22", outline=ACCENT_GOLD, width=2, tags="Guide")
        c.create_text(cx, cy - 18, text="✕", font=("Segoe UI", 13, "bold"), fill=ACCENT_GOLD, tags="Guide")
        self.controller_canvas_items["Guide"] = guide_oval

        # 5. Back / View & Start / Menu Buttons
        back_rect = c.create_rectangle(cx - 58, cy - 18, cx - 34, cy - 2, fill="#30363d", outline=BORDER_COLOR, width=1, tags="Back")
        c.create_text(cx - 46, cy - 10, text="⧉", font=FONT_UI_BOLD, fill=TEXT_PRIMARY, tags="Back")
        self.controller_canvas_items["Back"] = back_rect

        start_rect = c.create_rectangle(cx + 34, cy - 18, cx + 58, cy - 2, fill="#30363d", outline=BORDER_COLOR, width=1, tags="Start")
        c.create_text(cx + 46, cy - 10, text="☰", font=FONT_UI_BOLD, fill=TEXT_PRIMARY, tags="Start")
        self.controller_canvas_items["Start"] = start_rect

        # 6. Left Thumbstick (Top-Left Position: cx - 95, cy + 5)
        self.ls_center = (cx - 95, cy + 5)
        c.create_oval(self.ls_center[0] - 38, self.ls_center[1] - 38, self.ls_center[0] + 38, self.ls_center[1] + 38, fill="#161b22", outline=BORDER_COLOR, width=2)
        # Thumbstick moving knob
        self.ls_knob = c.create_oval(self.ls_center[0] - 24, self.ls_center[1] - 24, self.ls_center[0] + 24, self.ls_center[1] + 24, fill="#30363d", outline=ACCENT_CYAN, width=2, tags="LS_Click")
        c.create_text(self.ls_center[0], self.ls_center[1], text="LS", font=FONT_STATS, fill=TEXT_PRIMARY, tags="LS_Click")
        self.controller_canvas_items["LS_Click"] = self.ls_knob

        # 7. Right Thumbstick (Bottom-Right Position: cx + 55, cy + 60)
        self.rs_center = (cx + 55, cy + 60)
        c.create_oval(self.rs_center[0] - 38, self.rs_center[1] - 38, self.rs_center[0] + 38, self.rs_center[1] + 38, fill="#161b22", outline=BORDER_COLOR, width=2)
        self.rs_knob = c.create_oval(self.rs_center[0] - 24, self.rs_center[1] - 24, self.rs_center[0] + 24, self.rs_center[1] + 24, fill="#30363d", outline=ACCENT_CYAN, width=2, tags="RS_Click")
        c.create_text(self.rs_center[0], self.rs_center[1], text="RS", font=FONT_STATS, fill=TEXT_PRIMARY, tags="RS_Click")
        self.controller_canvas_items["RS_Click"] = self.rs_knob

        # 8. D-Pad (Bottom-Left: cx - 55, cy + 60)
        dp_cx, dp_cy = cx - 55, cy + 60
        dp_up = c.create_rectangle(dp_cx - 10, dp_cy - 34, dp_cx + 10, dp_cy - 12, fill="#30363d", outline=BORDER_COLOR, width=1, tags="DPad_Up")
        dp_down = c.create_rectangle(dp_cx - 10, dp_cy + 12, dp_cx + 10, dp_cy + 34, fill="#30363d", outline=BORDER_COLOR, width=1, tags="DPad_Down")
        dp_left = c.create_rectangle(dp_cx - 34, dp_cy - 10, dp_cx - 12, dp_cy + 10, fill="#30363d", outline=BORDER_COLOR, width=1, tags="DPad_Left")
        dp_right = c.create_rectangle(dp_cx + 12, dp_cy - 10, dp_cx + 34, dp_cy + 10, fill="#30363d", outline=BORDER_COLOR, width=1, tags="DPad_Right")
        c.create_rectangle(dp_cx - 12, dp_cy - 12, dp_cx + 12, dp_cy + 12, fill="#21262d", outline="")

        self.controller_canvas_items["DPad_Up"] = dp_up
        self.controller_canvas_items["DPad_Down"] = dp_down
        self.controller_canvas_items["DPad_Left"] = dp_left
        self.controller_canvas_items["DPad_Right"] = dp_right

        # 9. Face Buttons Diamond (Top-Right: cx + 105, cy + 5)
        abxy_cx, abxy_cy = cx + 105, cy + 5
        btn_dist = 24
        btn_r = 13

        # Y (Top, Gold)
        y_oval = c.create_oval(abxy_cx - btn_r, abxy_cy - btn_dist - btn_r, abxy_cx + btn_r, abxy_cy - btn_dist + btn_r, fill="#21262d", outline=ACCENT_GOLD, width=2, tags="Y")
        c.create_text(abxy_cx, abxy_cy - btn_dist, text="Y", font=FONT_UI_BOLD, fill=ACCENT_GOLD, tags="Y")
        self.controller_canvas_items["Y"] = y_oval

        # A (Bottom, Green)
        a_oval = c.create_oval(abxy_cx - btn_r, abxy_cy + btn_dist - btn_r, abxy_cx + btn_r, abxy_cy + btn_dist + btn_r, fill="#21262d", outline=ACCENT_MINT, width=2, tags="A")
        c.create_text(abxy_cx, abxy_cy + btn_dist, text="A", font=FONT_UI_BOLD, fill=ACCENT_MINT, tags="A")
        self.controller_canvas_items["A"] = a_oval

        # X (Left, Blue)
        x_oval = c.create_oval(abxy_cx - btn_dist - btn_r, abxy_cy - btn_r, abxy_cx - btn_dist + btn_r, abxy_cy + btn_r, fill="#21262d", outline=ACCENT_CYAN, width=2, tags="X")
        c.create_text(abxy_cx - btn_dist, abxy_cy, text="X", font=FONT_UI_BOLD, fill=ACCENT_CYAN, tags="X")
        self.controller_canvas_items["X"] = x_oval

        # B (Right, Red)
        b_oval = c.create_oval(abxy_cx + btn_dist - btn_r, abxy_cy - btn_r, abxy_cx + btn_dist + btn_r, abxy_cy + btn_r, fill="#21262d", outline=ACCENT_CORAL, width=2, tags="B")
        c.create_text(abxy_cx + btn_dist, abxy_cy, text="B", font=FONT_UI_BOLD, fill=ACCENT_CORAL, tags="B")
        self.controller_canvas_items["B"] = b_oval

    def on_canvas_click(self, event):
        """Detect which controller element was clicked on canvas."""
        clicked_items = self.canvas.find_overlapping(event.x, event.y, event.x, event.y)
        for item_id in clicked_items:
            tags = self.canvas.gettags(item_id)
            for tag in tags:
                if tag in CONTROLLER_INPUTS:
                    self.select_input_for_edit(tag)
                    return

    # --------------------------------------------------------------------------
    # 3. RIGHT PANEL: TABBED WORKSTATION
    # --------------------------------------------------------------------------
    def build_right_workstation(self, parent: tk.Frame):
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Tab 1: Mappings Table & Quick Remap Editor
        tab_mappings = ttk.Frame(self.notebook)
        self.notebook.add(tab_mappings, text="⭐ Button Mappings")
        self.build_tab_mappings(tab_mappings)

        # Tab 2: Analog Sticks & Mouse Emulation
        tab_sticks = ttk.Frame(self.notebook)
        self.notebook.add(tab_sticks, text="🕹️ Thumbsticks & Mouse")
        self.build_tab_sticks(tab_sticks)

        # Tab 3: Profile Management
        tab_profiles = ttk.Frame(self.notebook)
        self.notebook.add(tab_profiles, text="📁 Profiles & Presets")
        self.build_tab_profiles(tab_profiles)

        # Tab 4: Console Log & Activity
        tab_logs = ttk.Frame(self.notebook)
        self.notebook.add(tab_logs, text="📋 Activity Log")
        self.build_tab_logs(tab_logs)

    # --------------------------------------------------------------------------
    # TAB 1: MAPPINGS & QUICK REMAP
    # --------------------------------------------------------------------------
    def build_tab_mappings(self, parent: ttk.Frame):
        # Top: Table of mappings
        table_frame = tk.Frame(parent, bg=BG_MAIN)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=4, pady=(4, 6))

        columns = ("input", "type", "target", "mode", "details")
        self.tree_mappings = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        self.tree_mappings.heading("input", text="Xbox Input")
        self.tree_mappings.heading("type", text="Type")
        self.tree_mappings.heading("target", text="Mapped Target (Key/Mouse)")
        self.tree_mappings.heading("mode", text="Mode")
        self.tree_mappings.heading("details", text="Extra Info")

        self.tree_mappings.column("input", width=140, anchor="w")
        self.tree_mappings.column("type", width=70, anchor="center")
        self.tree_mappings.column("target", width=160, anchor="w")
        self.tree_mappings.column("mode", width=80, anchor="center")
        self.tree_mappings.column("details", width=90, anchor="center")

        sb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_mappings.yview)
        self.tree_mappings.configure(yscrollcommand=sb.set)
        self.tree_mappings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree_mappings.bind("<<TreeviewSelect>>", self.on_tree_select)
        self.populate_mappings_table()

        # Bottom: Quick Remap Editor Box
        remap_box = tk.LabelFrame(parent, text=" ⚡ QUICK REMAP EDITOR ", font=FONT_SUBHEADER, bg=BG_SURFACE, fg=ACCENT_CYAN, padx=10, pady=8)
        remap_box.pack(fill=tk.X, padx=4, pady=(0, 4))

        row1 = tk.Frame(remap_box, bg=BG_SURFACE)
        row1.pack(fill=tk.X, pady=(0, 6))

        self.lbl_selected_title = tk.Label(row1, text="Selected: A Button", font=FONT_HEADER, bg=BG_SURFACE, fg=TEXT_PRIMARY)
        self.lbl_selected_title.pack(side=tk.LEFT, padx=(0, 15))

        # Big "Listen & Press Key" Button
        self.btn_listen_key = tk.Button(
            row1,
            text="⌨️ Press Key on Keyboard to Bind",
            font=FONT_UI_BOLD,
            bg=ACCENT_CYAN,
            fg="#0d1117",
            activebackground="#79b8ff",
            relief=tk.FLAT,
            padx=14,
            pady=4,
            cursor="hand2",
            command=self.start_listen_key
        )
        self.btn_listen_key.pack(side=tk.LEFT, padx=(0, 10))

        # Clear / Unbind Button
        btn_clear = tk.Button(
            row1,
            text="✖ Clear / Unbind",
            font=FONT_UI,
            bg=BG_ACTIVE,
            fg=ACCENT_CORAL,
            relief=tk.FLAT,
            padx=10,
            pady=4,
            command=self.clear_selected_mapping
        )
        btn_clear.pack(side=tk.LEFT)

        # Row 2: Manual Selectors & Mode
        row2 = tk.Frame(remap_box, bg=BG_SURFACE)
        row2.pack(fill=tk.X)

        tk.Label(row2, text="Or Select Key:", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=(0, 4))
        self.combo_key_var = tk.StringVar()
        self.cbo_keys = ttk.Combobox(
            row2,
            textvariable=self.combo_key_var,
            values=["(None)"] + InputSender.get_available_keys(),
            state="readonly",
            width=14,
            font=FONT_UI
        )
        self.cbo_keys.pack(side=tk.LEFT, padx=(0, 15))
        self.cbo_keys.bind("<<ComboboxSelected>>", self.on_manual_key_select)

        tk.Label(row2, text="Mouse Action:", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=(0, 4))
        self.combo_mouse_var = tk.StringVar()
        self.cbo_mouse = ttk.Combobox(
            row2,
            textvariable=self.combo_mouse_var,
            values=["(None)"] + InputSender.get_available_mouse_actions(),
            state="readonly",
            width=18,
            font=FONT_UI
        )
        self.cbo_mouse.pack(side=tk.LEFT, padx=(0, 15))
        self.cbo_mouse.bind("<<ComboboxSelected>>", self.on_manual_mouse_select)

        # Mode Selection (Normal, Turbo, Toggle)
        tk.Label(row2, text="Mode:", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=(0, 4))
        self.mode_var = tk.StringVar(value="normal")
        self.cbo_mode = ttk.Combobox(
            row2,
            textvariable=self.mode_var,
            values=["normal", "turbo", "toggle"],
            state="readonly",
            width=8,
            font=FONT_UI
        )
        self.cbo_mode.pack(side=tk.LEFT, padx=(0, 10))
        self.cbo_mode.bind("<<ComboboxSelected>>", self.on_mode_change)

        # Turbo Rate Slider
        self.frame_turbo = tk.Frame(row2, bg=BG_SURFACE)
        self.frame_turbo.pack(side=tk.LEFT)
        tk.Label(self.frame_turbo, text="Turbo Rate:", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_MUTED).pack(side=tk.LEFT, padx=(0, 4))
        self.turbo_val_lbl = tk.Label(self.frame_turbo, text="10 Hz", font=FONT_STATS, bg=BG_SURFACE, fg=ACCENT_GOLD, width=6)
        self.turbo_val_lbl.pack(side=tk.LEFT)
        self.slider_turbo = ttk.Scale(self.frame_turbo, from_=5, to=30, orient=tk.HORIZONTAL, length=90, command=self.on_turbo_slider)
        self.slider_turbo.set(10)
        self.slider_turbo.pack(side=tk.LEFT)

    def populate_mappings_table(self):
        """Refreshes all 24 inputs in the treeview."""
        # Remember selection
        selected_id = self.selected_input

        for item in self.tree_mappings.get_children():
            self.tree_mappings.delete(item)

        profile = self.profile_mgr.get_active_profile()
        mappings = profile.get("mappings", {})

        for inp in CONTROLLER_INPUTS:
            m = mappings.get(inp, {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10})
            display_name = INPUT_DISPLAY_NAMES.get(inp, inp)
            act_type = m.get("type", "none").upper()
            target = m.get("target", "") or "-"
            mode = m.get("mode", "normal").capitalize()
            details = f"{m.get('turbo_rate', 10)} Hz" if m.get("mode") == "turbo" else "-"

            self.tree_mappings.insert("", tk.END, iid=inp, values=(display_name, act_type, target, mode, details))

        if selected_id and self.tree_mappings.exists(selected_id):
            self.tree_mappings.selection_set(selected_id)
            self.tree_mappings.see(selected_id)

    def on_tree_select(self, event):
        sel = self.tree_mappings.selection()
        if sel:
            self.select_input_for_edit(sel[0], from_tree=True)

    def select_input_for_edit(self, input_name: str, from_tree: bool = False):
        """Highlights the selected input and updates the quick remap editor."""
        self.selected_input = input_name
        display_name = INPUT_DISPLAY_NAMES.get(input_name, input_name)
        self.lbl_selected_title.config(text=f"Selected: {display_name}")

        if not from_tree and self.tree_mappings.exists(input_name):
            self.tree_mappings.selection_set(input_name)
            self.tree_mappings.see(input_name)

        # Update controls in remap box
        profile = self.profile_mgr.get_active_profile()
        m = profile.get("mappings", {}).get(input_name, {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10})

        act_type = m.get("type", "none")
        target = m.get("target", "")
        mode = m.get("mode", "normal")
        turbo_rate = m.get("turbo_rate", 10)

        if act_type == "key":
            self.combo_key_var.set(target)
            self.combo_mouse_var.set("(None)")
        elif act_type == "mouse":
            self.combo_mouse_var.set(target)
            self.combo_key_var.set("(None)")
        else:
            self.combo_key_var.set("(None)")
            self.combo_mouse_var.set("(None)")

        self.mode_var.set(mode)
        self.slider_turbo.set(turbo_rate)
        self.turbo_val_lbl.config(text=f"{int(turbo_rate)} Hz")

    def start_listen_key(self):
        """Listens for the next physical keyboard press to bind to the selected input."""
        if self.is_listening_for_key:
            return

        self.is_listening_for_key = True
        self.btn_listen_key.config(text="🎯 PRESS ANY KEY NOW...", bg=ACCENT_GOLD, fg="#0d1117")
        self.root.bind("<Key>", self.on_key_captured)

    def on_key_captured(self, event):
        """Captures keyboard event for mapping."""
        self.root.unbind("<Key>")
        self.is_listening_for_key = False
        self.btn_listen_key.config(text="⌨️ Press Key on Keyboard to Bind", bg=ACCENT_CYAN, fg="#0d1117")

        # Map Tkinter keysym to our VK_DATABASE keys
        raw_key = event.keysym
        mapped_key = self._translate_keysym_to_key(raw_key)

        if mapped_key:
            self.apply_mapping_to_selected("key", mapped_key)
            self.log_message(f"Mapped {self.selected_input} -> Keyboard Key [{mapped_key}]")

    def _translate_keysym_to_key(self, keysym: str) -> Optional[str]:
        """Translates Tkinter keysym string into our standard key name."""
        k = keysym.capitalize()
        # Direct lookup
        if keysym.upper() in VK_DATABASE:
            return keysym.upper()
        if k in VK_DATABASE:
            return k

        alias_map = {
            "Return": "Enter",
            "Escape": "Escape",
            "BackSpace": "Backspace",
            "Shift_L": "LShift",
            "Shift_R": "RShift",
            "Control_L": "LCtrl",
            "Control_R": "RCtrl",
            "Alt_L": "LAlt",
            "Alt_R": "RAlt",
            "Win_L": "LWin",
            "Win_R": "RWin",
            "Caps_Lock": "CapsLock",
            "Num_Lock": "NumLock",
            "Scroll_Lock": "ScrollLock",
            "Prior": "PageUp",
            "Next": "PageDown",
            "space": "Space",
        }
        return alias_map.get(keysym, k if k in VK_DATABASE else None)

    def on_manual_key_select(self, event):
        key = self.combo_key_var.get()
        if key and key != "(None)":
            self.apply_mapping_to_selected("key", key)

    def on_manual_mouse_select(self, event):
        m_act = self.combo_mouse_var.get()
        if m_act and m_act != "(None)":
            self.apply_mapping_to_selected("mouse", m_act)

    def on_mode_change(self, event):
        mode = self.mode_var.get()
        profile = self.profile_mgr.get_active_profile()
        m = profile["mappings"].setdefault(self.selected_input, {})
        m["mode"] = mode
        self.engine.set_profile(profile)
        self.populate_mappings_table()
        self.save_config()

    def on_turbo_slider(self, val):
        rate = int(float(val))
        self.turbo_val_lbl.config(text=f"{rate} Hz")
        profile = self.profile_mgr.get_active_profile()
        m = profile["mappings"].setdefault(self.selected_input, {})
        m["turbo_rate"] = rate
        self.engine.set_profile(profile)

    def clear_selected_mapping(self):
        """Clears the mapping for the selected input."""
        self.apply_mapping_to_selected("none", "")
        self.log_message(f"Cleared mapping for {self.selected_input}")

    def apply_mapping_to_selected(self, act_type: str, target: str):
        """Commits mapping update to active profile and refreshes engine & UI."""
        profile = self.profile_mgr.get_active_profile()
        mode = self.mode_var.get()
        rate = int(self.slider_turbo.get())

        profile["mappings"][self.selected_input] = {
            "type": act_type,
            "target": target,
            "mode": mode,
            "turbo_rate": rate
        }

        # Update engine immediately
        self.engine.set_profile(profile)
        self.populate_mappings_table()
        self.select_input_for_edit(self.selected_input)
        self.save_config()

    # --------------------------------------------------------------------------
    # TAB 2: THUMBSTICKS & MOUSE EMULATION
    # --------------------------------------------------------------------------
    def build_tab_sticks(self, parent: ttk.Frame):
        container = tk.Frame(parent, bg=BG_MAIN)
        container.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        # Mode Selection Card
        card_modes = tk.LabelFrame(container, text=" 🕹️ THUMBSTICK OPERATING MODES ", font=FONT_SUBHEADER, bg=BG_SURFACE, fg=ACCENT_CYAN, padx=14, pady=10)
        card_modes.pack(fill=tk.X, pady=(0, 10))

        # Left Stick Mode
        row_ls = tk.Frame(card_modes, bg=BG_SURFACE)
        row_ls.pack(fill=tk.X, pady=4)
        tk.Label(row_ls, text="Left Stick Mode:", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=TEXT_PRIMARY, width=18, anchor="w").pack(side=tk.LEFT)
        self.ls_mode_var = tk.StringVar(value="directional")
        cbo_ls_mode = ttk.Combobox(row_ls, textvariable=self.ls_mode_var, values=["directional", "mouse", "disabled"], state="readonly", width=16)
        cbo_ls_mode.pack(side=tk.LEFT, padx=(0, 10))
        cbo_ls_mode.bind("<<ComboboxSelected>>", self.on_stick_mode_change)
        tk.Label(row_ls, text="(directional = 4-way keys e.g. WASD, mouse = cursor move)", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED).pack(side=tk.LEFT)

        # Right Stick Mode
        row_rs = tk.Frame(card_modes, bg=BG_SURFACE)
        row_rs.pack(fill=tk.X, pady=4)
        tk.Label(row_rs, text="Right Stick Mode:", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=TEXT_PRIMARY, width=18, anchor="w").pack(side=tk.LEFT)
        self.rs_mode_var = tk.StringVar(value="mouse")
        cbo_rs_mode = ttk.Combobox(row_rs, textvariable=self.rs_mode_var, values=["mouse", "directional", "disabled"], state="readonly", width=16)
        cbo_rs_mode.pack(side=tk.LEFT, padx=(0, 10))
        cbo_rs_mode.bind("<<ComboboxSelected>>", self.on_stick_mode_change)
        tk.Label(row_rs, text="(mouse = smooth cursor aim look, directional = Arrow keys)", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED).pack(side=tk.LEFT)

        # Mouse Aim Tuning Card
        card_mouse = tk.LabelFrame(container, text=" 🖱️ MOUSE CURSOR & SENSITIVITY TUNING ", font=FONT_SUBHEADER, bg=BG_SURFACE, fg=ACCENT_CYAN, padx=14, pady=10)
        card_mouse.pack(fill=tk.X, pady=(0, 10))

        # Mouse Speed Slider
        row_speed = tk.Frame(card_mouse, bg=BG_SURFACE)
        row_speed.pack(fill=tk.X, pady=4)
        tk.Label(row_speed, text="Cursor Sensitivity:", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=TEXT_PRIMARY, width=18, anchor="w").pack(side=tk.LEFT)
        self.lbl_speed_val = tk.Label(row_speed, text="16 px", font=FONT_STATS, bg=BG_SURFACE, fg=ACCENT_GOLD, width=6)
        self.lbl_speed_val.pack(side=tk.LEFT)
        self.scale_speed = ttk.Scale(row_speed, from_=4, to=40, orient=tk.HORIZONTAL, length=180, command=self.on_mouse_speed_slider)
        self.scale_speed.set(16)
        self.scale_speed.pack(side=tk.LEFT, padx=(0, 15))

        # Acceleration Curve
        tk.Label(row_speed, text="Curve:", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=TEXT_PRIMARY).pack(side=tk.LEFT, padx=(0, 4))
        self.curve_var = tk.StringVar(value="exponential")
        cbo_curve = ttk.Combobox(row_speed, textvariable=self.curve_var, values=["exponential", "linear"], state="readonly", width=14)
        cbo_curve.pack(side=tk.LEFT)
        cbo_curve.bind("<<ComboboxSelected>>", self.on_curve_change)

        # Deadzones Card
        card_dz = tk.LabelFrame(container, text=" 🎯 HARDWARE DEADZONES ", font=FONT_SUBHEADER, bg=BG_SURFACE, fg=ACCENT_CYAN, padx=14, pady=10)
        card_dz.pack(fill=tk.X)

        # Left Stick Deadzone
        row_ls_dz = tk.Frame(card_dz, bg=BG_SURFACE)
        row_ls_dz.pack(fill=tk.X, pady=4)
        tk.Label(row_ls_dz, text="Left Stick Deadzone:", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_PRIMARY, width=20, anchor="w").pack(side=tk.LEFT)
        self.lbl_ls_dz = tk.Label(row_ls_dz, text="7849", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED, width=8)
        self.lbl_ls_dz.pack(side=tk.LEFT)
        self.scale_ls_dz = ttk.Scale(row_ls_dz, from_=1000, to=20000, orient=tk.HORIZONTAL, length=200, command=self.on_ls_dz_slider)
        self.scale_ls_dz.set(7849)
        self.scale_ls_dz.pack(side=tk.LEFT)

        # Right Stick Deadzone
        row_rs_dz = tk.Frame(card_dz, bg=BG_SURFACE)
        row_rs_dz.pack(fill=tk.X, pady=4)
        tk.Label(row_rs_dz, text="Right Stick Deadzone:", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_PRIMARY, width=20, anchor="w").pack(side=tk.LEFT)
        self.lbl_rs_dz = tk.Label(row_rs_dz, text="8689", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED, width=8)
        self.lbl_rs_dz.pack(side=tk.LEFT)
        self.scale_rs_dz = ttk.Scale(row_rs_dz, from_=1000, to=20000, orient=tk.HORIZONTAL, length=200, command=self.on_rs_dz_slider)
        self.scale_rs_dz.set(8689)
        self.scale_rs_dz.pack(side=tk.LEFT)

        # Triggers Threshold
        row_trig_dz = tk.Frame(card_dz, bg=BG_SURFACE)
        row_trig_dz.pack(fill=tk.X, pady=4)
        tk.Label(row_trig_dz, text="Trigger Press Threshold:", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_PRIMARY, width=20, anchor="w").pack(side=tk.LEFT)
        self.lbl_trig_dz = tk.Label(row_trig_dz, text="30", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED, width=8)
        self.lbl_trig_dz.pack(side=tk.LEFT)
        self.scale_trig_dz = ttk.Scale(row_trig_dz, from_=5, to=150, orient=tk.HORIZONTAL, length=200, command=self.on_trig_dz_slider)
        self.scale_trig_dz.set(30)
        self.scale_trig_dz.pack(side=tk.LEFT)

        self.sync_stick_controls_from_profile()

    def sync_stick_controls_from_profile(self):
        """Loads thumbstick parameters from active profile."""
        p = self.profile_mgr.get_active_profile()
        self.ls_mode_var.set(p.get("left_stick_mode", "directional"))
        self.rs_mode_var.set(p.get("right_stick_mode", "mouse"))
        spd = p.get("mouse_speed", 16.0)
        self.scale_speed.set(spd)
        self.lbl_speed_val.config(text=f"{int(spd)} px")
        self.curve_var.set(p.get("mouse_curve", "exponential"))

        dz = p.get("deadzones", {})
        ls_dz = dz.get("left_stick", 7849)
        rs_dz = dz.get("right_stick", 8689)
        tr_dz = dz.get("triggers", 30)

        self.scale_ls_dz.set(ls_dz)
        self.lbl_ls_dz.config(text=str(int(ls_dz)))
        self.scale_rs_dz.set(rs_dz)
        self.lbl_rs_dz.config(text=str(int(rs_dz)))
        self.scale_trig_dz.set(tr_dz)
        self.lbl_trig_dz.config(text=str(int(tr_dz)))

    def on_stick_mode_change(self, event=None):
        p = self.profile_mgr.get_active_profile()
        p["left_stick_mode"] = self.ls_mode_var.get()
        p["right_stick_mode"] = self.rs_mode_var.get()
        self.engine.set_profile(p)
        self.save_config()
        self.log_message(f"Stick modes updated: Left={p['left_stick_mode']}, Right={p['right_stick_mode']}")

    def on_mouse_speed_slider(self, val):
        spd = float(val)
        self.lbl_speed_val.config(text=f"{int(spd)} px")
        p = self.profile_mgr.get_active_profile()
        p["mouse_speed"] = spd
        self.engine.set_profile(p)

    def on_curve_change(self, event=None):
        p = self.profile_mgr.get_active_profile()
        p["mouse_curve"] = self.curve_var.get()
        self.engine.set_profile(p)
        self.save_config()

    def on_ls_dz_slider(self, val):
        v = int(float(val))
        self.lbl_ls_dz.config(text=str(v))
        p = self.profile_mgr.get_active_profile()
        p.setdefault("deadzones", {})["left_stick"] = v
        self.engine.controller.left_deadzone = v

    def on_rs_dz_slider(self, val):
        v = int(float(val))
        self.lbl_rs_dz.config(text=str(v))
        p = self.profile_mgr.get_active_profile()
        p.setdefault("deadzones", {})["right_stick"] = v
        self.engine.controller.right_deadzone = v

    def on_trig_dz_slider(self, val):
        v = int(float(val))
        self.lbl_trig_dz.config(text=str(v))
        p = self.profile_mgr.get_active_profile()
        p.setdefault("deadzones", {})["triggers"] = v
        self.engine.controller.trigger_threshold = v

    # --------------------------------------------------------------------------
    # TAB 3: PROFILES MANAGER
    # --------------------------------------------------------------------------
    def build_tab_profiles(self, parent: ttk.Frame):
        container = tk.Frame(parent, bg=BG_MAIN)
        container.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

        # Profile Actions Toolbar
        tb = tk.Frame(container, bg=BG_SURFACE, padx=10, pady=8)
        tb.pack(fill=tk.X, pady=(0, 10))

        btn_new = tk.Button(tb, text="➕ New Profile", font=FONT_UI_BOLD, bg=BG_ACTIVE, fg=ACCENT_CYAN, relief=tk.FLAT, padx=10, pady=4, command=self.create_new_profile)
        btn_new.pack(side=tk.LEFT, padx=(0, 6))

        btn_clone = tk.Button(tb, text="📋 Duplicate Active", font=FONT_UI, bg=BG_ACTIVE, fg=TEXT_PRIMARY, relief=tk.FLAT, padx=10, pady=4, command=self.clone_active_profile)
        btn_clone.pack(side=tk.LEFT, padx=(0, 6))

        btn_rename = tk.Button(tb, text="✏️ Rename", font=FONT_UI, bg=BG_ACTIVE, fg=TEXT_PRIMARY, relief=tk.FLAT, padx=10, pady=4, command=self.rename_active_profile)
        btn_rename.pack(side=tk.LEFT, padx=(0, 6))

        btn_delete = tk.Button(tb, text="🗑️ Delete", font=FONT_UI, bg=BG_ACTIVE, fg=ACCENT_CORAL, relief=tk.FLAT, padx=10, pady=4, command=self.delete_active_profile)
        btn_delete.pack(side=tk.LEFT, padx=(0, 15))

        btn_export = tk.Button(tb, text="📤 Export JSON", font=FONT_UI, bg=BG_ACTIVE, fg=TEXT_PRIMARY, relief=tk.FLAT, padx=10, pady=4, command=self.export_profile)
        btn_export.pack(side=tk.LEFT, padx=(0, 6))

        btn_import = tk.Button(tb, text="📥 Import JSON", font=FONT_UI, bg=BG_ACTIVE, fg=TEXT_PRIMARY, relief=tk.FLAT, padx=10, pady=4, command=self.import_profile)
        btn_import.pack(side=tk.LEFT)

        # Profiles List Frame
        list_frame = tk.Frame(container, bg=BG_PANEL)
        list_frame.pack(fill=tk.BOTH, expand=True)

        self.listbox_profiles = tk.Listbox(
            list_frame,
            bg=BG_PANEL,
            fg=TEXT_PRIMARY,
            selectbackground=BG_ACTIVE,
            selectforeground=ACCENT_CYAN,
            font=FONT_HEADER,
            borderwidth=0,
            highlightthickness=0,
            activestyle="none"
        )
        self.listbox_profiles.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 0), pady=4)
        self.listbox_profiles.bind("<Double-Button-1>", self.on_profile_list_double_click)

        sb = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.listbox_profiles.yview)
        self.listbox_profiles.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        self.refresh_profiles_list()

    def refresh_profiles_list(self):
        self.listbox_profiles.delete(0, tk.END)
        for name in self.profile_mgr.list_profile_names():
            marker = "⭐ " if name == self.profile_mgr.active_profile_name else "   "
            self.listbox_profiles.insert(tk.END, f"{marker}{name}")

        self.cbo_profile["values"] = self.profile_mgr.list_profile_names()
        self.profile_var.set(self.profile_mgr.active_profile_name)

    def on_profile_list_double_click(self, event):
        sel = self.listbox_profiles.curselection()
        if sel:
            name = self.profile_mgr.list_profile_names()[sel[0]]
            self.switch_to_profile(name)

    def on_profile_dropdown_change(self, event):
        name = self.profile_var.get()
        self.switch_to_profile(name)

    def switch_to_profile(self, name: str):
        if self.profile_mgr.set_active_profile(name):
            p = self.profile_mgr.get_active_profile()
            self.engine.set_profile(p)
            self.refresh_profiles_list()
            self.populate_mappings_table()
            self.sync_stick_controls_from_profile()
            self.select_input_for_edit(self.selected_input)
            self.save_config()
            self.log_message(f"Switched to profile: '{name}'")

    def create_new_profile(self):
        from tkinter import simpledialog
        name = simpledialog.askstring("New Profile", "Enter name for new profile:", parent=self.root)
        if name and self.profile_mgr.create_profile(name):
            self.switch_to_profile(name)

    def clone_active_profile(self):
        curr = self.profile_mgr.active_profile_name
        new_name = f"{curr} (Copy)"
        if self.profile_mgr.create_profile(new_name, base_name=curr):
            self.switch_to_profile(new_name)

    def rename_active_profile(self):
        curr = self.profile_mgr.active_profile_name
        from tkinter import simpledialog
        new_name = simpledialog.askstring("Rename Profile", f"Enter new name for '{curr}':", parent=self.root, initialvalue=curr)
        if new_name and self.profile_mgr.rename_profile(curr, new_name):
            self.switch_to_profile(new_name)

    def delete_active_profile(self):
        curr = self.profile_mgr.active_profile_name
        if len(self.profile_mgr.list_profile_names()) <= 1:
            messagebox.showwarning("Warning", "Cannot delete the last remaining profile.", parent=self.root)
            return
        if messagebox.askyesno("Confirm Delete", f"Delete profile '{curr}'?", parent=self.root):
            self.profile_mgr.delete_profile(curr)
            self.switch_to_profile(self.profile_mgr.active_profile_name)

    def export_profile(self):
        curr = self.profile_mgr.active_profile_name
        filepath = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export Profile",
            defaultextension=".json",
            initialfile=f"{curr.lower().replace(' ', '_')}.json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        if filepath:
            if self.profile_mgr.export_profile_json(curr, filepath):
                messagebox.showinfo("Export Successful", f"Profile exported to:\n{filepath}", parent=self.root)
            else:
                messagebox.showerror("Export Failed", "Could not export profile.", parent=self.root)

    def import_profile(self):
        filepath = filedialog.askopenfilename(
            parent=self.root,
            title="Import Profile JSON",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        if filepath:
            name = self.profile_mgr.import_profile_json(filepath)
            if name:
                self.switch_to_profile(name)
                messagebox.showinfo("Import Successful", f"Imported profile: '{name}'", parent=self.root)
            else:
                messagebox.showerror("Import Failed", "Failed to parse profile JSON file.", parent=self.root)

    # --------------------------------------------------------------------------
    # TAB 4: CONSOLE LOG
    # --------------------------------------------------------------------------
    def build_tab_logs(self, parent: ttk.Frame):
        log_frame = tk.Frame(parent, bg=BG_MAIN)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Toolbar
        tb = tk.Frame(log_frame, bg=BG_MAIN)
        tb.pack(fill=tk.X, pady=(0, 4))
        tk.Label(tb, text="Real-Time Event Stream:", font=FONT_SUBHEADER, bg=BG_MAIN, fg=TEXT_MUTED).pack(side=tk.LEFT)
        btn_clr = tk.Button(tb, text="Clear Log", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_PRIMARY, relief=tk.FLAT, padx=8, pady=2, command=self.clear_log)
        btn_clr.pack(side=tk.RIGHT)

        # Text area
        text_container = tk.Frame(log_frame, bg=BG_PANEL)
        text_container.pack(fill=tk.BOTH, expand=True)

        self.txt_log = tk.Text(
            text_container,
            bg=BG_PANEL,
            fg=TEXT_PRIMARY,
            insertbackground=ACCENT_CYAN,
            font=FONT_CODE,
            wrap=tk.WORD,
            borderwidth=0,
            highlightthickness=0,
            state=tk.DISABLED
        )
        sb = ttk.Scrollbar(text_container, orient=tk.VERTICAL, command=self.txt_log.yview)
        self.txt_log.configure(yscrollcommand=sb.set)

        self.txt_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    def log_message(self, message: str, level: str = "INFO"):
        """Thread-safe logging method."""
        timestamp = time.strftime("%H:%M:%S")
        entry = f"[{timestamp}] [{level}] {message}\n"

        def _append():
            self.txt_log.config(state=tk.NORMAL)
            self.txt_log.insert(tk.END, entry)
            self.txt_log.see(tk.END)
            self.txt_log.config(state=tk.DISABLED)

        self.root.after(0, _append)

    def clear_log(self):
        self.txt_log.config(state=tk.NORMAL)
        self.txt_log.delete("1.0", tk.END)
        self.txt_log.config(state=tk.DISABLED)

    # --------------------------------------------------------------------------
    # 4. STATUS BAR
    # --------------------------------------------------------------------------
    def build_status_bar(self):
        status_bar = tk.Frame(self.root, bg=BG_SURFACE, height=26, highlightbackground=BORDER_COLOR, highlightthickness=1)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        status_bar.pack_propagate(False)

        self.lbl_status_engine = tk.Label(status_bar, text="Engine: Paused", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED)
        self.lbl_status_engine.pack(side=tk.LEFT, padx=12)

        self.lbl_status_profile = tk.Label(status_bar, text=f"Profile: {self.profile_mgr.active_profile_name}", font=FONT_STATS, bg=BG_SURFACE, fg=ACCENT_CYAN)
        self.lbl_status_profile.pack(side=tk.LEFT, padx=12)

        self.lbl_status_hotkey = tk.Label(status_bar, text="Hotkey: Press F9 to Toggle Mapping On / Off", font=FONT_STATS, bg=BG_SURFACE, fg=TEXT_MUTED)
        self.lbl_status_hotkey.pack(side=tk.RIGHT, padx=12)

    # ==========================================================================
    # ☆ ENGINE CONTROL & UI DISPATCH (60 FPS LOOP)
    # ==========================================================================
    def toggle_engine(self, force_state: Optional[bool] = None):
        """Toggle active controller mapping on/off."""
        if force_state is not None:
            new_active = force_state
        else:
            new_active = not self.engine.is_active()

        if new_active:
            if not self.engine._running:
                self.engine.start()
            else:
                self.engine.resume()
            self.btn_master_toggle.config(
                text="⏹ STOP MAPPING (F9)",
                bg="#da3633",
                activebackground="#f85149"
            )
            self.lbl_status_engine.config(text=f"Engine: Active ({self.engine.polling_rate_hz} Hz)", fg=ACCENT_MINT)
            self.log_message(f"Mapping ACTIVATED at {self.engine.polling_rate_hz} Hz polling rate.")
        else:
            self.engine.pause()
            self.btn_master_toggle.config(
                text="▶ START MAPPING (F9)",
                bg="#238636",
                activebackground="#2ea043"
            )
            self.lbl_status_engine.config(text="Engine: Paused", fg=TEXT_MUTED)
            self.log_message("Mapping PAUSED. Simulated inputs released.")

    def on_slot_change(self, event):
        slot_str = self.slot_var.get()
        slot_idx = int(slot_str.replace("Slot ", "")) - 1
        self.engine.set_controller_index(slot_idx)
        self.save_config()
        self.log_message(f"Switched controller slot to {slot_str} (Index {slot_idx})")

    def on_polling_rate_change(self, event):
        poll_str = self.poll_var.get()
        hz = int(poll_str.replace(" Hz", ""))
        self.engine.set_polling_rate(hz)
        self.save_config()
        self.log_message(f"Target polling rate set to {hz} Hz.")

    def _on_engine_ui_update(self, summary: Dict[str, Any]):
        """Called from the engine thread at ~60 Hz. Pushes to thread-safe queue."""
        try:
            self.ui_queue.put_nowait(summary)
        except queue.Full:
            pass

    def process_ui_queue(self):
        """Runs on main GUI thread every 16ms to render live visual feedback."""
        latest_summary = None
        while not self.ui_queue.empty():
            try:
                latest_summary = self.ui_queue.get_nowait()
            except queue.Empty:
                break

        if latest_summary:
            self.update_gui_telemetry(latest_summary)

        # Schedule next tick (~60 FPS)
        self.root.after(16, self.process_ui_queue)

    def update_gui_telemetry(self, s: Dict[str, Any]):
        """Applies live controller inputs to the schematic and labels."""
        connected = s["connected"]

        # Connection badge update
        if connected:
            slot_num = self.engine.controller_index + 1
            self.lbl_conn_status.config(
                text=f"● Connected (Xbox One Slot {slot_num})",
                bg="#1a472a",
                fg=ACCENT_MINT
            )
        else:
            self.lbl_conn_status.config(
                text="○ Disconnected (No Controller Detected)",
                bg=BG_SURFACE,
                fg=ACCENT_CORAL
            )

        # Telemetry Labels
        ls = s["left_stick"]
        rs = s["right_stick"]
        tr = s["triggers"]

        self.lbl_tele_ls.config(text=f"LS: (X: {ls['x']:+.2f}, Y: {ls['y']:+.2f}) Mag: {ls['magnitude']:.2f}")
        self.lbl_tele_rs.config(text=f"RS: (X: {rs['x']:+.2f}, Y: {rs['y']:+.2f}) Mag: {rs['magnitude']:.2f}")

        # Triggers progress bars
        raw_lt = tr.get("raw_LT", 0)
        raw_rt = tr.get("raw_RT", 0)
        pct_lt = int((raw_lt / 255.0) * 100)
        pct_rt = int((raw_rt / 255.0) * 100)

        self.prog_lt["value"] = pct_lt
        self.lbl_lt_val.config(text=f"LT: {pct_lt}% ({raw_lt})")

        self.prog_rt["value"] = pct_rt
        self.lbl_rt_val.config(text=f"RT: {pct_rt}% ({raw_rt})")

        # Measured Poll Rate
        actual_hz = s.get("actual_hz", 0.0)
        self.lbl_actual_hz.config(text=f"⚡ {actual_hz:.1f} Hz")

        # Update Controller Schematic Live Glow & Stick Movements
        pressed = s.get("pressed_inputs", set())

        # Update Stick Knob Offsets on Canvas
        c = self.canvas
        max_stick_px = 16.0
        # Left Stick Knob
        ls_px_x = self.ls_center[0] + (ls["x"] * max_stick_px)
        ls_px_y = self.ls_center[1] - (ls["y"] * max_stick_px)  # Invert Y for screen
        c.coords(self.ls_knob, ls_px_x - 24, ls_px_y - 24, ls_px_x + 24, ls_px_y + 24)

        # Right Stick Knob
        rs_px_x = self.rs_center[0] + (rs["x"] * max_stick_px)
        rs_px_y = self.rs_center[1] - (rs["y"] * max_stick_px)
        c.coords(self.rs_knob, rs_px_x - 24, rs_px_y - 24, rs_px_x + 24, rs_px_y + 24)

        # Highlight pressed buttons on schematic
        for inp_name, item_id in self.controller_canvas_items.items():
            is_down = inp_name in pressed
            if inp_name in ("A", "B", "X", "Y"):
                color_map = {"A": ACCENT_MINT, "B": ACCENT_CORAL, "X": ACCENT_CYAN, "Y": ACCENT_GOLD}
                base_color = color_map.get(inp_name, ACCENT_CYAN)
                c.itemconfig(item_id, fill=base_color if is_down else "#21262d")
            elif inp_name == "Guide":
                c.itemconfig(item_id, fill=ACCENT_GOLD if is_down else "#161b22")
            elif inp_name in ("LT", "RT"):
                c.itemconfig(item_id, fill=ACCENT_CYAN if is_down else "#21262d")
            else:
                c.itemconfig(item_id, fill=ACCENT_CYAN if is_down else "#30363d")

    def pulse_vibration(self):
        """Brief rumble vibration pulse on both motors for testing."""
        self.engine.controller.set_vibration(left_motor=0.8, right_motor=0.8)
        self.btn_rumble.config(text="📳 VIBRATING...", fg=ACCENT_GOLD)

        def _stop_vib():
            self.engine.controller.set_vibration(0.0, 0.0)
            self.btn_rumble.config(text="📳 Pulse Motors", fg=ACCENT_CYAN)

        self.root.after(400, _stop_vib)

    # ==========================================================================
    # ☆ SHORTCUTS & WINDOW CLOSE
    # ==========================================================================
    def bind_shortcuts(self):
        self.root.bind("<F9>", lambda e: self.toggle_engine())
        self.root.bind("<Control-s>", lambda e: self.save_config())

    def on_window_close(self):
        """Clean shutdown protocol."""
        self.engine.stop()
        self.save_config()
        self.root.destroy()


# ==============================================================================
# ☆ APPLICATION ENTRY POINT
# ==============================================================================
def main():
    root = tk.Tk()
    app = StellarKeymapperApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

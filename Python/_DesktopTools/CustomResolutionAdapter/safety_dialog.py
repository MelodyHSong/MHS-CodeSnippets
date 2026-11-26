# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: safety_dialog.py
# ☆ Description: Safe Resolution Test Modal with 15s Countdown & Automatic Black-Screen Fallback
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

# Color theme matching cosmic palette
BG_MAIN = "#0d1117"
BG_PANEL = "#161b22"
BG_SURFACE = "#21262d"
BORDER_COLOR = "#30363d"
TEXT_PRIMARY = "#e2e8f0"
TEXT_MUTED = "#8b949e"
ACCENT_CYAN = "#58a6ff"
ACCENT_GOLD = "#f2cc60"
ACCENT_MINT = "#7ee787"
ACCENT_CORAL = "#f85149"


class ResolutionSafetyModal:
    """
    Safety confirmation modal with a live countdown timer.
    Guarantees user will never be stranded with an unsupported resolution or black screen.
    """

    def __init__(
        self,
        parent: tk.Tk,
        mode_label: str,
        timeout_seconds: int = 15,
        on_keep: Optional[Callable[[], None]] = None,
        on_revert: Optional[Callable[[], None]] = None,
    ):
        self.parent = parent
        self.mode_label = mode_label
        self.timeout_seconds = timeout_seconds
        self.remaining = timeout_seconds
        self.on_keep = on_keep
        self.on_revert = on_revert
        self.confirmed = False
        self.timer_id: Optional[str] = None

        self.win = tk.Toplevel(parent)
        self.win.title("⚡ Resolution Test Confirmation")
        self.win.geometry("520x300")
        self.win.resizable(False, False)
        self.win.configure(bg=BG_MAIN)

        # Force window on top and grab focus
        self.win.attributes("-topmost", True)
        self.win.transient(parent)
        self.win.grab_set()

        # Center on screen
        self.center_window()

        self.build_ui()

        # Keyboard shortcuts
        self.win.bind("<Escape>", lambda e: self.do_revert())
        self.win.bind("<Return>", lambda e: self.do_keep())
        self.win.protocol("WM_DELETE_WINDOW", self.do_revert)

        # Start countdown tick
        self.tick()

    def center_window(self):
        self.win.update_idletasks()
        w = 520
        h = 300
        sw = self.win.winfo_screenwidth()
        sh = self.win.winfo_screenheight()
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        self.win.geometry(f"{w}x{h}+{x}+{y}")

    def build_ui(self):
        # Outer card frame
        card = tk.Frame(self.win, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        # Header Icon & Title
        header = tk.Frame(card, bg=BG_PANEL)
        header.pack(fill="x", padx=16, pady=(16, 8))

        lbl_icon = tk.Label(header, text="⚡", font=("Segoe UI", 22), bg=BG_PANEL, fg=ACCENT_GOLD)
        lbl_icon.pack(side="left", padx=(0, 10))

        title_box = tk.Frame(header, bg=BG_PANEL)
        title_box.pack(side="left", fill="both")

        lbl_title = tk.Label(
            title_box,
            text="Display Mode Test in Progress",
            font=("Segoe UI", 13, "bold"),
            bg=BG_PANEL,
            fg=TEXT_PRIMARY,
        )
        lbl_title.pack(anchor="w")

        lbl_desc = tk.Label(
            title_box,
            text="Verify your monitor displays the image correctly and cleanly.",
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXT_MUTED,
        )
        lbl_desc.pack(anchor="w")

        # Mode Badge Card
        mode_box = tk.Frame(card, bg=BG_SURFACE, highlightbackground=BORDER_COLOR, highlightthickness=1)
        mode_box.pack(fill="x", padx=16, pady=10)

        lbl_m = tk.Label(
            mode_box,
            text=f"Testing Mode:  {self.mode_label}",
            font=("Consolas", 11, "bold"),
            bg=BG_SURFACE,
            fg=ACCENT_CYAN,
            pady=8,
        )
        lbl_m.pack()

        # Countdown Display
        self.lbl_countdown = tk.Label(
            card,
            text=f"Reverting back in {self.remaining} seconds...",
            font=("Segoe UI", 11, "bold"),
            bg=BG_PANEL,
            fg=ACCENT_CORAL,
        )
        self.lbl_countdown.pack(pady=(4, 8))

        # Progress bar
        self.prog_canvas = tk.Canvas(card, height=6, bg=BG_SURFACE, highlightthickness=0)
        self.prog_canvas.pack(fill="x", padx=16, pady=(0, 16))
        self.update_progress_bar()

        # Button Bar
        btn_bar = tk.Frame(card, bg=BG_PANEL)
        btn_bar.pack(fill="x", padx=16, pady=(0, 16))

        self.btn_keep = tk.Button(
            btn_bar,
            text="✓ Keep Changes (Enter)",
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT_MINT,
            fg="#0d1117",
            activebackground="#9ff2a6",
            activeforeground="#0d1117",
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
            command=self.do_keep,
        )
        self.btn_keep.pack(side="left", expand=True, fill="x", padx=(0, 8))

        self.btn_revert = tk.Button(
            btn_bar,
            text="✗ Revert Now (Esc)",
            font=("Segoe UI", 10, "bold"),
            bg=BG_SURFACE,
            fg=ACCENT_CORAL,
            activebackground="#30363d",
            activeforeground=ACCENT_CORAL,
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
            command=self.do_revert,
        )
        self.btn_revert.pack(side="right", expand=True, fill="x", padx=(8, 0))

    def update_progress_bar(self):
        self.prog_canvas.delete("all")
        w = self.prog_canvas.winfo_width()
        if w <= 1:
            w = 480
        fraction = max(0.0, self.remaining / float(self.timeout_seconds))
        fill_w = int(w * fraction)
        # Gradient effect or solid coral
        self.prog_canvas.create_rectangle(0, 0, fill_w, 6, fill=ACCENT_CORAL, width=0)

    def tick(self):
        if self.confirmed:
            return

        if self.remaining <= 0:
            self.do_revert()
            return

        self.remaining -= 1
        sec_text = "seconds" if self.remaining != 1 else "second"
        self.lbl_countdown.config(text=f"Reverting back in {self.remaining} {sec_text}...")
        self.update_progress_bar()

        self.timer_id = self.win.after(1000, self.tick)

    def do_keep(self):
        self.confirmed = True
        if self.timer_id:
            self.win.after_cancel(self.timer_id)
        self.win.destroy()
        if self.on_keep:
            self.on_keep()

    def do_revert(self):
        self.confirmed = True
        if self.timer_id:
            self.win.after_cancel(self.timer_id)
        self.win.destroy()
        if self.on_revert:
            self.on_revert()

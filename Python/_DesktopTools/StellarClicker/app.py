# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: app.py
# ☆ Description: StellarClicker - Modern cosmic auto-clicker, rapid-fire key spammer, macro workstation & game assistant.
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import sys
import os
import json
import time
import math
import random
import queue
import threading
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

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
            import ctypes
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

# ==============================================================================
# ☆ COSMIC COLOR PALETTE & THEME TOKENS
# ==============================================================================
BG_MAIN = "#0d1117"          # Deep space obsidian
BG_PANEL = "#161b22"         # Surface / card background
BG_SURFACE = "#21262d"       # Elevated widget background
BG_ACTIVE = "#30363d"        # Hover / selected item
BORDER_COLOR = "#30363d"     # Panel rim border
BORDER_ACTIVE = "#58a6ff"    # Focused active border / Starlight cyan

TEXT_PRIMARY = "#e2e8f0"     # Starlight white
TEXT_MUTED = "#8b949e"       # Dust gray
TEXT_DIM = "#586069"         # Nebula shadow

ACCENT_CYAN = "#58a6ff"      # Starlight cyan
ACCENT_GOLD = "#f2cc60"      # Celestial star gold
ACCENT_MINT = "#7ee787"      # Status active / pulse green
ACCENT_CORAL = "#f85149"     # Alert / emergency stop red
ACCENT_PURPLE = "#bc8cff"    # Cosmic nebula purple

FONT_TITLE = ("Segoe UI", 12, "bold")
FONT_SUBTITLE = ("Segoe UI", 8)
FONT_HERO = ("Segoe UI", 11, "bold")
FONT_HEADER = ("Segoe UI", 10, "bold")
FONT_UI = ("Segoe UI", 9)
FONT_UI_BOLD = ("Segoe UI", 9, "bold")
FONT_CODE = ("Consolas", 9)
FONT_NUM = ("Consolas", 14, "bold")
FONT_NUM_SM = ("Consolas", 11, "bold")


# ==============================================================================
# ☆ WINDOWS HARDWARE INPUT & KERNEL ENGINE
# ==============================================================================
if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

    # Input event structures
    class MOUSEINPUT(ctypes.Structure):
        _fields_ = [
            ("dx", wintypes.LONG),
            ("dy", wintypes.LONG),
            ("mouseData", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_void_p),
        ]

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", wintypes.WORD),
            ("wScan", wintypes.WORD),
            ("dwFlags", wintypes.DWORD),
            ("time", wintypes.DWORD),
            ("dwExtraInfo", ctypes.c_void_p),
        ]

    class HARDWAREINPUT(ctypes.Structure):
        _fields_ = [
            ("uMsg", wintypes.DWORD),
            ("wParamL", wintypes.WORD),
            ("wParamH", wintypes.WORD),
        ]

    class _INPUTunion(ctypes.Union):
        _fields_ = [
            ("mi", MOUSEINPUT),
            ("ki", KEYBDINPUT),
            ("hi", HARDWAREINPUT),
        ]

    class INPUT(ctypes.Structure):
        _fields_ = [
            ("type", wintypes.DWORD),
            ("u", _INPUTunion),
        ]

    class POINT(ctypes.Structure):
        _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

    class RECT(ctypes.Structure):
        _fields_ = [
            ("left", wintypes.LONG),
            ("top", wintypes.LONG),
            ("right", wintypes.LONG),
            ("bottom", wintypes.LONG),
        ]

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

    # Windows user32 & kernel32 function bindings
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    winmm = ctypes.windll.winmm

    SendInput = user32.SendInput
    SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
    SendInput.restype = wintypes.UINT

    # Common Virtual Key Code mapping & Extended Keys
    VK_MAP = {
        "F1": 0x70, "F2": 0x71, "F3": 0x72, "F4": 0x73,
        "F5": 0x74, "F6": 0x75, "F7": 0x76, "F8": 0x77,
        "F9": 0x78, "F10": 0x79, "F11": 0x7A, "F12": 0x7B,
        "ESC": 0x1B, "ESCAPE": 0x1B, "SPACE": 0x20, "ENTER": 0x0D, "RETURN": 0x0D,
        "TAB": 0x09, "BACKSPACE": 0x08, "SHIFT": 0x10, "LSHIFT": 0xA0, "RSHIFT": 0xA1,
        "CTRL": 0x11, "LCTRL": 0xA2, "RCTRL": 0xA3, "CONTROL": 0x11,
        "ALT": 0x12, "LALT": 0xA4, "RALT": 0xA5, "CAPSLOCK": 0x14,
        "UP": 0x26, "DOWN": 0x28, "LEFT": 0x25, "RIGHT": 0x27,
        "INSERT": 0x2D, "DELETE": 0x2E, "HOME": 0x24, "END": 0x23,
        "PAGEUP": 0x21, "PAGEDOWN": 0x22, "PRIOR": 0x21, "NEXT": 0x22,
        "PAUSE": 0x13, "SCROLLLOCK": 0x91, "NUMLOCK": 0x90,
        "0": 0x30, "1": 0x31, "2": 0x32, "3": 0x33, "4": 0x34,
        "5": 0x35, "6": 0x36, "7": 0x37, "8": 0x38, "9": 0x39,
        "NUM0": 0x60, "NUM1": 0x61, "NUM2": 0x62, "NUM3": 0x63, "NUM4": 0x64,
        "NUM5": 0x65, "NUM6": 0x66, "NUM7": 0x67, "NUM8": 0x68, "NUM9": 0x69,
        "NUMPAD0": 0x60, "NUMPAD1": 0x61, "NUMPAD2": 0x62, "NUMPAD3": 0x63, "NUMPAD4": 0x64,
        "NUMPAD5": 0x65, "NUMPAD6": 0x66, "NUMPAD7": 0x67, "NUMPAD8": 0x68, "NUMPAD9": 0x69,
        "NUM+": 0x6B, "NUM-": 0x6D, "NUM*": 0x6A, "NUM/": 0x6F, "NUM.": 0x6E,
        "NUMPAD+": 0x6B, "NUMPAD-": 0x6D, "NUMPAD*": 0x6A, "NUMPAD/": 0x6F, "NUMPAD.": 0x6E,
        "A": 0x41, "B": 0x42, "C": 0x43, "D": 0x44, "E": 0x45,
        "F": 0x46, "G": 0x47, "H": 0x48, "I": 0x49, "J": 0x4A,
        "K": 0x4B, "L": 0x4C, "M": 0x4D, "N": 0x4E, "O": 0x4F,
        "P": 0x50, "Q": 0x51, "R": 0x52, "S": 0x53, "T": 0x54,
        "U": 0x55, "V": 0x56, "W": 0x57, "X": 0x58, "Y": 0x59,
        "Z": 0x5A,
        "`": 0xC0, "~": 0xC0, "TILDE": 0xC0, "BACKTICK": 0xC0, "GRAVE": 0xC0,
        "-": 0xBD, "_": 0xBD, "MINUS": 0xBD, "DASH": 0xBD, "HYPHEN": 0xBD,
        "=": 0xBB, "+": 0xBB, "EQUAL": 0xBB, "EQUALS": 0xBB, "PLUS": 0xBB,
        "[": 0xDB, "{": 0xDB, "LBRACKET": 0xDB, "BRACKET_LEFT": 0xDB, "BRACKETLEFT": 0xDB,
        "]": 0xDD, "}": 0xDD, "RBRACKET": 0xDD, "BRACKET_RIGHT": 0xDD, "BRACKETRIGHT": 0xDD,
        "\\": 0xDC, "|": 0xDC, "BACKSLASH": 0xDC, "PIPE": 0xDC,
        ";": 0xBA, ":": 0xBA, "SEMICOLON": 0xBA, "COLON": 0xBA,
        "'": 0xDE, '"': 0xDE, "QUOTE": 0xDE, "APOSTROPHE": 0xDE,
        ",": 0xBC, "<": 0xBC, "COMMA": 0xBC,
        ".": 0xBE, ">": 0xBE, "PERIOD": 0xBE, "DOT": 0xBE,
        "/": 0xBF, "?": 0xBF, "SLASH": 0xBF, "FORWARDSLASH": 0xBF,
    }

    EXTENDED_VKS = {
        0x26, 0x28, 0x25, 0x27,  # Up, Down, Left, Right
        0x2D, 0x2E, 0x24, 0x23,  # Insert, Delete, Home, End
        0x21, 0x22,              # PageUp, PageDown
        0xA1, 0xA3, 0xA5,        # RShift, RCtrl, RAlt
        0x5B, 0x5C,              # LWin, RWin
        0x6F, 0x90,              # NumDivide, NumLock
    }

    class WindowsInputEngine:
        """Hardware-level input dispatcher supporting both SendInput and driver fallbacks."""

        def __init__(self):
            self.timer_active = False
            self.held_keys = set()
            self.held_mouse_buttons = set()
            self.enable_high_res_timer(True)

        def enable_high_res_timer(self, enable=True):
            """Sets multimedia timer resolution to 1ms for sub-millisecond click precision."""
            try:
                if enable and not self.timer_active:
                    winmm.timeBeginPeriod(1)
                    self.timer_active = True
                elif not enable and self.timer_active:
                    winmm.timeEndPeriod(1)
                    self.timer_active = False
            except Exception:
                pass

        def get_cursor_pos(self):
            """Returns current mouse (X, Y) coordinate on Windows desktop."""
            pt = POINT()
            user32.GetCursorPos(ctypes.byref(pt))
            return int(pt.x), int(pt.y)

        def set_cursor_pos(self, x, y):
            """Warps cursor to absolute coordinates."""
            user32.SetCursorPos(int(x), int(y))

        def get_idle_seconds(self):
            """Returns idle time in seconds since user last moved mouse or pressed physical key."""
            lii = LASTINPUTINFO()
            lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
            if user32.GetLastInputInfo(ctypes.byref(lii)):
                millis = kernel32.GetTickCount() - lii.dwTime
                return max(0.0, millis / 1000.0)
            return 9999.0

        def is_key_down(self, vk):
            """Checks asynchronous physical key state."""
            return (user32.GetAsyncKeyState(int(vk)) & 0x8000) != 0

        def vk_from_name(self, key_name):
            """Resolves key string name to Virtual Key integer."""
            if not key_name:
                return None
            clean = str(key_name).strip()
            name = clean.upper()
            if name in VK_MAP:
                return VK_MAP[name]
            if clean in VK_MAP:
                return VK_MAP[clean]
            if len(name) == 1:
                if name.isalnum():
                    return ord(name)
                try:
                    res = user32.VkKeyScanW(ord(clean[0]))
                    if res != -1 and res != 0xFFFF:
                        return res & 0xFF
                except Exception:
                    pass
            return None

        def mouse_down(self, button="Left"):
            """Dispatches mouse down hardware event."""
            btn = button.lower()
            flags = 0
            mouse_data = 0
            if "left" in btn:
                flags = 0x0002  # MOUSEEVENTF_LEFTDOWN
                self.held_mouse_buttons.add("Left")
            elif "right" in btn:
                flags = 0x0008  # MOUSEEVENTF_RIGHTDOWN
                self.held_mouse_buttons.add("Right")
            elif "middle" in btn:
                flags = 0x0020  # MOUSEEVENTF_MIDDLEDOWN
                self.held_mouse_buttons.add("Middle")
            elif "4" in btn or "x1" in btn:
                flags = 0x0080  # MOUSEEVENTF_XDOWN
                mouse_data = 0x0001
                self.held_mouse_buttons.add("Mouse4")
            elif "5" in btn or "x2" in btn:
                flags = 0x0080  # MOUSEEVENTF_XDOWN
                mouse_data = 0x0002
                self.held_mouse_buttons.add("Mouse5")

            if flags:
                # Primary: mouse_event for instantaneous game injection
                user32.mouse_event(flags, 0, 0, mouse_data, 0)

        def mouse_up(self, button="Left"):
            """Dispatches mouse up hardware event."""
            btn = button.lower()
            flags = 0
            mouse_data = 0
            if "left" in btn:
                flags = 0x0004  # MOUSEEVENTF_LEFTUP
                self.held_mouse_buttons.discard("Left")
            elif "right" in btn:
                flags = 0x0010  # MOUSEEVENTF_RIGHTUP
                self.held_mouse_buttons.discard("Right")
            elif "middle" in btn:
                flags = 0x0040  # MOUSEEVENTF_MIDDLEUP
                self.held_mouse_buttons.discard("Middle")
            elif "4" in btn or "x1" in btn:
                flags = 0x0100  # MOUSEEVENTF_XUP
                mouse_data = 0x0001
                self.held_mouse_buttons.discard("Mouse4")
            elif "5" in btn or "x2" in btn:
                flags = 0x0100  # MOUSEEVENTF_XUP
                mouse_data = 0x0002
                self.held_mouse_buttons.discard("Mouse5")

            if flags:
                user32.mouse_event(flags, 0, 0, mouse_data, 0)

        def mouse_click(self, button="Left", click_type="Single"):
            """Executes full click sequence (Single, Double, or Triple)."""
            reps = 1
            if click_type == "Double":
                reps = 2
            elif click_type == "Triple":
                reps = 3

            for i in range(reps):
                self.mouse_down(button)
                time.sleep(0.003)
                self.mouse_up(button)
                if i < reps - 1:
                    time.sleep(0.02)

        def mouse_relative_move(self, dx, dy):
            """Dispatches relative hardware mouse motion for anti-AFK / camera nudges."""
            user32.mouse_event(0x0001, int(dx), int(dy), 0, 0)

        def get_scan_code(self, key_name):
            """Returns (vk, scan_code, is_extended) for a given key name."""
            vk = self.vk_from_name(key_name)
            if vk is None:
                return None, 0, False
            scan = user32.MapVirtualKeyW(vk, 0)
            is_ext = vk in EXTENDED_VKS
            return vk, scan, is_ext

        def key_down(self, key_name):
            """Dispatches physical hardware keystroke using scan codes for DirectX/DirectInput game registration."""
            k_lower = str(key_name).strip().lower()
            if k_lower in ("lmb", "left click", "left"):
                self.mouse_down("Left")
                return
            if k_lower in ("rmb", "right click", "right"):
                self.mouse_down("Right")
                return

            vk, scan, is_ext = self.get_scan_code(key_name)
            if vk is None:
                return

            ext_flag = 0x0001 if is_ext else 0

            # 1. Primary: Direct Hardware Scan Code injection via SendInput (KEYEVENTF_SCANCODE = 0x0008)
            # When KEYEVENTF_SCANCODE is set, games read the physical scan code directly from driver state.
            if scan != 0:
                inp = INPUT(type=1)
                inp.u.ki.wVk = 0
                inp.u.ki.wScan = scan
                inp.u.ki.dwFlags = 0x0008 | ext_flag
                inp.u.ki.time = 0
                inp.u.ki.dwExtraInfo = None
                SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

            # 2. Dual fallback: keybd_event with hardware scan code
            user32.keybd_event(vk, scan, ext_flag, 0)
            if scan != 0:
                user32.keybd_event(0, scan, 0x0008 | ext_flag, 0)

            self.held_keys.add(key_name)

        def key_up(self, key_name):
            """Dispatches hardware key release using scan codes."""
            k_lower = str(key_name).strip().lower()
            if k_lower in ("lmb", "left click", "left"):
                self.mouse_up("Left")
                return
            if k_lower in ("rmb", "right click", "right"):
                self.mouse_up("Right")
                return

            vk, scan, is_ext = self.get_scan_code(key_name)
            if vk is None:
                return

            ext_flag = 0x0001 if is_ext else 0

            # 1. Primary: Direct Hardware Scan Code release via SendInput (0x0008 | 0x0002)
            if scan != 0:
                inp = INPUT(type=1)
                inp.u.ki.wVk = 0
                inp.u.ki.wScan = scan
                inp.u.ki.dwFlags = 0x0008 | 0x0002 | ext_flag
                inp.u.ki.time = 0
                inp.u.ki.dwExtraInfo = None
                SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))

            # 2. Dual fallback: keybd_event release
            user32.keybd_event(vk, scan, 0x0002 | ext_flag, 0)
            if scan != 0:
                user32.keybd_event(0, scan, 0x0008 | 0x0002 | ext_flag, 0)

            self.held_keys.discard(key_name)

        def key_tap(self, key_name, hold_seconds=0.035):
            """Executes a full physical keystroke with realistic hold duration (35ms-45ms) for game registration."""
            self.key_down(key_name)
            time.sleep(max(0.025, hold_seconds))
            self.key_up(key_name)

        def release_all_held(self):
            """Emergency safety release for all held keys and mouse buttons."""
            for btn in list(self.held_mouse_buttons):
                self.mouse_up(btn)
            self.held_mouse_buttons.clear()

            for key in list(self.held_keys):
                self.key_up(key)
            self.held_keys.clear()

        def get_foreground_window(self):
            """Returns HWND of the currently active/focused window."""
            return user32.GetForegroundWindow()

        def get_window_title(self, hwnd):
            """Returns window title string."""
            if not hwnd or not user32.IsWindow(hwnd):
                return ""
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buf = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buf, length + 1)
                return buf.value.strip()
            return ""

        def get_window_rect(self, hwnd):
            """Returns (left, top, right, bottom) bounding rectangle of window."""
            if not hwnd or not user32.IsWindow(hwnd):
                return None
            rect = RECT()
            if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                return (rect.left, rect.top, rect.right, rect.bottom)
            return None

        def is_point_in_window(self, hwnd, x, y):
            """Checks if screen coordinate (x, y) is inside the given window rectangle."""
            bounds = self.get_window_rect(hwnd)
            if not bounds:
                return False
            left, top, right, bottom = bounds
            return left <= x <= right and top <= y <= bottom

        def get_window_at_point(self, x, y):
            """Returns (hwnd, title) of top-level window at coordinate (x, y)."""
            pt = POINT(int(x), int(y))
            hwnd = user32.WindowFromPoint(pt)
            while hwnd:
                parent = user32.GetParent(hwnd)
                if not parent:
                    break
                hwnd = parent
            title = self.get_window_title(hwnd)
            return hwnd, title

        def set_foreground_window(self, hwnd):
            """Brings specified window to foreground and restores if minimized."""
            if not hwnd or not user32.IsWindow(hwnd):
                return False
            try:
                if user32.IsIconic(hwnd):
                    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                else:
                    user32.ShowWindow(hwnd, 5)  # SW_SHOW

                fg_hwnd = user32.GetForegroundWindow()
                fg_tid = user32.GetWindowThreadProcessId(fg_hwnd, None)
                cur_tid = kernel32.GetCurrentThreadId()
                if fg_tid != cur_tid:
                    user32.AttachThreadInput(cur_tid, fg_tid, True)
                    user32.SetForegroundWindow(hwnd)
                    user32.BringWindowToTop(hwnd)
                    user32.AttachThreadInput(cur_tid, fg_tid, False)
                else:
                    user32.SetForegroundWindow(hwnd)
                    user32.BringWindowToTop(hwnd)
                return True
            except Exception:
                try:
                    user32.SetForegroundWindow(hwnd)
                    return True
                except Exception:
                    return False

        def enumerate_windows(self):
            """Returns list of (hwnd, title) for all currently visible top-level windows across all desktop displays."""
            windows = []
            seen_hwnds = set()

            def _enum(hwnd, lparam):
                if hwnd in seen_hwnds:
                    return True
                if user32.IsWindow(hwnd) and user32.IsWindowVisible(hwnd):
                    length = user32.GetWindowTextLengthW(hwnd)
                    if length > 0:
                        buf = ctypes.create_unicode_buffer(length + 1)
                        user32.GetWindowTextW(hwnd, buf, length + 1)
                        title = buf.value.strip()
                        if title:
                            rect = RECT()
                            if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                                w = rect.right - rect.left
                                h = rect.bottom - rect.top
                                if w > 30 and h > 30:
                                    ignore_titles = (
                                        "Program Manager", "Settings", "Windows Input Experience",
                                        "Setup", "Default IME", "MSCTFIME UI"
                                    )
                                    if title not in ignore_titles:
                                        seen_hwnds.add(hwnd)
                                        windows.append((hwnd, title))
                return True

            EnumProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
            enum_callback = EnumProc(_enum)

            # 1. Desktop windows from input desktop (multi-monitor games & interactive sessions)
            try:
                h_desk = user32.OpenInputDesktop(0, False, 0x0100)
                if h_desk:
                    user32.EnumDesktopWindows(h_desk, enum_callback, 0)
                    user32.CloseDesktop(h_desk)
            except Exception:
                pass

            # 2. Standard EnumWindows fallback to catch any remaining top-level windows
            try:
                user32.EnumWindows(enum_callback, 0)
            except Exception:
                pass

            return windows

        def find_window_by_title_substring(self, query):
            """Finds the first visible window whose title contains query (case-insensitive)."""
            q = query.lower().strip()
            if not q or q.startswith("🌐"):
                return None, ""
            for hwnd, title in self.enumerate_windows():
                if q in title.lower():
                    return hwnd, title
            return None, ""

        def clip_cursor(self, hwnd):
            """Confines mouse cursor movement inside the specified window bounds."""
            bounds = self.get_window_rect(hwnd)
            if bounds:
                rect = RECT(*bounds)
                user32.ClipCursor(ctypes.byref(rect))

        def release_cursor_clip(self):
            """Releases any active cursor clipping restrictions."""
            user32.ClipCursor(None)

        def cleanup(self):
            self.release_all_held()
            self.release_cursor_clip()
            self.enable_high_res_timer(False)

else:
    # Non-Windows stub fallbacks for safe imports
    class WindowsInputEngine:
        def __init__(self):
            self.held_keys = set()
            self.held_mouse_buttons = set()
        def get_cursor_pos(self): return (0, 0)
        def set_cursor_pos(self, x, y): pass
        def get_idle_seconds(self): return 9999.0
        def is_key_down(self, vk): return False
        def vk_from_name(self, key_name): return None
        def mouse_down(self, button="Left"): pass
        def mouse_up(self, button="Left"): pass
        def mouse_click(self, button="Left", click_type="Single"): pass
        def mouse_relative_move(self, dx, dy): pass
        def key_down(self, key_name): pass
        def key_up(self, key_name): pass
        def key_tap(self, key_name, hold_seconds=0.035): pass
        def release_all_held(self): pass
        def get_foreground_window(self): return 0
        def set_foreground_window(self, hwnd): return False
        def get_window_title(self, hwnd): return ""
        def get_window_rect(self, hwnd): return None
        def is_point_in_window(self, hwnd, x, y): return True
        def get_window_at_point(self, x, y): return (0, "")
        def enumerate_windows(self): return []
        def find_window_by_title_substring(self, query): return (None, "")
        def clip_cursor(self, hwnd): pass
        def release_cursor_clip(self): pass
        def cleanup(self): pass


# ==============================================================================
# ☆ SOUND & AUDIO CUES
# ==============================================================================
class AudioNotifier:
    """Non-blocking audio chime synthesizer using Windows system sounds."""
    def __init__(self, enabled=True):
        self.enabled = enabled

    def play_start(self):
        if not self.enabled or sys.platform != "win32":
            return
        def _sound():
            try:
                import winsound
                winsound.Beep(880, 60)
                winsound.Beep(1174, 80)
            except Exception:
                pass
        threading.Thread(target=_sound, daemon=True).start()

    def play_stop(self):
        if not self.enabled or sys.platform != "win32":
            return
        def _sound():
            try:
                import winsound
                winsound.Beep(988, 60)
                winsound.Beep(659, 80)
            except Exception:
                pass
        threading.Thread(target=_sound, daemon=True).start()

    def play_panic(self):
        if not self.enabled or sys.platform != "win32":
            return
        def _sound():
            try:
                import winsound
                winsound.Beep(1318, 50)
                time.sleep(0.03)
                winsound.Beep(880, 100)
            except Exception:
                pass
        threading.Thread(target=_sound, daemon=True).start()

    def play_blip(self):
        if not self.enabled or sys.platform != "win32":
            return
        def _sound():
            try:
                import winsound
                winsound.Beep(1046, 40)
            except Exception:
                pass
        threading.Thread(target=_sound, daemon=True).start()


# ==============================================================================
# ☆ GLOBAL HOTKEY DAEMON
# ==============================================================================
class GlobalHotkeyListener:
    """Low-overhead background daemon that queries GetAsyncKeyState without blocking."""
    def __init__(self, engine, on_toggle, on_pick, on_panic):
        self.engine = engine
        self.on_toggle = on_toggle
        self.on_pick = on_pick
        self.on_panic = on_panic
        self.running = False
        self.hotkey_toggle = "F6"
        self.hotkey_pick = "F7"
        self.hotkey_panic = "F8"
        self.prev_state = {}

    def set_hotkeys(self, toggle_key, pick_key, panic_key):
        self.hotkey_toggle = toggle_key
        self.hotkey_pick = pick_key
        self.hotkey_panic = panic_key

    def start(self):
        if not self.running:
            self.running = True
            threading.Thread(target=self._loop, daemon=True, name="StellarHotkeys").start()

    def stop(self):
        self.running = False

    def _loop(self):
        while self.running:
            try:
                self._check_key(self.hotkey_panic, self.on_panic)
                self._check_key(self.hotkey_toggle, self.on_toggle)
                self._check_key(self.hotkey_pick, self.on_pick)
            except Exception:
                pass
            time.sleep(0.015)

    def _check_key(self, key_name, callback):
        vk = self.engine.vk_from_name(key_name)
        if vk is None:
            return
        is_down = self.engine.is_key_down(vk)
        was_down = self.prev_state.get(vk, False)
        if is_down and not was_down:
            # Key pressed edge trigger
            if callback:
                callback()
        self.prev_state[vk] = is_down


# ==============================================================================
# ☆ STELLAR CLICKER MAIN APPLICATION
# ==============================================================================
class StellarClickerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("⭐ StellarClicker - Cosmic Auto-Clicker & Gaming Workstation")
        self.root.geometry("1040x720")
        self.root.minsize(740, 520)
        self.root.configure(bg=BG_MAIN)

        # Asset & Directory Paths
        self.app_dir = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        self.base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))

        # State Variables
        self.config_path = os.path.join(self.base_dir, "config.json")
        self.config = self.load_config()
        self.ui_queue = queue.Queue()

        # Engine & Utilities
        self.engine = WindowsInputEngine()
        self.audio = AudioNotifier(enabled=self.config.get("audio", {}).get("enabled", True))

        # Runtime Execution States
        self.is_active = False
        self.active_module_name = "Auto Clicker"  # Which module is armed
        self.active_worker_thread = None
        self.stop_worker_event = threading.Event()

        # Telemetry Metrics
        self.session_clicks = 0
        self.session_keys = 0
        self.session_start_time = None
        self.last_cursor_pos = (0, 0)

        # Overlay Mode Tracking
        self.is_overlay_mode = False
        self.saved_geometry = "1040x720"

        # Initialize Window Icon
        self.set_app_icon()

        # Build UI Structure
        self.build_ui()

        # Start Global Hotkey Listener
        hotkeys = self.config.get("hotkeys", {})
        self.hotkeys = GlobalHotkeyListener(
            self.engine,
            on_toggle=self.on_hotkey_toggle,
            on_pick=self.on_hotkey_pick,
            on_panic=self.on_hotkey_panic
        )
        self.hotkeys.set_hotkeys(
            hotkeys.get("toggle_active", "F6"),
            hotkeys.get("pick_coords", "F7"),
            hotkeys.get("panic_killswitch", "F8")
        )
        self.hotkeys.start()

        # Window Close Protocol
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)

        # Periodic UI Updates
        self.root.after(50, self.process_queue)
        self.root.after(100, self.update_telemetry_loop)

        # Apply saved Always On Top
        is_pinned = self.config.get("window", {}).get("always_on_top", False)
        self.root.wm_attributes("-topmost", is_pinned)
        self.always_on_top_var.set(is_pinned)

        self.log_message("StellarClicker workstation initialized. Ready for operations.", level="INFO")

    # ==========================================================================
    # ☆ CONFIG PERSISTENCE
    # ==========================================================================
    def load_config(self):
        default = {
            "app_name": "StellarClicker",
            "version": "1.0.0",
            "window": {"width": 1040, "height": 720, "always_on_top": False, "overlay_mode": False},
            "audio": {"enabled": True, "chimes": True},
            "hotkeys": {"toggle_active": "F6", "pick_coords": "F7", "panic_killswitch": "F8"},
            "clicker": {
                "mode": "cps", "cps": 15, "interval_ms": 66,
                "button": "Left", "click_type": "Single",
                "location_mode": "cursor", "target_x": 960, "target_y": 540,
                "repeat_mode": "infinite", "repeat_count": 100,
                "humanize_jitter": True, "jitter_percent": 12
            },
            "spammer": {
                "key": "E", "mode": "toggle", "cps": 12, "interval_ms": 80,
                "humanize_jitter": True, "jitter_percent": 10
            },
            "hold_lock": {"target": "Left Click", "custom_key": "W"},
            "macros": {
                "active_profile": "RPG Skill Rotation", "loop_count": 0,
                "profiles": {
                    "RPG Skill Rotation": [
                        {"action": "key_tap", "param": "1", "desc": "Cast Skill 1"},
                        {"action": "delay", "param": "250", "desc": "Wait 250ms"},
                        {"action": "key_tap", "param": "2", "desc": "Cast Skill 2"},
                        {"action": "delay", "param": "250", "desc": "Wait 250ms"},
                        {"action": "mouse_click", "param": "Left", "desc": "Attack (LMB)"},
                        {"action": "delay", "param": "400", "desc": "Cooldown"}
                    ]
                }
            },
            "anti_afk": {
                "interval_sec": 45, "jitter_sec": 10,
                "action_wiggle": True, "action_jump": False, "action_walk_step": False,
                "pause_on_user_activity": True
            },
            "window_lock": {
                "enabled": False,
                "target_title": "",
                "pause_on_unfocus": True,
                "pause_on_outside": True,
                "confine_cursor": False
            }
        }
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    for k, v in default.items():
                        if k not in loaded:
                            loaded[k] = v
                    return loaded
            except Exception:
                pass
        return default

    def save_config(self):
        try:
            # Sync UI state to config dict
            self.config["window"]["always_on_top"] = bool(self.always_on_top_var.get())
            self.config["audio"]["enabled"] = bool(self.audio_enabled_var.get())

            # Hotkeys
            self.config["hotkeys"]["toggle_active"] = self.hk_toggle_var.get()
            self.config["hotkeys"]["pick_coords"] = self.hk_pick_var.get()
            self.config["hotkeys"]["panic_killswitch"] = self.hk_panic_var.get()

            # Clicker
            c = self.config["clicker"]
            c["mode"] = self.click_speed_mode_var.get()
            c["cps"] = int(self.click_cps_var.get())
            c["interval_ms"] = int(self.click_interval_var.get())
            c["button"] = self.click_button_var.get()
            c["click_type"] = self.click_type_var.get()
            c["location_mode"] = self.click_loc_mode_var.get()
            c["target_x"] = int(self.click_x_var.get() or 0)
            c["target_y"] = int(self.click_y_var.get() or 0)
            c["repeat_mode"] = self.click_repeat_mode_var.get()
            c["repeat_count"] = int(self.click_repeat_count_var.get() or 100)
            c["humanize_jitter"] = bool(self.click_jitter_var.get())
            c["jitter_percent"] = int(self.click_jitter_pct_var.get())

            # Spammer
            s = self.config["spammer"]
            s["key"] = self.spam_key_var.get()
            s["mode"] = self.spam_mode_var.get()
            s["cps"] = int(self.spam_cps_var.get())
            s["humanize_jitter"] = bool(self.spam_jitter_var.get())

            # Anti-AFK
            a = self.config["anti_afk"]
            a["interval_sec"] = int(self.afk_interval_var.get())
            a["jitter_sec"] = int(self.afk_jitter_var.get())
            a["action_wiggle"] = bool(self.afk_wiggle_var.get())
            a["action_jump"] = bool(self.afk_jump_var.get())
            a["action_walk_step"] = bool(self.afk_walk_var.get())
            a["pause_on_user_activity"] = bool(self.afk_smart_var.get())

            # Target Window Lock
            if "window_lock" not in self.config:
                self.config["window_lock"] = {}
            wl = self.config["window_lock"]
            wl["enabled"] = bool(self.winlock_enabled_var.get())
            wl["target_title"] = self.winlock_target_var.get()
            wl["pause_on_unfocus"] = bool(self.winlock_pause_unfocused_var.get())
            wl["pause_on_outside"] = bool(self.winlock_pause_outside_var.get())
            wl["confine_cursor"] = bool(self.winlock_clip_cursor_var.get())

            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            self.log_message(f"Error saving config: {e}", level="WARN")

    def set_app_icon(self):
        candidates = [
            os.path.join(self.app_dir, "assets", "app_icon.ico"),
            os.path.join(self.base_dir, "assets", "app_icon.ico"),
        ]
        for icon_path in candidates:
            if os.path.exists(icon_path):
                try:
                    self.root.iconbitmap(icon_path)
                    break
                except Exception:
                    pass

    # ==========================================================================
    # ☆ GUI ARCHITECTURE & STYLING
    # ==========================================================================
    def build_ui(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # TTK Color & Element Styling
        self.style.configure(
            "Cosmic.TNotebook",
            background=BG_MAIN,
            borderwidth=0
        )
        self.style.configure(
            "Cosmic.TNotebook.Tab",
            background=BG_SURFACE,
            foreground=TEXT_PRIMARY,
            padding=[16, 7],
            font=FONT_UI_BOLD,
            borderwidth=0
        )
        self.style.map(
            "Cosmic.TNotebook.Tab",
            background=[("selected", BG_PANEL), ("active", BG_ACTIVE)],
            foreground=[("selected", ACCENT_CYAN), ("active", TEXT_PRIMARY)]
        )

        self.style.configure(
            "Cosmic.TProgressbar",
            troughcolor=BG_PANEL,
            background=ACCENT_CYAN,
            lightcolor=ACCENT_CYAN,
            darkcolor=ACCENT_CYAN,
            bordercolor=BORDER_COLOR,
            thickness=6
        )

        # Treeview styling for Macro Sequences
        self.style.configure(
            "Cosmic.Treeview",
            background=BG_PANEL,
            foreground=TEXT_PRIMARY,
            fieldbackground=BG_PANEL,
            rowheight=26,
            font=FONT_CODE,
            borderwidth=0
        )
        self.style.map(
            "Cosmic.Treeview",
            background=[("selected", BG_ACTIVE)],
            foreground=[("selected", ACCENT_CYAN)]
        )
        self.style.configure(
            "Cosmic.Treeview.Heading",
            background=BG_SURFACE,
            foreground=ACCENT_GOLD,
            font=FONT_UI_BOLD,
            borderwidth=1,
            relief="flat"
        )

        # Combobox styling
        self.style.configure(
            "TCombobox",
            fieldbackground=BG_SURFACE,
            background=BG_ACTIVE,
            foreground=TEXT_PRIMARY,
            darkcolor=BORDER_COLOR,
            lightcolor=BORDER_COLOR,
            selectbackground=BG_ACTIVE,
            selectforeground=ACCENT_CYAN
        )

        # Variables Initialization
        self.init_variables()

        # Two Main Containers: Full View vs Mini HUD
        self.full_container = tk.Frame(self.root, bg=BG_MAIN)
        self.full_container.pack(fill="both", expand=True)

        self.hud_container = tk.Frame(self.root, bg=BG_MAIN)
        # hud_container packed only when in overlay mode

        # Build Full Interface Components
        self.build_header(self.full_container)
        self.build_tabs(self.full_container)
        self.build_footer(self.full_container)

        # Build Compact Mini HUD Components
        self.build_mini_hud()

    def init_variables(self):
        # General toggles
        self.always_on_top_var = tk.BooleanVar(value=self.config.get("window", {}).get("always_on_top", False))
        self.audio_enabled_var = tk.BooleanVar(value=self.config.get("audio", {}).get("enabled", True))

        # Hotkeys
        hk = self.config.get("hotkeys", {})
        self.hk_toggle_var = tk.StringVar(value=hk.get("toggle_active", "F6"))
        self.hk_pick_var = tk.StringVar(value=hk.get("pick_coords", "F7"))
        self.hk_panic_var = tk.StringVar(value=hk.get("panic_killswitch", "F8"))

        # Clicker settings
        c = self.config.get("clicker", {})
        self.click_speed_mode_var = tk.StringVar(value=c.get("mode", "cps"))
        self.click_cps_var = tk.IntVar(value=c.get("cps", 15))
        self.click_interval_var = tk.IntVar(value=c.get("interval_ms", 66))
        self.click_button_var = tk.StringVar(value=c.get("button", "Left"))
        self.click_type_var = tk.StringVar(value=c.get("click_type", "Single"))
        self.click_loc_mode_var = tk.StringVar(value=c.get("location_mode", "cursor"))
        self.click_x_var = tk.StringVar(value=str(c.get("target_x", 960)))
        self.click_y_var = tk.StringVar(value=str(c.get("target_y", 540)))
        self.click_repeat_mode_var = tk.StringVar(value=c.get("repeat_mode", "infinite"))
        self.click_repeat_count_var = tk.StringVar(value=str(c.get("repeat_count", 100)))
        self.click_jitter_var = tk.BooleanVar(value=c.get("humanize_jitter", True))
        self.click_jitter_pct_var = tk.IntVar(value=c.get("jitter_percent", 12))

        # Key Spammer settings
        s = self.config.get("spammer", {})
        self.spam_key_var = tk.StringVar(value=s.get("key", "E"))
        self.spam_mode_var = tk.StringVar(value=s.get("mode", "toggle"))
        self.spam_cps_var = tk.IntVar(value=s.get("cps", 12))
        self.spam_jitter_var = tk.BooleanVar(value=s.get("humanize_jitter", True))

        # Hold Lock settings
        h = self.config.get("hold_lock", {})
        self.hold_target_var = tk.StringVar(value=h.get("target", "Left Click"))
        self.hold_custom_key_var = tk.StringVar(value=h.get("custom_key", "W"))

        # Macro settings
        m = self.config.get("macros", {})
        self.macro_profiles = m.get("profiles", {})
        self.macro_profile_var = tk.StringVar(value=m.get("active_profile", "RPG Skill Rotation"))
        self.macro_loop_count_var = tk.IntVar(value=m.get("loop_count", 0))

        # Anti-AFK settings
        a = self.config.get("anti_afk", {})
        self.afk_interval_var = tk.IntVar(value=a.get("interval_sec", 45))
        self.afk_jitter_var = tk.IntVar(value=a.get("jitter_sec", 10))
        self.afk_wiggle_var = tk.BooleanVar(value=a.get("action_wiggle", True))
        self.afk_jump_var = tk.BooleanVar(value=a.get("action_jump", False))
        self.afk_walk_var = tk.BooleanVar(value=a.get("action_walk_step", False))
        self.afk_smart_var = tk.BooleanVar(value=a.get("pause_on_user_activity", True))

        # Target Window Lock settings
        wl = self.config.get("window_lock", {})
        default_target = wl.get("target_title", "Roblox")
        if not default_target:
            default_target = "🌐 All Windows (Global / Any Application)"
        self.winlock_enabled_var = tk.BooleanVar(value=wl.get("enabled", True if default_target != "🌐 All Windows (Global / Any Application)" else False))
        self.winlock_target_var = tk.StringVar(value=default_target)
        self.winlock_pause_unfocused_var = tk.BooleanVar(value=wl.get("pause_on_unfocus", True))
        self.winlock_pause_outside_var = tk.BooleanVar(value=wl.get("pause_on_outside", True))
        self.winlock_clip_cursor_var = tk.BooleanVar(value=wl.get("confine_cursor", False))
        self.winlock_target_hwnd = None
        self.is_paused_by_window_lock = False
        self.is_picking_window = False

    # ==========================================================================
    # ☆ HEADER SECTION
    # ==========================================================================
    def build_header(self, parent):
        header = tk.Frame(parent, bg=BG_MAIN, padx=18, pady=12)
        header.pack(fill="x")

        # Left: Cosmic Title and Subtitle
        title_box = tk.Frame(header, bg=BG_MAIN)
        title_box.pack(side="left")

        lbl_title = tk.Label(
            title_box,
            text="⭐ STELLAR CLICKER",
            font=FONT_TITLE,
            fg=TEXT_PRIMARY,
            bg=BG_MAIN,
            anchor="w"
        )
        lbl_title.pack(anchor="w")

        lbl_sub = tk.Label(
            title_box,
            text="CASSIOPEIA STUDIOS • PRECISION GAMING WORKSTATION & HARDWARE MACRO UTILITY",
            font=FONT_SUBTITLE,
            fg=ACCENT_CYAN,
            bg=BG_MAIN,
            anchor="w"
        )
        lbl_sub.pack(anchor="w")

        # Right: Quick Controls & Status Pill
        controls_box = tk.Frame(header, bg=BG_MAIN)
        controls_box.pack(side="right")

        # Overlay Mode Switch Button
        self.btn_hud_toggle = tk.Button(
            controls_box,
            text="🪟 Mini HUD",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=TEXT_PRIMARY,
            activebackground=BG_ACTIVE,
            activeforeground=ACCENT_CYAN,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.toggle_overlay_mode
        )
        self.btn_hud_toggle.pack(side="left", padx=4)

        # Pin On Top Toggle Button
        self.btn_pin = tk.Button(
            controls_box,
            text="📌 Pin Top",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            activebackground=BG_ACTIVE,
            activeforeground=TEXT_PRIMARY,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            command=self.toggle_always_on_top
        )
        self.btn_pin.pack(side="left", padx=4)

        # Emergency Panic Stop Button
        self.btn_panic = tk.Button(
            controls_box,
            text=f"🛑 PANIC ({self.hk_panic_var.get()})",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=ACCENT_CORAL,
            activebackground=ACCENT_CORAL,
            activeforeground="#ffffff",
            bd=1,
            highlightbackground=ACCENT_CORAL,
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.emergency_stop
        )
        self.btn_panic.pack(side="left", padx=(6, 10))

        # Status Pill Badge
        self.status_pill = tk.Label(
            controls_box,
            text="● IDLE",
            font=FONT_UI_BOLD,
            bg=BG_SURFACE,
            fg=TEXT_MUTED,
            padx=12,
            pady=5,
            relief="solid",
            bd=1
        )
        self.status_pill.pack(side="left")

    # ==========================================================================
    # ☆ NOTEBOOK / TABS
    # ==========================================================================
    def build_tabs(self, parent):
        self.notebook = ttk.Notebook(parent, style="Cosmic.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 8))

        # Tab 1: Auto Clicker
        self.tab_clicker = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_clicker, text="⚡ Auto Clicker")
        self.build_tab_clicker(self.tab_clicker)

        # Tab 2: Key Spammer
        self.tab_spammer = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_spammer, text="🎯 Key Spammer")
        self.build_tab_spammer(self.tab_spammer)

        # Tab 3: Hold Lock
        self.tab_hold = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_hold, text="🔒 Hold Lock")
        self.build_tab_hold(self.tab_hold)

        # Tab 4: Macro Sequences
        self.tab_macros = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_macros, text="📜 Macro Studio")
        self.build_tab_macros(self.tab_macros)

        # Tab 5: Anti-AFK Assistant
        self.tab_afk = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_afk, text="🛡️ Anti-AFK")
        self.build_tab_afk(self.tab_afk)

        # Tab 6: Hotkeys & Settings
        self.tab_settings = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_settings, text="⚙️ Settings")
        self.build_tab_settings(self.tab_settings)

        # Track notebook tab changes
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)

    def on_tab_changed(self, event):
        try:
            if not self.notebook.winfo_exists():
                return
            idx = self.notebook.index("current")
            tab_names = ["Auto Clicker", "Key Spammer", "Hold Lock", "Macro Studio", "Anti-AFK", "Settings"]
            if 0 <= idx < len(tab_names):
                self.active_module_name = tab_names[idx]
                if hasattr(self, 'lbl_hud_module') and self.lbl_hud_module.winfo_exists():
                    self.lbl_hud_module.config(text=f"Active Module: {self.active_module_name}")
        except Exception:
            pass

    # ==========================================================================
    # ☆ TAB 1: AUTO CLICKER
    # ==========================================================================
    def build_tab_clicker(self, parent):
        content = tk.Frame(parent, bg=BG_MAIN, padx=14, pady=10)
        content.pack(fill="both", expand=True)

        # Left Column: Configuration Cards
        left_col = tk.Frame(content, bg=BG_MAIN)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))

        # Card 1: Target Program / Active Window Assignment (Anti-Outside Click)
        card_winlock = self.create_card(left_col, "🪟 Target Program / Active Window Assignment")

        tk.Label(
            card_winlock,
            text="Assign the specific game or program to lock clicking to. Prevents clicks from leaking into other monitors (e.g. VRChat).",
            font=FONT_SUBTITLE, fg=TEXT_MUTED, bg=BG_PANEL
        ).pack(anchor="w", pady=(0, 6))

        win_select_row = tk.Frame(card_winlock, bg=BG_PANEL)
        win_select_row.pack(fill="x", pady=2)

        tk.Label(
            win_select_row, text="Target Program:", font=FONT_UI_BOLD,
            fg=ACCENT_GOLD, bg=BG_PANEL
        ).pack(side="left")

        self.cbo_winlock_target = ttk.Combobox(
            win_select_row, textvariable=self.winlock_target_var,
            width=26
        )
        self.cbo_winlock_target.pack(side="left", padx=8, fill="x", expand=True)
        self.cbo_winlock_target.bind("<<ComboboxSelected>>", self.on_winlock_combobox_selected)
        self.cbo_winlock_target.bind("<KeyRelease>", self.on_winlock_target_typed)
        self.cbo_winlock_target.bind("<Button-1>", lambda e: self.refresh_window_list())

        self.btn_refresh_windows = tk.Button(
            win_select_row, text="🔄 Refresh", font=FONT_CODE,
            bg=BG_SURFACE, fg=ACCENT_CYAN, activebackground=BG_ACTIVE,
            activeforeground=TEXT_PRIMARY, bd=0, padx=8, pady=2, cursor="hand2",
            command=self.refresh_window_list
        )
        self.btn_refresh_windows.pack(side="left", padx=2)

        self.btn_pick_window = tk.Button(
            win_select_row, text="🎯 Grab Active (3s)", font=FONT_UI_BOLD,
            bg=BG_SURFACE, fg=ACCENT_GOLD, activebackground=BG_ACTIVE,
            activeforeground=TEXT_PRIMARY, bd=0, padx=8, pady=2, cursor="hand2",
            command=self.start_pick_window
        )
        self.btn_pick_window.pack(side="left", padx=2)

        self.btn_focus_window = tk.Button(
            win_select_row, text="🖥️ Focus Game", font=FONT_CODE,
            bg=BG_SURFACE, fg=TEXT_PRIMARY, activebackground=BG_ACTIVE,
            activeforeground=ACCENT_CYAN, bd=0, padx=8, pady=2, cursor="hand2",
            command=self.focus_target_window
        )
        self.btn_focus_window.pack(side="left", padx=2)

        # Quick Preset Chips Row
        chip_row = tk.Frame(card_winlock, bg=BG_PANEL)
        chip_row.pack(fill="x", pady=(4, 4))

        tk.Label(chip_row, text="Quick Targets:", font=FONT_CODE, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=(0, 6))

        for name in ["Roblox", "VRChat", "🌐 All Windows (Global)"]:
            val_to_set = name if not name.startswith("🌐") else "🌐 All Windows (Global / Any Application)"
            tk.Button(
                chip_row, text=name, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY,
                activebackground=BG_ACTIVE, activeforeground=ACCENT_CYAN, bd=0, padx=6, pady=1, cursor="hand2",
                command=lambda val=val_to_set: self.select_target_preset(val)
            ).pack(side="left", padx=2)

        # Protection Options Checkboxes
        opt_row = tk.Frame(card_winlock, bg=BG_PANEL)
        opt_row.pack(fill="x", pady=(4, 2))

        tk.Checkbutton(
            opt_row, text="Pause if game unfocused (Alt-Tab protection)",
            variable=self.winlock_pause_unfocused_var,
            bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN,
            font=FONT_UI, command=self.save_config
        ).pack(side="left", padx=(0, 10))

        tk.Checkbutton(
            opt_row, text="Pause if cursor leaves window (Multi-monitor protection)",
            variable=self.winlock_pause_outside_var,
            bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN,
            font=FONT_UI, command=self.save_config
        ).pack(side="left", padx=(0, 10))

        tk.Checkbutton(
            opt_row, text="Confine cursor (ClipCursor)",
            variable=self.winlock_clip_cursor_var,
            bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN,
            font=FONT_UI, command=self.save_config
        ).pack(side="left")

        # Live Dynamic Status Readout
        self.lbl_winlock_status = tk.Label(
            card_winlock,
            text="🌐 Global Mode: Inputs allowed anywhere (Unrestricted)",
            font=FONT_CODE, fg=TEXT_MUTED, bg=BG_SURFACE,
            padx=8, pady=4, anchor="w"
        )
        self.lbl_winlock_status.pack(fill="x", pady=(4, 2))

        # Initial populate of running windows
        self.refresh_window_list()

        # Card 2: Click Speed & Timing
        card_speed = self.create_card(left_col, "⚡ Click Rate & Speed")

        speed_row = tk.Frame(card_speed, bg=BG_PANEL)
        speed_row.pack(fill="x", pady=4)

        # CPS vs Milliseconds Mode
        tk.Radiobutton(
            speed_row, text="Clicks Per Second (CPS)", variable=self.click_speed_mode_var,
            value="cps", bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI_BOLD,
            command=self.sync_click_speed_ui
        ).pack(side="left", padx=4)

        tk.Radiobutton(
            speed_row, text="Milliseconds Interval", variable=self.click_speed_mode_var,
            value="interval", bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI_BOLD,
            command=self.sync_click_speed_ui
        ).pack(side="left", padx=16)

        # CPS Slider & Readout
        slider_frame = tk.Frame(card_speed, bg=BG_PANEL)
        slider_frame.pack(fill="x", pady=4)

        self.lbl_cps_display = tk.Label(slider_frame, text="Rate: 15 CPS (~66.7 ms)", font=FONT_NUM_SM, fg=ACCENT_CYAN, bg=BG_PANEL)
        self.lbl_cps_display.pack(anchor="w", pady=(0, 2))

        self.scale_cps = tk.Scale(
            slider_frame, from_=1, to=100, orient="horizontal",
            variable=self.click_cps_var, bg=BG_SURFACE, fg=TEXT_PRIMARY,
            troughcolor=BG_ACTIVE, highlightthickness=0, bd=0,
            command=lambda v: self.on_click_cps_changed(v)
        )
        self.scale_cps.pack(fill="x")

        # Quick CPS Preset Buttons
        presets_row = tk.Frame(card_speed, bg=BG_PANEL)
        presets_row.pack(fill="x", pady=(2, 4))
        for p in [5, 10, 15, 25, 50, 100]:
            tk.Button(
                presets_row, text=f"{p} CPS", font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_MUTED,
                activebackground=BG_ACTIVE, activeforeground=TEXT_PRIMARY, bd=0, padx=6, pady=2,
                command=lambda val=p: self.set_cps_preset(val)
            ).pack(side="left", padx=3)

        # Humanize Jitter Checkbox
        jitter_row = tk.Frame(card_speed, bg=BG_PANEL)
        jitter_row.pack(fill="x", pady=(4, 2))
        tk.Checkbutton(
            jitter_row, text="Humanize Rhythm (Apply ±% random jitter to bypass anti-cheat pattern detection)",
            variable=self.click_jitter_var, bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI
        ).pack(side="left")

        # Card 3: Mouse Trigger & Position Mode
        card_trigger = self.create_card(left_col, "🖱️ Mouse Trigger & Position Mode")

        # Button & Click Type Row
        btn_grid = tk.Frame(card_trigger, bg=BG_PANEL)
        btn_grid.pack(fill="x", pady=2)

        tk.Label(btn_grid, text="Mouse Button:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).grid(row=0, column=0, sticky="w", pady=2)
        cbo_btn = ttk.Combobox(btn_grid, textvariable=self.click_button_var, values=["Left", "Right", "Middle", "Mouse 4 (Back)", "Mouse 5 (Forward)"], state="readonly", width=16)
        cbo_btn.grid(row=0, column=1, sticky="w", padx=10, pady=2)

        tk.Label(btn_grid, text="Click Type:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).grid(row=0, column=2, sticky="w", padx=(16, 0), pady=2)
        cbo_type = ttk.Combobox(btn_grid, textvariable=self.click_type_var, values=["Single", "Double", "Triple"], state="readonly", width=12)
        cbo_type.grid(row=0, column=3, sticky="w", padx=10, pady=2)

        # Location Mode Row
        loc_row = tk.Frame(card_trigger, bg=BG_PANEL)
        loc_row.pack(fill="x", pady=(6, 2))

        tk.Radiobutton(
            loc_row, text="Follow Current Mouse Cursor (Recommended for games)", variable=self.click_loc_mode_var,
            value="cursor", bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI
        ).pack(anchor="w", pady=1)

        fixed_row = tk.Frame(card_trigger, bg=BG_PANEL)
        fixed_row.pack(fill="x", pady=2)

        tk.Radiobutton(
            fixed_row, text="Lock to Fixed Coords:", variable=self.click_loc_mode_var,
            value="fixed", bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI
        ).pack(side="left")

        tk.Label(fixed_row, text="X:", font=FONT_CODE, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=(8, 2))
        self.entry_x = tk.Entry(fixed_row, textvariable=self.click_x_var, width=6, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY)
        self.entry_x.pack(side="left")

        tk.Label(fixed_row, text="Y:", font=FONT_CODE, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=(8, 2))
        self.entry_y = tk.Entry(fixed_row, textvariable=self.click_y_var, width=6, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY)
        self.entry_y.pack(side="left")

        self.btn_pick_pos = tk.Button(
            fixed_row, text=f"🎯 Grab Pos ({self.hk_pick_var.get()})", font=FONT_UI_BOLD,
            bg=BG_SURFACE, fg=ACCENT_GOLD, activebackground=BG_ACTIVE, activeforeground=TEXT_PRIMARY,
            bd=0, padx=8, pady=2, cursor="hand2", command=self.pick_current_cursor
        )
        self.btn_pick_pos.pack(side="left", padx=10)

        # Repeat Limit Row
        rep_row = tk.Frame(card_trigger, bg=BG_PANEL)
        rep_row.pack(fill="x", pady=(4, 2))

        tk.Radiobutton(
            rep_row, text="Infinite (Loop until toggled)", variable=self.click_repeat_mode_var,
            value="infinite", bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI
        ).pack(side="left", padx=(0, 16))

        tk.Radiobutton(
            rep_row, text="Repeat Count:", variable=self.click_repeat_mode_var,
            value="count", bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
            activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI
        ).pack(side="left")

        self.entry_rep = tk.Entry(rep_row, textvariable=self.click_repeat_count_var, width=8, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY)
        self.entry_rep.pack(side="left", padx=6)
        tk.Label(rep_row, text="clicks", font=FONT_UI, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left")

        # Right Column: Big Action Hero & Telemetry
        right_col = tk.Frame(content, bg=BG_MAIN, width=320)
        right_col.pack(side="right", fill="y", padx=(10, 0))

        # Hero Action Card
        hero_card = self.create_card(right_col, "🚀 Execution Console")

        self.btn_main_toggle = tk.Button(
            hero_card,
            text=f"▶ START CLICKER ({self.hk_toggle_var.get()})",
            font=("Segoe UI", 13, "bold"),
            bg="#238636",  # GitHub Green
            fg="#ffffff",
            activebackground="#2ea043",
            activeforeground="#ffffff",
            bd=0,
            pady=16,
            cursor="hand2",
            command=self.toggle_active_module
        )
        self.btn_main_toggle.pack(fill="x", pady=(6, 12))

        # Status Summary Box
        summary_box = tk.Frame(hero_card, bg=BG_SURFACE, padx=12, pady=10)
        summary_box.pack(fill="x", pady=4)

        self.lbl_clicker_status = tk.Label(
            summary_box, text="STATUS: READY", font=FONT_UI_BOLD, fg=TEXT_MUTED, bg=BG_SURFACE
        )
        self.lbl_clicker_status.pack(anchor="w")

        self.lbl_clicker_target = tk.Label(
            summary_box, text="Target: Roblox (Locked)", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE
        )
        self.lbl_clicker_target.pack(anchor="w", pady=(2, 0))

        self.lbl_clicker_metrics = tk.Label(
            summary_box, text="Dispatched: 0 clicks\nPosition Mode: Cursor Follow", font=FONT_CODE, fg=TEXT_PRIMARY, bg=BG_SURFACE, justify="left"
        )
        self.lbl_clicker_metrics.pack(anchor="w", pady=(4, 0))

        # Hotkey Cheat Sheet Pill Card
        hk_box = tk.Frame(hero_card, bg=BG_SURFACE, padx=12, pady=10)
        hk_box.pack(fill="x", pady=10)

        tk.Label(hk_box, text="⭐ Global Hotkeys:", font=FONT_UI_BOLD, fg=ACCENT_GOLD, bg=BG_SURFACE).pack(anchor="w")
        self.lbl_hk_cheatsheet = tk.Label(
            hk_box,
            text=f"• {self.hk_toggle_var.get()} : Start / Stop Clicker\n• {self.hk_pick_var.get()} : Freeze Mouse Coords\n• {self.hk_panic_var.get()} : Emergency Killswitch",
            font=FONT_CODE, fg=TEXT_MUTED, bg=BG_SURFACE, justify="left"
        )
        self.lbl_hk_cheatsheet.pack(anchor="w", pady=(4, 0))

        # Quick Toggle Presets Bar
        quick_hk_row = tk.Frame(hk_box, bg=BG_SURFACE)
        quick_hk_row.pack(fill="x", pady=(8, 0))
        tk.Label(quick_hk_row, text="Quick Toggle:", font=FONT_CODE, fg=ACCENT_CYAN, bg=BG_SURFACE).pack(side="left")
        for k in ["\\", "]", "[", "=", "-", "`", "F6"]:
            tk.Button(
                quick_hk_row, text=k, font=FONT_CODE, bg=BG_PANEL, fg=TEXT_PRIMARY,
                activebackground=BG_ACTIVE, activeforeground=ACCENT_CYAN, bd=0, padx=5, pady=1,
                cursor="hand2", command=lambda val=k: self.set_hotkey_value("toggle", val)
            ).pack(side="left", padx=2)

    def on_click_cps_changed(self, val):
        cps = int(val)
        interval = max(1, int(1000.0 / cps))
        self.click_interval_var.set(interval)
        self.lbl_cps_display.config(text=f"Rate: {cps} CPS (~{1000.0/cps:.1f} ms)")

    def set_cps_preset(self, cps):
        self.click_cps_var.set(cps)
        self.on_click_cps_changed(cps)

    def sync_click_speed_ui(self):
        mode = self.click_speed_mode_var.get()
        if mode == "cps":
            self.on_click_cps_changed(self.click_cps_var.get())

    def pick_current_cursor(self):
        x, y = self.engine.get_cursor_pos()
        self.click_x_var.set(str(x))
        self.click_y_var.set(str(y))
        self.click_loc_mode_var.set("fixed")
        self.audio.play_blip()
        self.log_message(f"Locked coordinates grabbed: X={x}, Y={y}", level="INFO")

    def select_target_preset(self, title):
        """Sets target window from a quick preset button."""
        self.winlock_target_var.set(title)
        self.on_winlock_combobox_selected()
        self.audio.play_blip()

    def focus_target_window(self):
        """Brings the currently targeted application window to foreground."""
        hwnd = self.get_active_target_hwnd()
        if hwnd:
            success = self.engine.set_foreground_window(hwnd)
            if success:
                self.audio.play_blip()
                self.log_message(f"Brought target window to foreground: HWND 0x{hwnd:X}", level="INFO")
            else:
                self.log_message("Failed to bring target window to foreground", level="WARN")
        else:
            self.log_message("No valid target window currently selected to focus", level="WARN")

    # ==========================================================================
    # ☆ WINDOW LOCK & MULTI-MONITOR BOUNDARY CONTROLLERS
    # ==========================================================================
    def on_winlock_toggle_changed(self):
        self.save_config()
        self.update_winlock_status_label()

    def on_winlock_combobox_selected(self, event=None):
        val = self.winlock_target_var.get().strip()
        if not val or val.startswith("🌐"):
            self.winlock_target_var.set("🌐 All Windows (Global / Any Application)")
            self.winlock_enabled_var.set(False)
            self.winlock_target_hwnd = None
        else:
            self.winlock_enabled_var.set(True)
            self.winlock_target_hwnd = None
            hwnd = self.get_active_target_hwnd()
            if hwnd:
                self.log_message(f"Selected target program: '{val}' (HWND: 0x{hwnd:X})", level="INFO")
        self.save_config()
        self.update_winlock_status_label()

    def on_winlock_target_typed(self, event=None):
        val = self.winlock_target_var.get().strip()
        if not val or val.startswith("🌐"):
            self.winlock_enabled_var.set(False)
        else:
            self.winlock_enabled_var.set(True)
        self.winlock_target_hwnd = None
        self.save_config()
        self.update_winlock_status_label()

    def refresh_window_list(self):
        """Scans all visible top-level windows across all desktop displays and populates the dropdown."""
        try:
            windows = self.engine.enumerate_windows()
            titles = ["🌐 All Windows (Global / Any Application)"]
            own_titles = ["StellarClicker", "Stellar Clicker"]
            for hwnd, title in windows:
                if any(own.lower() in title.lower() for own in own_titles):
                    continue
                if title not in titles:
                    titles.append(title)

            cur = self.winlock_target_var.get().strip()
            if cur and cur not in titles and not cur.startswith("🌐"):
                titles.append(cur)

            if hasattr(self, 'cbo_winlock_target'):
                self.cbo_winlock_target['values'] = titles
        except Exception as e:
            self.log_message(f"Error enumerating windows: {e}", level="WARN")

    def start_pick_window(self):
        """Starts 3-second countdown giving user time to switch to or click their game."""
        if getattr(self, 'is_picking_window', False):
            return
        self.is_picking_window = True
        self.audio.play_blip()
        self._countdown_pick_window(3)

    def _countdown_pick_window(self, seconds_left):
        if seconds_left > 0:
            self.btn_pick_window.config(
                text=f"⏳ Click game ({seconds_left}s)...",
                state="disabled"
            )
            self.root.after(1000, lambda: self._countdown_pick_window(seconds_left - 1))
        else:
            hwnd = self.engine.get_foreground_window()
            title = self.engine.get_window_title(hwnd)
            own_titles = ["StellarClicker", "Stellar Clicker"]
            if title and not any(own.lower() in title.lower() for own in own_titles):
                self.winlock_target_var.set(title)
                self.winlock_target_hwnd = hwnd
                self.winlock_enabled_var.set(True)
                self.audio.play_start()
                self.log_message(f"Target window captured: '{title}' (HWND: 0x{hwnd:X})", level="INFO")
            else:
                self.log_message("Target capture cancelled or StellarClicker itself was focused.", level="INFO")

            self.btn_pick_window.config(text="🎯 Grab Active (3s)", state="normal")
            self.is_picking_window = False
            self.save_config()
            self.update_winlock_status_label()

    def get_active_target_hwnd(self):
        """Resolves target HWND dynamically by title or cached handle."""
        target = self.winlock_target_var.get().strip()
        if not target or target.startswith("🌐"):
            return None

        # Verify cached handle if still valid
        if self.winlock_target_hwnd:
            t = self.engine.get_window_title(self.winlock_target_hwnd)
            if t and (target.lower() in t.lower() or t.lower() in target.lower()):
                return self.winlock_target_hwnd

        # Query by substring
        hwnd, found_title = self.engine.find_window_by_title_substring(target)
        if hwnd:
            self.winlock_target_hwnd = hwnd
            return hwnd

        return None

    def is_target_window_ready(self):
        """
        Validates if target window conditions are met.
        Returns True if actions are allowed to fire, False to pause.
        """
        if not self.winlock_enabled_var.get():
            return True

        target = self.winlock_target_var.get().strip()
        if not target or target.startswith("🌐"):
            return True

        hwnd = self.get_active_target_hwnd()
        if not hwnd:
            return False

        # Check 1: Focus check (Alt-Tab protection)
        if self.winlock_pause_unfocused_var.get():
            fg_hwnd = self.engine.get_foreground_window()
            if fg_hwnd != hwnd:
                return False

        # Check 2: Mouse coordinate boundary check (Multi-monitor / screen edge protection)
        if self.winlock_pause_outside_var.get():
            cx, cy = self.engine.get_cursor_pos()
            if not self.engine.is_point_in_window(hwnd, cx, cy):
                return False

        return True

    def apply_cursor_clipping(self):
        """Confines mouse cursor to target window boundaries if enabled."""
        if self.winlock_enabled_var.get() and self.winlock_clip_cursor_var.get():
            hwnd = self.get_active_target_hwnd()
            if hwnd:
                self.engine.clip_cursor(hwnd)

    def release_cursor_clipping(self):
        """Releases any active cursor confinement."""
        self.engine.release_cursor_clip()

    def update_winlock_status_label(self):
        """Refreshes the live status readout in the window lock card and hero badge."""
        if not hasattr(self, 'lbl_winlock_status'):
            return

        target = self.winlock_target_var.get().strip()
        is_global = (not self.winlock_enabled_var.get()) or (not target) or target.startswith("🌐")

        if is_global:
            self.lbl_winlock_status.config(
                text="🌐 Global Mode: Inputs allowed anywhere on all monitors (Unrestricted)",
                fg=TEXT_MUTED
            )
            if hasattr(self, 'lbl_clicker_target'):
                self.lbl_clicker_target.config(
                    text="🎯 Target: Global (All Windows)",
                    fg=ACCENT_CYAN
                )
            return

        hwnd = self.get_active_target_hwnd()
        short_title = (target[:30] + '...') if len(target) > 30 else target

        if not hwnd:
            self.lbl_winlock_status.config(
                text=f"⚠️ Target window not found: '{target}' (Is game running?)",
                fg=ACCENT_CORAL
            )
            if hasattr(self, 'lbl_clicker_target'):
                self.lbl_clicker_target.config(
                    text=f"🎯 Target: {short_title} (Not Found)",
                    fg=ACCENT_CORAL
                )
            return

        # Check conditions
        fg_hwnd = self.engine.get_foreground_window()
        is_focused = (fg_hwnd == hwnd)
        cx, cy = self.engine.get_cursor_pos()
        is_in_bounds = self.engine.is_point_in_window(hwnd, cx, cy)

        bounds = self.engine.get_window_rect(hwnd)
        dim_str = f"[{bounds[2]-bounds[0]}x{bounds[3]-bounds[1]}]" if bounds else ""

        if is_focused and is_in_bounds:
            clip_note = " + Cursor Confined" if self.winlock_clip_cursor_var.get() else ""
            self.lbl_winlock_status.config(
                text=f"🔒 LOCKED: {short_title} {dim_str} (HWND: 0x{hwnd:X}) - Active & In Bounds{clip_note}",
                fg=ACCENT_MINT
            )
            if hasattr(self, 'lbl_clicker_target'):
                self.lbl_clicker_target.config(
                    text=f"🎯 Target: {short_title} (Locked & Ready)",
                    fg=ACCENT_MINT
                )
        elif not is_focused and self.winlock_pause_unfocused_var.get():
            fg_title = self.engine.get_window_title(fg_hwnd)
            fg_short = (fg_title[:20] + '...') if len(fg_title) > 20 else fg_title
            self.lbl_winlock_status.config(
                text=f"⏸ PAUSED: Game unfocused (Active: '{fg_short}')",
                fg=ACCENT_GOLD
            )
            if hasattr(self, 'lbl_clicker_target'):
                self.lbl_clicker_target.config(
                    text=f"🎯 Target: {short_title} (Unfocused)",
                    fg=ACCENT_GOLD
                )
        elif not is_in_bounds and self.winlock_pause_outside_var.get():
            self.lbl_winlock_status.config(
                text=f"⏸ PAUSED: Cursor outside {short_title} (X={cx}, Y={cy} - Other monitor protected)",
                fg=ACCENT_GOLD
            )
            if hasattr(self, 'lbl_clicker_target'):
                self.lbl_clicker_target.config(
                    text=f"🎯 Target: {short_title} (Outside Bounds)",
                    fg=ACCENT_GOLD
                )
        else:
            self.lbl_winlock_status.config(
                text=f"🔒 LOCKED: {short_title} (HWND: 0x{hwnd:X})",
                fg=ACCENT_MINT
            )
            if hasattr(self, 'lbl_clicker_target'):
                self.lbl_clicker_target.config(
                    text=f"🎯 Target: {short_title} (Locked)",
                    fg=ACCENT_MINT
                )

    # ==========================================================================
    # ☆ TAB 2: RAPID-FIRE KEY SPAMMER
    # ==========================================================================
    def build_tab_spammer(self, parent):
        content = tk.Frame(parent, bg=BG_MAIN, padx=14, pady=10)
        content.pack(fill="both", expand=True)

        card_key = self.create_card(content, "🎯 Target Key & Quick Binds")

        key_select_row = tk.Frame(card_key, bg=BG_PANEL)
        key_select_row.pack(fill="x", pady=6)

        tk.Label(key_select_row, text="Target Key:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).pack(side="left", padx=(0, 10))
        entry_key = tk.Entry(key_select_row, textvariable=self.spam_key_var, font=FONT_NUM_SM, width=8, bg=BG_SURFACE, fg=ACCENT_CYAN, justify="center", insertbackground=TEXT_PRIMARY)
        entry_key.pack(side="left")
        entry_key.bind("<KeyPress>", self.on_entry_key_direct)

        self.btn_capture_key = tk.Button(
            key_select_row, text="🎯 Press Key to Bind", font=FONT_UI_BOLD,
            bg=BG_SURFACE, fg=ACCENT_CYAN, activebackground=BG_ACTIVE, activeforeground=TEXT_PRIMARY,
            bd=0, padx=10, pady=3, cursor="hand2", command=self.capture_physical_key
        )
        self.btn_capture_key.pack(side="left", padx=(10, 6))

        tk.Label(key_select_row, text="(Press any physical key to bind)", font=FONT_UI, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=4)

        # Live Scan Code Telemetry Indicator
        scancode_row = tk.Frame(card_key, bg=BG_PANEL)
        scancode_row.pack(fill="x", pady=(2, 6))

        self.lbl_key_scancode = tk.Label(
            scancode_row, text="Hardware Scan Code: 0x12 (DirectInput Keystroke)", font=FONT_CODE, fg=ACCENT_GOLD, bg=BG_PANEL
        )
        self.lbl_key_scancode.pack(anchor="w")

        # Quick Key Selector Chips
        chips_frame = tk.Frame(card_key, bg=BG_PANEL)
        chips_frame.pack(fill="x", pady=6)

        quick_keys = ["E", "F", "Space", "Q", "R", "W", "1", "2", "3", "4", "Shift", "Ctrl", "Tab", "Enter"]
        for qk in quick_keys:
            tk.Button(
                chips_frame, text=qk, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY,
                activebackground=BG_ACTIVE, activeforeground=ACCENT_CYAN, bd=0, padx=8, pady=3,
                command=lambda k=qk: self.set_spam_key(k)
            ).pack(side="left", padx=3)

        # Spammer Rate Card
        card_rate = self.create_card(content, "⚡ Fire Rate & Trigger Mode")

        mode_row = tk.Frame(card_rate, bg=BG_PANEL)
        mode_row.pack(fill="x", pady=6)

        self.rad_spam_toggle = tk.Radiobutton(
            mode_row, text=f"Toggle Mode (Press {self.hk_toggle_var.get()} to start/stop spamming)",
            variable=self.spam_mode_var, value="toggle", bg=BG_PANEL, fg=TEXT_PRIMARY,
            selectcolor=BG_SURFACE, activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI_BOLD
        )
        self.rad_spam_toggle.pack(anchor="w", pady=2)

        tk.Radiobutton(
            mode_row, text=f"Hold Trigger Mode (Spams continuously while target key is held)",
            variable=self.spam_mode_var, value="hold", bg=BG_PANEL, fg=TEXT_PRIMARY,
            selectcolor=BG_SURFACE, activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI_BOLD
        ).pack(anchor="w", pady=2)

        # Spammer Speed Slider
        s_slider_frame = tk.Frame(card_rate, bg=BG_PANEL)
        s_slider_frame.pack(fill="x", pady=8)

        self.lbl_spam_rate = tk.Label(s_slider_frame, text="Fire Rate: 12 presses/sec", font=FONT_NUM_SM, fg=ACCENT_CYAN, bg=BG_PANEL)
        self.lbl_spam_rate.pack(anchor="w")

        scale_spam = tk.Scale(
            s_slider_frame, from_=1, to=60, orient="horizontal",
            variable=self.spam_cps_var, bg=BG_SURFACE, fg=TEXT_PRIMARY,
            troughcolor=BG_ACTIVE, highlightthickness=0, bd=0,
            command=lambda v: self.lbl_spam_rate.config(text=f"Fire Rate: {v} presses/sec (~{1000.0/max(1, int(v)):.1f} ms)")
        )
        scale_spam.pack(fill="x")

        # Start Spammer Action Button
        self.btn_spam_toggle = tk.Button(
            content,
            text=f"▶ START KEY SPAMMER ({self.hk_toggle_var.get()})",
            font=("Segoe UI", 12, "bold"),
            bg="#238636",
            fg="#ffffff",
            activebackground="#2ea043",
            activeforeground="#ffffff",
            bd=0,
            pady=14,
            cursor="hand2",
            command=self.toggle_active_module
        )
        self.btn_spam_toggle.pack(fill="x", pady=14)

        # Update initial scan code label
        self.update_spam_scancode_label()

    def set_spam_key(self, key_name):
        self.spam_key_var.set(key_name)
        self.update_spam_scancode_label()

    def update_spam_scancode_label(self):
        if not hasattr(self, 'lbl_key_scancode'):
            return
        k = self.spam_key_var.get().strip()
        vk, scan, is_ext = self.engine.get_scan_code(k)
        if vk is not None and scan != 0:
            ext_str = " [Extended Key]" if is_ext else ""
            self.lbl_key_scancode.config(
                text=f"Hardware Scan Code: 0x{scan:02X} (VK: 0x{vk:02X}){ext_str} — DirectInput Hardware Emulation Active",
                fg=ACCENT_GOLD
            )
        else:
            self.lbl_key_scancode.config(
                text=f"Target Key: '{k}' — Custom Virtual Key",
                fg=TEXT_MUTED
            )

    def capture_physical_key(self):
        self.btn_capture_key.config(text="🔴 Press ANY Physical Key Now...", bg=ACCENT_CORAL, fg="#ffffff")

        def _on_key(event):
            friendly = self.friendly_key_from_event(event)
            self.set_spam_key(friendly)
            self.btn_capture_key.config(text="🎯 Press Key to Bind", bg=BG_SURFACE, fg=ACCENT_CYAN)
            self.root.unbind("<KeyPress>")
            return "break"

        self.root.bind("<KeyPress>", _on_key)

    def on_entry_key_direct(self, event):
        friendly = self.friendly_key_from_event(event)
        self.set_spam_key(friendly)
        return "break"

    # ==========================================================================
    # ☆ TAB 3: HOLD / LOCK TOGGLES
    # ==========================================================================
    def build_tab_hold(self, parent):
        content = tk.Frame(parent, bg=BG_MAIN, padx=14, pady=10)
        content.pack(fill="both", expand=True)

        card_presets = self.create_card(content, "🔒 Auto-Hold & Key Lock Toggles")
        desc = tk.Label(
            card_presets,
            text="Toggle holding down mouse buttons or keys for prolonged mining, auto-running, auto-sprinting, or charging.",
            font=FONT_UI, fg=TEXT_MUTED, bg=BG_PANEL, justify="left"
        )
        desc.pack(anchor="w", pady=(0, 10))

        # Hold Target Options
        hold_options = [
            ("Left Click Down (Auto-Mine / Continuous Attack)", "Left Click"),
            ("Right Click Down (Auto-Aim / Shield Block)", "Right Click"),
            ("Key 'W' Down (Auto-Walk / Auto-Run)", "W (Walk)"),
            ("Key 'Shift' Down (Auto-Sprint)", "Shift (Sprint)"),
            ("Key 'Space' Down (Auto-Hover / Jump)", "Space (Jump)"),
            ("Custom Key Down", "Custom")
        ]

        for text, val in hold_options:
            tk.Radiobutton(
                card_presets, text=text, variable=self.hold_target_var, value=val,
                bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
                activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI_BOLD
            ).pack(anchor="w", pady=3)

        custom_row = tk.Frame(card_presets, bg=BG_PANEL)
        custom_row.pack(fill="x", pady=(4, 8), padx=(24, 0))

        tk.Label(custom_row, text="Custom Key Name:", font=FONT_UI, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left")
        tk.Entry(custom_row, textvariable=self.hold_custom_key_var, font=FONT_CODE, width=8, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY).pack(side="left", padx=8)

        # Large Toggle Hold Lock Button
        self.btn_hold_toggle = tk.Button(
            content,
            text=f"🔒 ENGAGE AUTO-HOLD LOCK ({self.hk_toggle_var.get()})",
            font=("Segoe UI", 12, "bold"),
            bg="#238636",
            fg="#ffffff",
            activebackground="#2ea043",
            activeforeground="#ffffff",
            bd=0,
            pady=16,
            cursor="hand2",
            command=self.toggle_active_module
        )
        self.btn_hold_toggle.pack(fill="x", pady=16)

        # Held State Feedback Card
        self.card_hold_status = tk.Frame(content, bg=BG_SURFACE, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=16, pady=12)
        self.card_hold_status.pack(fill="x")

        self.lbl_hold_state = tk.Label(
            self.card_hold_status, text="STATE: DISENGAGED (All keys & mouse buttons released)",
            font=FONT_UI_BOLD, fg=TEXT_MUTED, bg=BG_SURFACE
        )
        self.lbl_hold_state.pack(anchor="w")

    # ==========================================================================
    # ☆ TAB 4: MACRO SEQUENCES STUDIO
    # ==========================================================================
    def build_tab_macros(self, parent):
        content = tk.Frame(parent, bg=BG_MAIN, padx=14, pady=10)
        content.pack(fill="both", expand=True)

        # Profile Selector Bar
        bar = tk.Frame(content, bg=BG_PANEL, padx=10, pady=8)
        bar.pack(fill="x", pady=(0, 8))

        tk.Label(bar, text="Macro Profile:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).pack(side="left", padx=(0, 6))

        profile_names = list(self.macro_profiles.keys())
        self.cbo_profiles = ttk.Combobox(bar, textvariable=self.macro_profile_var, values=profile_names, state="readonly", width=24)
        self.cbo_profiles.pack(side="left", padx=4)
        self.cbo_profiles.bind("<<ComboboxSelected>>", self.on_macro_profile_selected)

        tk.Button(bar, text="New", font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY, bd=0, padx=8, pady=2, command=self.create_macro_profile).pack(side="left", padx=3)
        tk.Button(bar, text="Delete", font=FONT_CODE, bg=BG_SURFACE, fg=ACCENT_CORAL, bd=0, padx=8, pady=2, command=self.delete_macro_profile).pack(side="left", padx=3)

        tk.Label(bar, text="Loops (0 = infinite):", font=FONT_UI, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=(20, 6))
        tk.Entry(bar, textvariable=self.macro_loop_count_var, font=FONT_CODE, width=5, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY).pack(side="left")

        # Step Sequence Treeview Table
        tree_frame = tk.Frame(content, bg=BG_PANEL)
        tree_frame.pack(fill="both", expand=True, pady=4)

        columns = ("step", "action", "param", "desc")
        self.macro_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", style="Cosmic.Treeview", height=8)
        self.macro_tree.heading("step", text="#")
        self.macro_tree.heading("action", text="Action Type")
        self.macro_tree.heading("param", text="Parameter")
        self.macro_tree.heading("desc", text="Description")

        self.macro_tree.column("step", width=40, anchor="center")
        self.macro_tree.column("action", width=140, anchor="w")
        self.macro_tree.column("param", width=120, anchor="w")
        self.macro_tree.column("desc", width=340, anchor="w")

        tree_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.macro_tree.yview)
        self.macro_tree.configure(yscrollcommand=tree_scroll.set)

        self.macro_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")

        # Step Controls Toolbar
        btn_bar = tk.Frame(content, bg=BG_MAIN)
        btn_bar.pack(fill="x", pady=6)

        tk.Button(btn_bar, text="+ Add Step", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN, bd=0, padx=10, pady=4, command=self.add_macro_step).pack(side="left", padx=3)
        tk.Button(btn_bar, text="🗑️ Remove", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CORAL, bd=0, padx=10, pady=4, command=self.remove_macro_step).pack(side="left", padx=3)
        tk.Button(btn_bar, text="▲ Up", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=TEXT_PRIMARY, bd=0, padx=10, pady=4, command=lambda: self.move_macro_step(-1)).pack(side="left", padx=3)
        tk.Button(btn_bar, text="▼ Down", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=TEXT_PRIMARY, bd=0, padx=10, pady=4, command=lambda: self.move_macro_step(1)).pack(side="left", padx=3)
        tk.Button(btn_bar, text="Clear All", font=FONT_UI, bg=BG_SURFACE, fg=TEXT_MUTED, bd=0, padx=10, pady=4, command=self.clear_macro_steps).pack(side="left", padx=3)

        # Big Play / Stop Macro Button
        self.btn_macro_toggle = tk.Button(
            content,
            text=f"▶ RUN MACRO SEQUENCE ({self.hk_toggle_var.get()})",
            font=("Segoe UI", 12, "bold"),
            bg="#238636",
            fg="#ffffff",
            activebackground="#2ea043",
            activeforeground="#ffffff",
            bd=0,
            pady=12,
            cursor="hand2",
            command=self.toggle_active_module
        )
        self.btn_macro_toggle.pack(fill="x", pady=(6, 0))

        # Populate current profile steps
        self.refresh_macro_tree()

    def refresh_macro_tree(self):
        for item in self.macro_tree.get_children():
            self.macro_tree.delete(item)
        cur_profile = self.macro_profile_var.get()
        steps = self.macro_profiles.get(cur_profile, [])
        for idx, s in enumerate(steps, 1):
            act_text = s.get("action", "").replace("_", " ").title()
            self.macro_tree.insert("", "end", values=(idx, act_text, s.get("param", ""), s.get("desc", "")))

    def on_macro_profile_selected(self, event=None):
        self.refresh_macro_tree()

    def create_macro_profile(self):
        name = simpledialog.askstring("New Profile", "Enter macro profile name:", parent=self.root)
        if name and name.strip():
            name = name.strip()
            if name not in self.macro_profiles:
                self.macro_profiles[name] = []
                self.cbo_profiles.config(values=list(self.macro_profiles.keys()))
                self.macro_profile_var.set(name)
                self.refresh_macro_tree()
                self.save_config()

    def delete_macro_profile(self):
        cur = self.macro_profile_var.get()
        if cur in self.macro_profiles:
            if len(self.macro_profiles) <= 1:
                messagebox.showwarning("Warning", "Cannot delete the last remaining macro profile.")
                return
            del self.macro_profiles[cur]
            names = list(self.macro_profiles.keys())
            self.cbo_profiles.config(values=names)
            self.macro_profile_var.set(names[0])
            self.refresh_macro_tree()
            self.save_config()

    def add_macro_step(self):
        # Quick modal dialog to add step
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Macro Action Step")
        dialog.geometry("380x280")
        dialog.configure(bg=BG_PANEL)
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Select Action Type:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).pack(anchor="w", padx=16, pady=(12, 2))
        act_var = tk.StringVar(value="key_tap")
        cbo_act = ttk.Combobox(dialog, textvariable=act_var, values=["key_tap", "key_down", "key_up", "mouse_click", "mouse_down", "mouse_up", "delay"], state="readonly")
        cbo_act.pack(fill="x", padx=16, pady=4)

        tk.Label(dialog, text="Parameter (Key name, Mouse button, or Delay ms):", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).pack(anchor="w", padx=16, pady=(8, 2))
        param_var = tk.StringVar(value="E")
        entry_param = tk.Entry(dialog, textvariable=param_var, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY)
        entry_param.pack(fill="x", padx=16, pady=4)

        tk.Label(dialog, text="Description / Note:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).pack(anchor="w", padx=16, pady=(8, 2))
        desc_var = tk.StringVar(value="Action step")
        entry_desc = tk.Entry(dialog, textvariable=desc_var, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY, insertbackground=TEXT_PRIMARY)
        entry_desc.pack(fill="x", padx=16, pady=4)

        def _save():
            cur = self.macro_profile_var.get()
            if cur not in self.macro_profiles:
                self.macro_profiles[cur] = []
            self.macro_profiles[cur].append({
                "action": act_var.get(),
                "param": param_var.get(),
                "desc": desc_var.get()
            })
            self.refresh_macro_tree()
            self.save_config()
            dialog.destroy()

        tk.Button(dialog, text="Add Step", font=FONT_UI_BOLD, bg=ACCENT_CYAN, fg="#0d1117", bd=0, pady=6, command=_save).pack(fill="x", padx=16, pady=16)

    def remove_macro_step(self):
        sel = self.macro_tree.selection()
        if sel:
            idx = self.macro_tree.index(sel[0])
            cur = self.macro_profile_var.get()
            if cur in self.macro_profiles and 0 <= idx < len(self.macro_profiles[cur]):
                self.macro_profiles[cur].pop(idx)
                self.refresh_macro_tree()
                self.save_config()

    def move_macro_step(self, direction):
        sel = self.macro_tree.selection()
        if sel:
            idx = self.macro_tree.index(sel[0])
            cur = self.macro_profile_var.get()
            steps = self.macro_profiles.get(cur, [])
            new_idx = idx + direction
            if 0 <= new_idx < len(steps):
                steps[idx], steps[new_idx] = steps[new_idx], steps[idx]
                self.refresh_macro_tree()
                self.macro_tree.selection_set(self.macro_tree.get_children()[new_idx])
                self.save_config()

    def clear_macro_steps(self):
        cur = self.macro_profile_var.get()
        if cur in self.macro_profiles:
            self.macro_profiles[cur].clear()
            self.refresh_macro_tree()
            self.save_config()

    # ==========================================================================
    # ☆ TAB 5: ANTI-AFK ASSISTANT
    # ==========================================================================
    def build_tab_afk(self, parent):
        content = tk.Frame(parent, bg=BG_MAIN, padx=14, pady=10)
        content.pack(fill="both", expand=True)

        card = self.create_card(content, "🛡️ Anti-AFK & Keep-Alive Settings")

        tk.Label(
            card, text="Prevents idle timeout kicks in games and queue lobbies using humanized subtle actions.",
            font=FONT_UI, fg=TEXT_MUTED, bg=BG_PANEL
        ).pack(anchor="w", pady=(0, 10))

        # Checkbox actions
        tk.Checkbutton(card, text="Subtle Mouse Jiggle (Micro 3px relative shift, returns to exact position)",
                       variable=self.afk_wiggle_var, bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
                       activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI).pack(anchor="w", pady=3)

        tk.Checkbutton(card, text="Occasional Jump (Taps Spacebar once per cycle)",
                       variable=self.afk_jump_var, bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
                       activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI).pack(anchor="w", pady=3)

        tk.Checkbutton(card, text="Walk Nudge (Micro step forward and back)",
                       variable=self.afk_walk_var, bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
                       activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI).pack(anchor="w", pady=3)

        tk.Checkbutton(card, text="Smart Pause (Automatically resets timer if you actively use mouse/keyboard)",
                       variable=self.afk_smart_var, bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
                       activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI_BOLD).pack(anchor="w", pady=(10, 4))

        # Interval settings
        int_row = tk.Frame(card, bg=BG_PANEL)
        int_row.pack(fill="x", pady=8)

        tk.Label(int_row, text="Interval:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).pack(side="left")
        tk.Scale(int_row, from_=10, to=180, orient="horizontal", variable=self.afk_interval_var,
                 bg=BG_SURFACE, fg=TEXT_PRIMARY, troughcolor=BG_ACTIVE, highlightthickness=0, bd=0, length=240).pack(side="left", padx=10)
        tk.Label(int_row, textvariable=self.afk_interval_var, font=FONT_CODE, fg=ACCENT_GOLD, bg=BG_PANEL).pack(side="left")
        tk.Label(int_row, text="seconds", font=FONT_UI, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=4)

        # Big Start Anti-AFK Button
        self.btn_afk_toggle = tk.Button(
            content,
            text=f"▶ ENGAGE ANTI-AFK ASSISTANT ({self.hk_toggle_var.get()})",
            font=("Segoe UI", 12, "bold"),
            bg="#238636",
            fg="#ffffff",
            activebackground="#2ea043",
            activeforeground="#ffffff",
            bd=0,
            pady=16,
            cursor="hand2",
            command=self.toggle_active_module
        )
        self.btn_afk_toggle.pack(fill="x", pady=16)

    # ==========================================================================
    # ☆ TAB 6: SETTINGS & PREFERENCES
    # ==========================================================================
    def build_tab_settings(self, parent):
        content = tk.Frame(parent, bg=BG_MAIN, padx=14, pady=10)
        content.pack(fill="both", expand=True)

        card_hk = self.create_card(content, "⌨️ Global Hotkeys Customization")

        # Friendly Tip Note
        tk.Label(
            card_hk,
            text="💡 Tip: Normal keys (like \\, ], [, =, -, `) avoid clashes with in-game controls and laptop Fn-locks.",
            font=FONT_UI, fg=ACCENT_CYAN, bg=BG_PANEL
        ).pack(anchor="w", pady=(0, 6))

        hk_grid = tk.Frame(card_hk, bg=BG_PANEL)
        hk_grid.pack(fill="x", pady=2)

        hotkey_options = [
            # Normal Symbol Keys (Recommended)
            "\\", "]", "[", "=", "-", "`", ";", "'", ",", ".", "/",
            # Function Keys
            "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12", "ESC",
            # Navigation & Common Toggles
            "Insert", "Delete", "Home", "End", "PageUp", "PageDown", "Pause", "ScrollLock", "Tab", "Space",
            # Numpad Keys
            "Num0", "Num1", "Num2", "Num3", "Num4", "Num5", "Num6", "Num7", "Num8", "Num9",
            "Num+", "Num-", "Num*", "Num/",
            # Numbers
            "1", "2", "3", "4", "5", "6", "7", "8", "9", "0",
            # Letters
            "X", "Z", "C", "V", "B", "N", "M", "G", "H", "J", "K", "L",
            "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"
        ]

        # Row 0: Start / Stop Toggle Hotkey
        tk.Label(hk_grid, text="Start / Stop Toggle Hotkey:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).grid(row=0, column=0, sticky="w", pady=4)
        cbo_t = ttk.Combobox(hk_grid, textvariable=self.hk_toggle_var, values=hotkey_options, width=12)
        cbo_t.grid(row=0, column=1, sticky="w", padx=8, pady=4)
        cbo_t.bind("<<ComboboxSelected>>", self.on_hotkeys_updated)
        cbo_t.bind("<KeyRelease>", self.on_hotkeys_updated)

        self.btn_bind_toggle = tk.Button(
            hk_grid, text="🎯 Bind Key", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN,
            activebackground=BG_ACTIVE, activeforeground=TEXT_PRIMARY, bd=0, padx=8, pady=2, cursor="hand2",
            command=lambda: self.start_hotkey_capture("toggle")
        )
        self.btn_bind_toggle.grid(row=0, column=2, sticky="w", padx=4, pady=4)

        # Quick preset chips for toggle
        toggle_chips_frame = tk.Frame(hk_grid, bg=BG_PANEL)
        toggle_chips_frame.grid(row=0, column=3, sticky="w", padx=(10, 0), pady=4)
        tk.Label(toggle_chips_frame, text="Quick Presets:", font=FONT_CODE, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=(0, 4))
        for k in ["\\", "]", "[", "=", "-", "`", "F6", "Insert"]:
            tk.Button(
                toggle_chips_frame, text=k, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY,
                activebackground=BG_ACTIVE, activeforeground=ACCENT_CYAN, bd=0, padx=5, pady=1, cursor="hand2",
                command=lambda val=k: self.set_hotkey_value("toggle", val)
            ).pack(side="left", padx=2)

        # Row 1: Pick Mouse Coordinates Hotkey
        tk.Label(hk_grid, text="Pick Coordinates Hotkey:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).grid(row=1, column=0, sticky="w", pady=4)
        cbo_p = ttk.Combobox(hk_grid, textvariable=self.hk_pick_var, values=hotkey_options, width=12)
        cbo_p.grid(row=1, column=1, sticky="w", padx=8, pady=4)
        cbo_p.bind("<<ComboboxSelected>>", self.on_hotkeys_updated)
        cbo_p.bind("<KeyRelease>", self.on_hotkeys_updated)

        self.btn_bind_pick = tk.Button(
            hk_grid, text="🎯 Bind Key", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN,
            activebackground=BG_ACTIVE, activeforeground=TEXT_PRIMARY, bd=0, padx=8, pady=2, cursor="hand2",
            command=lambda: self.start_hotkey_capture("pick")
        )
        self.btn_bind_pick.grid(row=1, column=2, sticky="w", padx=4, pady=4)

        pick_chips_frame = tk.Frame(hk_grid, bg=BG_PANEL)
        pick_chips_frame.grid(row=1, column=3, sticky="w", padx=(10, 0), pady=4)
        tk.Label(pick_chips_frame, text="Quick Presets:", font=FONT_CODE, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=(0, 4))
        for k in ["F7", "[", "]", "Home", "PageUp"]:
            tk.Button(
                pick_chips_frame, text=k, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY,
                activebackground=BG_ACTIVE, activeforeground=ACCENT_CYAN, bd=0, padx=5, pady=1, cursor="hand2",
                command=lambda val=k: self.set_hotkey_value("pick", val)
            ).pack(side="left", padx=2)

        # Row 2: Panic Emergency Killswitch
        tk.Label(hk_grid, text="Panic Emergency Killswitch:", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL).grid(row=2, column=0, sticky="w", pady=4)
        cbo_e = ttk.Combobox(hk_grid, textvariable=self.hk_panic_var, values=hotkey_options, width=12)
        cbo_e.grid(row=2, column=1, sticky="w", padx=8, pady=4)
        cbo_e.bind("<<ComboboxSelected>>", self.on_hotkeys_updated)
        cbo_e.bind("<KeyRelease>", self.on_hotkeys_updated)

        self.btn_bind_panic = tk.Button(
            hk_grid, text="🎯 Bind Key", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN,
            activebackground=BG_ACTIVE, activeforeground=TEXT_PRIMARY, bd=0, padx=8, pady=2, cursor="hand2",
            command=lambda: self.start_hotkey_capture("panic")
        )
        self.btn_bind_panic.grid(row=2, column=2, sticky="w", padx=4, pady=4)

        panic_chips_frame = tk.Frame(hk_grid, bg=BG_PANEL)
        panic_chips_frame.grid(row=2, column=3, sticky="w", padx=(10, 0), pady=4)
        tk.Label(panic_chips_frame, text="Quick Presets:", font=FONT_CODE, fg=TEXT_MUTED, bg=BG_PANEL).pack(side="left", padx=(0, 4))
        for k in ["F8", "ESC", "Pause", "Delete"]:
            tk.Button(
                panic_chips_frame, text=k, font=FONT_CODE, bg=BG_SURFACE, fg=TEXT_PRIMARY,
                activebackground=BG_ACTIVE, activeforeground=ACCENT_CYAN, bd=0, padx=5, pady=1, cursor="hand2",
                command=lambda val=k: self.set_hotkey_value("panic", val)
            ).pack(side="left", padx=2)

        card_pref = self.create_card(content, "🔊 Audio & Performance Preferences")
        tk.Checkbutton(card_pref, text="Enable Audio Sound Cues (Chimes on Start, Stop, and Panic Halt)",
                       variable=self.audio_enabled_var, bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
                       activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI,
                       command=lambda: setattr(self.audio, 'enabled', self.audio_enabled_var.get())).pack(anchor="w", pady=3)

        tk.Checkbutton(card_pref, text="Pin Window Always On Top",
                       variable=self.always_on_top_var, bg=BG_PANEL, fg=TEXT_PRIMARY, selectcolor=BG_SURFACE,
                       activebackground=BG_PANEL, activeforeground=ACCENT_CYAN, font=FONT_UI,
                       command=self.toggle_always_on_top).pack(anchor="w", pady=3)

        tk.Button(
            content, text="💾 Save Configuration", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CYAN,
            activebackground=BG_ACTIVE, activeforeground=TEXT_PRIMARY, bd=0, padx=16, pady=8,
            command=lambda: [self.save_config(), messagebox.showinfo("Saved", "Preferences saved successfully!")]
        ).pack(anchor="w", pady=10)

    def set_hotkey_value(self, target, key_name):
        """Sets hotkey from preset chip and applies updates."""
        if target == "toggle":
            self.hk_toggle_var.set(key_name)
        elif target == "pick":
            self.hk_pick_var.set(key_name)
        elif target == "panic":
            self.hk_panic_var.set(key_name)
        self.on_hotkeys_updated()
        self.audio.play_blip()
        self.log_message(f"Hotkey '{target}' assigned to '{key_name}'", level="INFO")

    def start_hotkey_capture(self, target="toggle"):
        """Enters interactive key-press capture mode for a hotkey."""
        btn = getattr(self, f"btn_bind_{target}", None)
        if btn:
            btn.config(text="[Press any key...]", bg=BG_ACTIVE, fg=ACCENT_GOLD)

        def _on_key(event):
            key = self.friendly_key_from_event(event)
            self.set_hotkey_value(target, key)
            if btn:
                btn.config(text="🎯 Bind Key", bg=BG_SURFACE, fg=ACCENT_CYAN)
            self.root.unbind("<KeyPress>")
            return "break"

        self.root.bind("<KeyPress>", _on_key)

    def friendly_key_from_event(self, event):
        """Translates a Tkinter KeyPress event to a clean, canonical key identifier."""
        ch = event.char
        if ch and ch in "\\\\][=-`~;':,./1234567890":
            return ch

        keysym = event.keysym
        sym_lower = keysym.lower()

        symbol_map = {
            "backslash": "\\",
            "bracketleft": "[",
            "bracketright": "]",
            "equal": "=",
            "plus": "=",
            "minus": "-",
            "underscore": "-",
            "grave": "`",
            "asciitilde": "`",
            "semicolon": ";",
            "colon": ";",
            "apostrophe": "'",
            "quotedbl": "'",
            "comma": ",",
            "less": ",",
            "period": ".",
            "greater": ".",
            "slash": "/",
            "question": "/",
            "space": "Space",
            "return": "Enter",
            "enter": "Enter",
            "tab": "Tab",
            "escape": "ESC",
            "esc": "ESC",
            "backspace": "Backspace",
            "delete": "Delete",
            "insert": "Insert",
            "home": "Home",
            "end": "End",
            "prior": "PageUp",
            "next": "PageDown",
            "pageup": "PageUp",
            "pagedown": "PageDown",
            "pause": "Pause",
            "scroll_lock": "ScrollLock",
            "scrolllock": "ScrollLock",
            "num_lock": "NumLock",
            "numlock": "NumLock",
            "kp_add": "Num+",
            "kp_subtract": "Num-",
            "kp_multiply": "Num*",
            "kp_divide": "Num/",
            "kp_decimal": "Num.",
            "kp_0": "Num0", "kp_1": "Num1", "kp_2": "Num2", "kp_3": "Num3", "kp_4": "Num4",
            "kp_5": "Num5", "kp_6": "Num6", "kp_7": "Num7", "kp_8": "Num8", "kp_9": "Num9",
        }
        if sym_lower in symbol_map:
            return symbol_map[sym_lower]

        if sym_lower.startswith('f') and sym_lower[1:].isdigit():
            return sym_lower.upper()

        if sym_lower in ('shift_l', 'shift_r'): return 'Shift'
        if sym_lower in ('control_l', 'control_r'): return 'Ctrl'
        if sym_lower in ('alt_l', 'alt_r'): return 'Alt'

        if len(keysym) == 1:
            return keysym.upper() if keysym.isalpha() else keysym

        return keysym.capitalize()

    def on_hotkeys_updated(self, event=None):
        self.hotkeys.set_hotkeys(
            self.hk_toggle_var.get(),
            self.hk_pick_var.get(),
            self.hk_panic_var.get()
        )
        self.btn_main_toggle.config(text=f"▶ START CLICKER ({self.hk_toggle_var.get()})")
        self.btn_spam_toggle.config(text=f"▶ START KEY SPAMMER ({self.hk_toggle_var.get()})")
        self.btn_hold_toggle.config(text=f"🔒 ENGAGE AUTO-HOLD LOCK ({self.hk_toggle_var.get()})")
        self.btn_macro_toggle.config(text=f"▶ RUN MACRO SEQUENCE ({self.hk_toggle_var.get()})")
        self.btn_afk_toggle.config(text=f"▶ ENGAGE ANTI-AFK ASSISTANT ({self.hk_toggle_var.get()})")
        self.btn_panic.config(text=f"🛑 PANIC ({self.hk_panic_var.get()})")
        self.btn_pick_pos.config(text=f"🎯 Grab Pos ({self.hk_pick_var.get()})")
        if hasattr(self, 'btn_hud_action'):
            btn_text = f"■ STOP ({self.hk_toggle_var.get()})" if self.is_active else f"▶ START ({self.hk_toggle_var.get()})"
            self.btn_hud_action.config(text=btn_text)
        if hasattr(self, 'lbl_hk_cheatsheet'):
            self.lbl_hk_cheatsheet.config(
                text=f"• {self.hk_toggle_var.get()} : Start / Stop Clicker\n• {self.hk_pick_var.get()} : Freeze Mouse Coords\n• {self.hk_panic_var.get()} : Emergency Killswitch"
            )
        if hasattr(self, 'rad_spam_toggle'):
            self.rad_spam_toggle.config(text=f"Toggle Mode (Press {self.hk_toggle_var.get()} to start/stop spamming)")
        self.save_config()

    # ==========================================================================
    # ☆ FOOTER & TELEMETRY
    # ==========================================================================
    def build_footer(self, parent):
        footer = tk.Frame(parent, bg=BG_PANEL, padx=14, pady=6, highlightbackground=BORDER_COLOR, highlightthickness=1)
        footer.pack(fill="x", side="bottom")

        self.lbl_cursor_pos = tk.Label(footer, text="Cursor: X=0, Y=0", font=FONT_CODE, fg=ACCENT_GOLD, bg=BG_PANEL)
        self.lbl_cursor_pos.pack(side="left")

        self.lbl_session_stats = tk.Label(footer, text="Clicks: 0  |  Keys: 0  |  Uptime: 00:00", font=FONT_CODE, fg=TEXT_MUTED, bg=BG_PANEL)
        self.lbl_session_stats.pack(side="right")

    # ==========================================================================
    # ☆ COMPACT FLOATING MINI HUD
    # ==========================================================================
    def build_mini_hud(self):
        hud = tk.Frame(self.hud_container, bg=BG_PANEL, padx=14, pady=10, highlightbackground=BORDER_ACTIVE, highlightthickness=2)
        hud.pack(fill="both", expand=True)

        top_row = tk.Frame(hud, bg=BG_PANEL)
        top_row.pack(fill="x")

        tk.Label(top_row, text="⭐ STELLAR HUD", font=FONT_TITLE, fg=ACCENT_CYAN, bg=BG_PANEL).pack(side="left")

        tk.Button(
            top_row, text="⛶ Full Window", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=TEXT_PRIMARY,
            bd=0, padx=8, pady=2, cursor="hand2", command=self.toggle_overlay_mode
        ).pack(side="right")

        self.lbl_hud_module = tk.Label(hud, text="Active: Auto Clicker", font=FONT_UI_BOLD, fg=TEXT_PRIMARY, bg=BG_PANEL)
        self.lbl_hud_module.pack(anchor="w", pady=(4, 2))

        # Status & Click counter
        stats_row = tk.Frame(hud, bg=BG_PANEL)
        stats_row.pack(fill="x", pady=4)

        self.lbl_hud_status = tk.Label(stats_row, text="● IDLE", font=FONT_UI_BOLD, fg=TEXT_MUTED, bg=BG_PANEL)
        self.lbl_hud_status.pack(side="left")

        self.lbl_hud_clicks = tk.Label(stats_row, text="0 clicks", font=FONT_NUM_SM, fg=ACCENT_GOLD, bg=BG_PANEL)
        self.lbl_hud_clicks.pack(side="right")

        # Action Buttons in HUD
        hud_btn_row = tk.Frame(hud, bg=BG_PANEL)
        hud_btn_row.pack(fill="x", pady=(8, 0))

        self.btn_hud_action = tk.Button(
            hud_btn_row, text=f"▶ START ({self.hk_toggle_var.get()})", font=FONT_UI_BOLD,
            bg="#238636", fg="#ffffff", bd=0, pady=6, cursor="hand2", command=self.toggle_active_module
        )
        self.btn_hud_action.pack(side="left", fill="x", expand=True, padx=(0, 4))

        tk.Button(
            hud_btn_row, text="🛑 PANIC", font=FONT_UI_BOLD, bg=BG_SURFACE, fg=ACCENT_CORAL,
            bd=0, padx=10, pady=6, cursor="hand2", command=self.emergency_stop
        ).pack(side="right")

    def toggle_overlay_mode(self):
        if not self.is_overlay_mode:
            # Switch to Mini HUD
            self.saved_geometry = self.root.geometry()
            self.full_container.pack_forget()
            self.hud_container.pack(fill="both", expand=True)
            self.root.geometry("360x175")
            self.root.wm_attributes("-topmost", True)
            self.is_overlay_mode = True
        else:
            # Restore Full View
            self.hud_container.pack_forget()
            self.full_container.pack(fill="both", expand=True)
            self.root.geometry(self.saved_geometry)
            self.root.wm_attributes("-topmost", self.always_on_top_var.get())
            self.is_overlay_mode = False

    def toggle_always_on_top(self):
        val = not self.always_on_top_var.get()
        self.always_on_top_var.set(val)
        self.root.wm_attributes("-topmost", val)
        self.btn_pin.config(fg=ACCENT_CYAN if val else TEXT_MUTED)
        self.save_config()

    # ==========================================================================
    # ☆ EXECUTION ENGINE & WORKER THREADS
    # ==========================================================================
    def on_hotkey_toggle(self):
        try:
            focused = self.root.focus_get()
            if isinstance(focused, (tk.Entry, ttk.Entry, tk.Text)):
                return
        except Exception:
            pass
        self.ui_queue.put(("hotkey_toggle", None))

    def on_hotkey_pick(self):
        try:
            focused = self.root.focus_get()
            if isinstance(focused, (tk.Entry, ttk.Entry, tk.Text)):
                return
        except Exception:
            pass
        self.ui_queue.put(("hotkey_pick", None))

    def on_hotkey_panic(self):
        self.ui_queue.put(("hotkey_panic", None))

    def toggle_active_module(self):
        if self.is_active:
            self.stop_execution()
        else:
            self.start_execution()

    def start_execution(self):
        if self.is_active:
            return

        # Auto-focus target window if target window lock is active and not currently focused
        if self.winlock_enabled_var.get():
            hwnd = self.get_active_target_hwnd()
            if hwnd:
                fg = self.engine.get_foreground_window()
                if fg != hwnd:
                    self.engine.set_foreground_window(hwnd)
                    time.sleep(0.08)

        self.is_active = True
        self.is_paused_by_window_lock = False
        self.stop_worker_event.clear()
        self.session_start_time = time.time()
        self.audio.play_start()

        # Apply cursor confinement if enabled
        self.apply_cursor_clipping()

        # Update UI Badges
        self.update_active_ui_state(True)

        module = self.active_module_name
        self.log_message(f"Engaging module: {module}", level="ACTIVE")

        # Spawn corresponding daemon worker
        if module == "Auto Clicker":
            self.active_worker_thread = threading.Thread(target=self._worker_auto_clicker, daemon=True, name="WorkerClicker")
        elif module == "Key Spammer":
            self.active_worker_thread = threading.Thread(target=self._worker_key_spammer, daemon=True, name="WorkerSpammer")
        elif module == "Hold Lock":
            self.active_worker_thread = threading.Thread(target=self._worker_hold_lock, daemon=True, name="WorkerHold")
        elif module == "Macro Studio":
            self.active_worker_thread = threading.Thread(target=self._worker_macro_sequence, daemon=True, name="WorkerMacro")
        elif module == "Anti-AFK":
            self.active_worker_thread = threading.Thread(target=self._worker_anti_afk, daemon=True, name="WorkerAfk")

        if self.active_worker_thread:
            self.active_worker_thread.start()

    def stop_execution(self):
        if not self.is_active:
            return
        self.is_active = False
        self.is_paused_by_window_lock = False
        self.stop_worker_event.set()
        self.engine.release_all_held()
        self.release_cursor_clipping()
        self.audio.play_stop()
        self.update_active_ui_state(False)
        self.log_message(f"Disengaged module: {self.active_module_name}", level="INFO")

    def emergency_stop(self):
        """Panic killswitch: Immediately releases all keys, kills active workers, and alerts."""
        self.is_active = False
        self.is_paused_by_window_lock = False
        self.stop_worker_event.set()
        self.engine.release_all_held()
        self.release_cursor_clipping()
        self.audio.play_panic()
        self.update_active_ui_state(False)
        self.log_message("EMERGENCY KILLSWITCH TRIGGERED! All actions halted and inputs released.", level="PANIC")

    def update_active_ui_state(self, is_running):
        color = ACCENT_MINT if is_running else TEXT_MUTED
        text = "● RUNNING" if is_running else "● IDLE"

        self.status_pill.config(text=text, fg=color)
        self.lbl_hud_status.config(text=text, fg=color)

        btn_bg = ACCENT_CORAL if is_running else "#238636"
        btn_text = f"■ STOP ({self.hk_toggle_var.get()})" if is_running else f"▶ START ({self.hk_toggle_var.get()})"

        self.btn_main_toggle.config(bg=btn_bg, text=btn_text)
        self.btn_spam_toggle.config(bg=btn_bg, text=btn_text)
        self.btn_hold_toggle.config(bg=btn_bg, text="🔓 RELEASE LOCK" if is_running else f"🔒 ENGAGE AUTO-HOLD ({self.hk_toggle_var.get()})")
        self.btn_macro_toggle.config(bg=btn_bg, text=btn_text)
        self.btn_afk_toggle.config(bg=btn_bg, text=btn_text)
        self.btn_hud_action.config(bg=btn_bg, text=btn_text)

        if hasattr(self, 'lbl_hold_state'):
            self.lbl_hold_state.config(
                text="STATE: ENGAGED (Lock active)" if is_running else "STATE: DISENGAGED (Released)",
                fg=ACCENT_MINT if is_running else TEXT_MUTED
            )

    # ==========================================================================
    # ☆ WORKER LOGIC
    # ==========================================================================
    def _worker_auto_clicker(self):
        """Worker executing rapid-fire mouse clicks with jitter and coordinate handling."""
        button = self.click_button_var.get()
        click_type = self.click_type_var.get()
        loc_mode = self.click_loc_mode_var.get()
        repeat_mode = self.click_repeat_mode_var.get()
        repeat_target = int(self.click_repeat_count_var.get() or 100)
        use_jitter = self.click_jitter_var.get()
        jitter_pct = self.click_jitter_pct_var.get() / 100.0

        try:
            target_x = int(self.click_x_var.get())
            target_y = int(self.click_y_var.get())
        except Exception:
            target_x, target_y = 0, 0

        dispatched = 0

        while not self.stop_worker_event.is_set():
            # Target Window Gate
            if not self.is_target_window_ready():
                self.is_paused_by_window_lock = True
                time.sleep(0.04)
                continue
            self.is_paused_by_window_lock = False

            # Calculate interval
            cps = max(1, self.click_cps_var.get())
            base_interval = 1.0 / cps

            interval = base_interval
            if use_jitter:
                jitter_val = base_interval * jitter_pct * random.uniform(-1.0, 1.0)
                interval = max(0.001, base_interval + jitter_val)

            # Fixed coordinate movement
            if loc_mode == "fixed":
                # Safety check: if target window is locked, verify target_x/y is inside target window
                # to prevent warping to an outside monitor (e.g. VRChat)
                if self.winlock_enabled_var.get():
                    t_hwnd = self.get_active_target_hwnd()
                    if t_hwnd:
                        if not self.engine.is_point_in_window(t_hwnd, target_x, target_y):
                            # Target coordinates are outside window bounds! Center within target window
                            bounds = self.engine.get_window_rect(t_hwnd)
                            if bounds:
                                left, top, right, bottom = bounds
                                target_x = left + (right - left) // 2
                                target_y = top + (bottom - top) // 2
                self.engine.set_cursor_pos(target_x, target_y)

            # Dispatch click
            self.engine.mouse_click(button, click_type)
            dispatched += 1
            self.session_clicks += 1

            if repeat_mode == "count" and dispatched >= repeat_target:
                self.ui_queue.put(("auto_stop", None))
                break

            time.sleep(interval)

    def _worker_key_spammer(self):
        """Worker dispatching rapid physical keystrokes with hardware scan codes."""
        key = self.spam_key_var.get().strip()
        mode = self.spam_mode_var.get()
        use_jitter = self.spam_jitter_var.get()

        while not self.stop_worker_event.is_set():
            # Target Window Gate
            if not self.is_target_window_ready():
                self.is_paused_by_window_lock = True
                time.sleep(0.04)
                continue
            self.is_paused_by_window_lock = False

            cps = max(1, self.spam_cps_var.get())
            base_interval = 1.0 / cps
            interval = base_interval
            if use_jitter:
                interval = max(0.015, base_interval + (base_interval * 0.1 * random.uniform(-1.0, 1.0)))

            if mode == "hold":
                vk = self.engine.vk_from_name(key)
                if vk and not self.engine.is_key_down(vk):
                    time.sleep(0.02)
                    continue

            # Calculate realistic key-down hold duration (must be long enough for game frame rate):
            # 35ms guarantees game loops running at 30-144 FPS reliably sample the keystroke
            hold_dur = max(0.025, min(0.040, interval * 0.45))

            # 1. Physical Key Down (hardware scan code)
            self.engine.key_down(key)
            time.sleep(hold_dur)

            # 2. Physical Key Up
            self.engine.key_up(key)
            self.session_keys += 1

            # 3. Inter-stroke release gap
            release_gap = max(0.010, interval - hold_dur)
            time.sleep(release_gap)

    def _apply_hold_input(self):
        """Applies configured key/mouse hold."""
        target = self.hold_target_var.get()
        if "Left" in target:
            self.engine.mouse_down("Left")
        elif "Right" in target:
            self.engine.mouse_down("Right")
        elif "Walk" in target or "W" in target:
            self.engine.key_down("W")
        elif "Sprint" in target or "Shift" in target:
            self.engine.key_down("Shift")
        elif "Space" in target:
            self.engine.key_down("Space")
        elif "Custom" in target:
            k = self.hold_custom_key_var.get().strip()
            if k:
                self.engine.key_down(k)

    def _worker_hold_lock(self):
        """Worker holding mouse button or key down with window lock safety."""
        is_held = False
        while not self.stop_worker_event.is_set():
            if not self.is_target_window_ready():
                self.is_paused_by_window_lock = True
                if is_held:
                    self.engine.release_all_held()
                    is_held = False
                time.sleep(0.04)
                continue

            self.is_paused_by_window_lock = False
            if not is_held:
                self._apply_hold_input()
                is_held = True

            time.sleep(0.05)

        self.engine.release_all_held()

    def _worker_macro_sequence(self):
        """Worker playing visual macro step sequences."""
        cur = self.macro_profile_var.get()
        steps = list(self.macro_profiles.get(cur, []))
        if not steps:
            self.ui_queue.put(("auto_stop", None))
            return

        loop_target = self.macro_loop_count_var.get()
        loops_completed = 0

        while not self.stop_worker_event.is_set():
            for s in steps:
                if self.stop_worker_event.is_set():
                    break

                while not self.is_target_window_ready():
                    if self.stop_worker_event.is_set():
                        break
                    self.is_paused_by_window_lock = True
                    time.sleep(0.04)
                self.is_paused_by_window_lock = False

                if self.stop_worker_event.is_set():
                    break

                act = s.get("action", "")
                param = s.get("param", "")

                if act == "key_tap":
                    self.engine.key_tap(param)
                    self.session_keys += 1
                elif act == "key_down":
                    self.engine.key_down(param)
                elif act == "key_up":
                    self.engine.key_up(param)
                elif act == "mouse_click":
                    self.engine.mouse_click(param)
                    self.session_clicks += 1
                elif act == "mouse_down":
                    self.engine.mouse_down(param)
                elif act == "mouse_up":
                    self.engine.mouse_up(param)
                elif act == "delay":
                    try:
                        ms = max(1, int(param))
                        time.sleep(ms / 1000.0)
                    except Exception:
                        pass

            loops_completed += 1
            if loop_target > 0 and loops_completed >= loop_target:
                self.ui_queue.put(("auto_stop", None))
                break

    def _worker_anti_afk(self):
        """Worker keeping game session active via periodic micro actions."""
        wiggle = self.afk_wiggle_var.get()
        jump = self.afk_jump_var.get()
        walk = self.afk_walk_var.get()
        smart = self.afk_smart_var.get()
        base_int = max(5, self.afk_interval_var.get())

        while not self.stop_worker_event.is_set():
            # Wait for interval with cancellation check
            elapsed = 0
            target_wait = base_int + random.uniform(-self.afk_jitter_var.get(), self.afk_jitter_var.get())
            target_wait = max(3.0, target_wait)

            while elapsed < target_wait and not self.stop_worker_event.is_set():
                if smart and self.engine.get_idle_seconds() < 2.0:
                    # User is actively playing, reset timer
                    elapsed = 0
                time.sleep(0.5)
                elapsed += 0.5

            if self.stop_worker_event.is_set():
                break

            # Execute anti-AFK actions
            if wiggle:
                self.engine.mouse_relative_move(3, 0)
                time.sleep(0.04)
                self.engine.mouse_relative_move(-3, 0)

            if jump:
                self.engine.key_tap("Space")

            if walk:
                self.engine.key_tap("W", 0.05)
                time.sleep(0.05)
                self.engine.key_tap("S", 0.05)

    # ==========================================================================
    # ☆ QUEUE & TELEMETRY LOOPS
    # ==========================================================================
    def process_queue(self):
        try:
            while True:
                msg, data = self.ui_queue.get_nowait()
                if msg == "hotkey_toggle":
                    self.toggle_active_module()
                elif msg == "hotkey_pick":
                    self.pick_current_cursor()
                elif msg == "hotkey_panic":
                    self.emergency_stop()
                elif msg == "auto_stop":
                    self.stop_execution()
        except queue.Empty:
            pass
        except Exception:
            pass
        try:
            if self.root.winfo_exists():
                self.root.after(50, self.process_queue)
        except Exception:
            pass

    def update_telemetry_loop(self):
        try:
            if not self.root.winfo_exists():
                return

            # Update live cursor position
            x, y = self.engine.get_cursor_pos()
            if hasattr(self, 'lbl_cursor_pos') and self.lbl_cursor_pos.winfo_exists():
                self.lbl_cursor_pos.config(text=f"Cursor: X={x}, Y={y}")

            # Update session stats
            uptime_str = "00:00"
            if self.session_start_time and self.is_active:
                sec = int(time.time() - self.session_start_time)
                uptime_str = f"{sec//60:02d}:{sec%60:02d}"

            if hasattr(self, 'lbl_session_stats') and self.lbl_session_stats.winfo_exists():
                self.lbl_session_stats.config(text=f"Clicks: {self.session_clicks}  |  Keys: {self.session_keys}  |  Active: {uptime_str}")
            if hasattr(self, 'lbl_hud_clicks') and self.lbl_hud_clicks.winfo_exists():
                self.lbl_hud_clicks.config(text=f"{self.session_clicks} clicks")

            if hasattr(self, 'lbl_clicker_metrics') and self.lbl_clicker_metrics.winfo_exists():
                loc = "Cursor Follow" if self.click_loc_mode_var.get() == "cursor" else f"Fixed ({self.click_x_var.get()}, {self.click_y_var.get()})"
                self.lbl_clicker_metrics.config(text=f"Dispatched: {self.session_clicks} clicks\nPosition Mode: {loc}")

            # Update running vs paused status in badges
            if self.is_active:
                if self.is_paused_by_window_lock:
                    if hasattr(self, 'status_pill') and self.status_pill.winfo_exists():
                        self.status_pill.config(text="⏸ PAUSED (OUTSIDE)", fg=ACCENT_GOLD)
                    if hasattr(self, 'lbl_hud_status') and self.lbl_hud_status.winfo_exists():
                        self.lbl_hud_status.config(text="⏸ OUTSIDE", fg=ACCENT_GOLD)
                else:
                    if hasattr(self, 'status_pill') and self.status_pill.winfo_exists():
                        self.status_pill.config(text="● RUNNING", fg=ACCENT_MINT)
                    if hasattr(self, 'lbl_hud_status') and self.lbl_hud_status.winfo_exists():
                        self.lbl_hud_status.config(text="● RUNNING", fg=ACCENT_MINT)

            self.update_winlock_status_label()

            if self.root.winfo_exists():
                self.root.after(100, self.update_telemetry_loop)
        except Exception:
            pass

    # ==========================================================================
    # ☆ HELPER UTILITIES
    # ==========================================================================
    def create_card(self, parent, title_text):
        """Creates a modern rounded card panel with rim border."""
        card = tk.Frame(parent, bg=BG_PANEL, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=14, pady=10)
        card.pack(fill="x", pady=(0, 10))

        lbl = tk.Label(card, text=title_text, font=FONT_HEADER, fg=ACCENT_CYAN, bg=BG_PANEL)
        lbl.pack(anchor="w", pady=(0, 4))
        return card

    def log_message(self, text, level="INFO"):
        ts = datetime.now().strftime("%H:%M:%S")
        print(f"[{ts}] [{level}] {text}")

    def on_window_close(self):
        self.emergency_stop()
        self.hotkeys.stop()
        self.engine.cleanup()
        self.save_config()
        self.root.destroy()


# ==============================================================================
# ☆ ENTRY POINT
# ==============================================================================
def main():
    root = tk.Tk()
    app = StellarClickerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

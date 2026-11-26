# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: input_sender.py
# ☆ Description: Zero-latency Windows SendInput keyboard & mouse injection engine.
# ☆ Uses hardware scancodes and extended flags for 100% game & anti-cheat compatibility.
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import ctypes
from typing import Dict, Set, List, Tuple, Optional

# Windows Types
ULONG_PTR = ctypes.c_ulonglong
WORD = ctypes.c_ushort
DWORD = ctypes.c_ulong
LONG = ctypes.c_long

# SendInput Constants
INPUT_MOUSE    = 0
INPUT_KEYBOARD = 1
INPUT_HARDWARE = 2

KEYEVENTF_KEYDOWN     = 0x0000
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP       = 0x0002
KEYEVENTF_UNICODE     = 0x0004
KEYEVENTF_SCANCODE    = 0x0008

# Mouse Event Flags
MOUSEEVENTF_MOVE        = 0x0001
MOUSEEVENTF_LEFTDOWN    = 0x0002
MOUSEEVENTF_LEFTUP      = 0x0004
MOUSEEVENTF_RIGHTDOWN   = 0x0008
MOUSEEVENTF_RIGHTUP     = 0x0010
MOUSEEVENTF_MIDDLEDOWN  = 0x0020
MOUSEEVENTF_MIDDLEUP    = 0x0040
MOUSEEVENTF_XDOWN       = 0x0080
MOUSEEVENTF_XUP         = 0x0100
MOUSEEVENTF_WHEEL       = 0x0800
MOUSEEVENTF_HWHEEL      = 0x1000
WHEEL_DELTA             = 120
XBUTTON1                = 0x0001
XBUTTON2                = 0x0002

# Ctypes Structures for 64-bit Windows SendInput
class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", WORD),
        ("wScan", WORD),
        ("dwFlags", DWORD),
        ("time", DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", LONG),
        ("dy", LONG),
        ("mouseData", DWORD),
        ("dwFlags", DWORD),
        ("time", DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", DWORD),
        ("wParamL", WORD),
        ("wParamH", WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", DWORD),
        ("u", _INPUT_UNION),
    ]


# Windows API Functions
_user32 = ctypes.windll.user32
_send_input = _user32.SendInput
_send_input.argtypes = [ctypes.c_uint, ctypes.POINTER(INPUT), ctypes.c_int]
_send_input.restype = ctypes.c_uint

_map_virtual_key = _user32.MapVirtualKeyW
_map_virtual_key.argtypes = [ctypes.c_uint, ctypes.c_uint]
_map_virtual_key.restype = ctypes.c_uint

MAPVK_VK_TO_VSC = 0

# Comprehensive Virtual Key Codes
VK_DATABASE: Dict[str, Tuple[int, bool]] = {
    # Letters (A-Z)
    "A": (0x41, False), "B": (0x42, False), "C": (0x43, False), "D": (0x44, False),
    "E": (0x45, False), "F": (0x46, False), "G": (0x47, False), "H": (0x48, False),
    "I": (0x49, False), "J": (0x4A, False), "K": (0x4B, False), "L": (0x4C, False),
    "M": (0x4D, False), "N": (0x4E, False), "O": (0x4F, False), "P": (0x50, False),
    "Q": (0x51, False), "R": (0x52, False), "S": (0x53, False), "T": (0x54, False),
    "U": (0x55, False), "V": (0x56, False), "W": (0x57, False), "X": (0x58, False),
    "Y": (0x59, False), "Z": (0x5A, False),

    # Numbers (0-9)
    "0": (0x30, False), "1": (0x31, False), "2": (0x32, False), "3": (0x33, False),
    "4": (0x34, False), "5": (0x35, False), "6": (0x36, False), "7": (0x37, False),
    "8": (0x38, False), "9": (0x39, False),

    # Function Keys
    "F1": (0x70, False), "F2": (0x71, False), "F3": (0x72, False), "F4": (0x73, False),
    "F5": (0x74, False), "F6": (0x75, False), "F7": (0x76, False), "F8": (0x77, False),
    "F9": (0x78, False), "F10": (0x79, False), "F11": (0x7A, False), "F12": (0x7B, False),

    # Modifiers
    "Shift": (0xA0, False), "LShift": (0xA0, False), "RShift": (0xA1, True),
    "Ctrl": (0xA2, False), "LCtrl": (0xA2, False), "RCtrl": (0xA3, True),
    "Alt": (0x12, False), "LAlt": (0xA4, False), "RAlt": (0xA5, True),
    "Win": (0x5B, True), "LWin": (0x5B, True), "RWin": (0x5C, True),

    # Common Control Keys
    "Space": (0x20, False),
    "Enter": (0x0D, False),
    "Escape": (0x1B, False),
    "Tab": (0x09, False),
    "Backspace": (0x08, False),
    "CapsLock": (0x14, False),
    "NumLock": (0x90, True),
    "ScrollLock": (0x91, False),
    "PrintScreen": (0x2C, True),
    "Pause": (0x13, False),

    # Navigation (Extended Keys on Windows)
    "Up": (0x26, True), "Down": (0x28, True), "Left": (0x25, True), "Right": (0x27, True),
    "Insert": (0x2D, True), "Delete": (0x2E, True),
    "Home": (0x24, True), "End": (0x23, True),
    "PageUp": (0x21, True), "PageDown": (0x22, True),

    # Symbols & Punctuation
    "`": (0xC0, False), "-": (0xBD, False), "=": (0xBB, False),
    "[": (0xDB, False), "]": (0xDD, False), "\\": (0xDC, False),
    ";": (0xBA, False), "'": (0xDE, False), ",": (0xBC, False),
    ".": (0xBE, False), "/": (0xBF, False),

    # Numpad Keys
    "Num0": (0x60, False), "Num1": (0x61, False), "Num2": (0x62, False),
    "Num3": (0x63, False), "Num4": (0x64, False), "Num5": (0x65, False),
    "Num6": (0x66, False), "Num7": (0x67, False), "Num8": (0x68, False),
    "Num9": (0x69, False),
    "NumMultiply": (0x6A, False), "NumAdd": (0x6B, False),
    "NumSubtract": (0x6D, False), "NumDecimal": (0x6E, False),
    "NumDivide": (0x6F, True), "NumEnter": (0x0D, True),

    # Media / Audio
    "VolumeMute": (0xAD, True), "VolumeDown": (0xAE, True), "VolumeUp": (0xAF, True),
    "MediaNext": (0xB0, True), "MediaPrev": (0xB1, True),
    "MediaStop": (0xB2, True), "MediaPlayPause": (0xB3, True),
}


class InputSender:
    """Manages zero-latency hardware key and mouse simulation."""

    def __init__(self):
        self._held_keys: Set[str] = set()
        self._held_mouse_buttons: Set[str] = set()

        # Cache pre-computed scancodes for microsecond dispatch
        self._scancode_cache: Dict[str, Tuple[int, int, bool]] = {}
        self._precompute_scancodes()

    def _precompute_scancodes(self):
        """Pre-compute virtual keys and hardware scan codes."""
        for key_name, (vk, is_ext) in VK_DATABASE.items():
            scancode = _map_virtual_key(vk, MAPVK_VK_TO_VSC)
            self._scancode_cache[key_name] = (vk, scancode, is_ext)
            # Also allow lower-case or capitalized lookups
            self._scancode_cache[key_name.lower()] = (vk, scancode, is_ext)
            self._scancode_cache[key_name.upper()] = (vk, scancode, is_ext)

    def key_down(self, key_name: str) -> bool:
        """Simulate hardware key press (KeyDown)."""
        key_info = self._scancode_cache.get(key_name)
        if not key_info:
            return False

        vk, scancode, is_ext = key_info
        flags = KEYEVENTF_SCANCODE | KEYEVENTF_KEYDOWN
        if is_ext:
            flags |= KEYEVENTF_EXTENDEDKEY

        inp = INPUT()
        inp.type = INPUT_KEYBOARD
        inp.u.ki = KEYBDINPUT(
            wVk=vk,
            wScan=scancode,
            dwFlags=flags,
            time=0,
            dwExtraInfo=0
        )

        sent = _send_input(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
        if sent == 1:
            self._held_keys.add(key_name)
            return True
        return False

    def key_up(self, key_name: str) -> bool:
        """Simulate hardware key release (KeyUp)."""
        key_info = self._scancode_cache.get(key_name)
        if not key_info:
            return False

        vk, scancode, is_ext = key_info
        flags = KEYEVENTF_SCANCODE | KEYEVENTF_KEYUP
        if is_ext:
            flags |= KEYEVENTF_EXTENDEDKEY

        inp = INPUT()
        inp.type = INPUT_KEYBOARD
        inp.u.ki = KEYBDINPUT(
            wVk=vk,
            wScan=scancode,
            dwFlags=flags,
            time=0,
            dwExtraInfo=0
        )

        sent = _send_input(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
        self._held_keys.discard(key_name)
        return sent == 1

    def send_key_combo_down(self, keys: List[str]):
        """Send all keys in a combo sequentially down."""
        for k in keys:
            self.key_down(k)

    def send_key_combo_up(self, keys: List[str]):
        """Send all keys in a combo sequentially up in reverse order."""
        for k in reversed(keys):
            self.key_up(k)

    def mouse_down(self, button: str) -> bool:
        """Simulate mouse button press."""
        btn = button.lower()
        flag = 0
        data = 0

        if btn in ("mouse_left", "left", "lclick"):
            flag = MOUSEEVENTF_LEFTDOWN
        elif btn in ("mouse_right", "right", "rclick"):
            flag = MOUSEEVENTF_RIGHTDOWN
        elif btn in ("mouse_middle", "middle", "mclick"):
            flag = MOUSEEVENTF_MIDDLEDOWN
        elif btn in ("mouse_x1", "x1"):
            flag = MOUSEEVENTF_XDOWN
            data = XBUTTON1
        elif btn in ("mouse_x2", "x2"):
            flag = MOUSEEVENTF_XDOWN
            data = XBUTTON2
        else:
            return False

        inp = INPUT()
        inp.type = INPUT_MOUSE
        inp.u.mi = MOUSEINPUT(dx=0, dy=0, mouseData=data, dwFlags=flag, time=0, dwExtraInfo=0)
        sent = _send_input(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
        if sent == 1:
            self._held_mouse_buttons.add(button)
            return True
        return False

    def mouse_up(self, button: str) -> bool:
        """Simulate mouse button release."""
        btn = button.lower()
        flag = 0
        data = 0

        if btn in ("mouse_left", "left", "lclick"):
            flag = MOUSEEVENTF_LEFTUP
        elif btn in ("mouse_right", "right", "rclick"):
            flag = MOUSEEVENTF_RIGHTUP
        elif btn in ("mouse_middle", "middle", "mclick"):
            flag = MOUSEEVENTF_MIDDLEUP
        elif btn in ("mouse_x1", "x1"):
            flag = MOUSEEVENTF_XUP
            data = XBUTTON1
        elif btn in ("mouse_x2", "x2"):
            flag = MOUSEEVENTF_XUP
            data = XBUTTON2
        else:
            return False

        inp = INPUT()
        inp.type = INPUT_MOUSE
        inp.u.mi = MOUSEINPUT(dx=0, dy=0, mouseData=data, dwFlags=flag, time=0, dwExtraInfo=0)
        sent = _send_input(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
        self._held_mouse_buttons.discard(button)
        return sent == 1

    def mouse_move(self, dx: int, dy: int) -> bool:
        """Move mouse cursor relative to current position."""
        if dx == 0 and dy == 0:
            return True
        inp = INPUT()
        inp.type = INPUT_MOUSE
        inp.u.mi = MOUSEINPUT(
            dx=int(dx),
            dy=int(dy),
            mouseData=0,
            dwFlags=MOUSEEVENTF_MOVE,
            time=0,
            dwExtraInfo=0
        )
        return _send_input(1, ctypes.byref(inp), ctypes.sizeof(INPUT)) == 1

    def mouse_wheel(self, delta_clicks: int) -> bool:
        """Simulate mouse wheel scrolling (positive = up, negative = down)."""
        inp = INPUT()
        inp.type = INPUT_MOUSE
        inp.u.mi = MOUSEINPUT(
            dx=0,
            dy=0,
            mouseData=delta_clicks * WHEEL_DELTA,
            dwFlags=MOUSEEVENTF_WHEEL,
            time=0,
            dwExtraInfo=0
        )
        return _send_input(1, ctypes.byref(inp), ctypes.sizeof(INPUT)) == 1

    def release_all(self):
        """Safety flush: release all currently held keys and mouse buttons."""
        for key in list(self._held_keys):
            self.key_up(key)
        self._held_keys.clear()

        for btn in list(self._held_mouse_buttons):
            self.mouse_up(btn)
        self._held_mouse_buttons.clear()

    @staticmethod
    def get_available_keys() -> List[str]:
        """Return list of standard key names supported for mappings."""
        return sorted(list(VK_DATABASE.keys()))

    @staticmethod
    def get_available_mouse_actions() -> List[str]:
        """Return list of mouse actions supported."""
        return [
            "Mouse_Left",
            "Mouse_Right",
            "Mouse_Middle",
            "Mouse_X1",
            "Mouse_X2",
            "Mouse_Wheel_Up",
            "Mouse_Wheel_Down",
        ]

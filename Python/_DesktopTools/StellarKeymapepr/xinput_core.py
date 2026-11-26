# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: xinput_core.py
# ☆ Description: Ultra-low-latency XInput wrapper for Xbox One / Series / 360 controllers.
# ☆ Supports XInput 1.4/1.3/9.1.0, Guide button (ordinal 100), analog normalization & rumble.
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import ctypes
import math
from typing import Optional, Dict, Any, List

# Windows Error Codes
ERROR_SUCCESS = 0
ERROR_DEVICE_NOT_CONNECTED = 1167

# XInput Button Bitmasks
XINPUT_GAMEPAD_DPAD_UP        = 0x0001
XINPUT_GAMEPAD_DPAD_DOWN      = 0x0002
XINPUT_GAMEPAD_DPAD_LEFT      = 0x0004
XINPUT_GAMEPAD_DPAD_RIGHT     = 0x0008
XINPUT_GAMEPAD_START          = 0x0010
XINPUT_GAMEPAD_BACK           = 0x0020
XINPUT_GAMEPAD_LEFT_THUMB     = 0x0040  # LS Click / L3
XINPUT_GAMEPAD_RIGHT_THUMB    = 0x0080  # RS Click / R3
XINPUT_GAMEPAD_LEFT_SHOULDER  = 0x0100  # LB
XINPUT_GAMEPAD_RIGHT_SHOULDER = 0x0200  # RB
XINPUT_GAMEPAD_GUIDE          = 0x0400  # Xbox Guide Button (via XInputGetStateEx)
XINPUT_GAMEPAD_A              = 0x1000
XINPUT_GAMEPAD_B              = 0x2000
XINPUT_GAMEPAD_X              = 0x4000
XINPUT_GAMEPAD_Y              = 0x8000

# Recommended Default Deadzones
XINPUT_GAMEPAD_LEFT_THUMB_DEADZONE  = 7849
XINPUT_GAMEPAD_RIGHT_THUMB_DEADZONE = 8689
XINPUT_GAMEPAD_TRIGGER_THRESHOLD    = 30

# Ctypes Structures
class XINPUT_GAMEPAD(ctypes.Structure):
    _fields_ = [
        ("wButtons", ctypes.c_ushort),
        ("bLeftTrigger", ctypes.c_ubyte),
        ("bRightTrigger", ctypes.c_ubyte),
        ("sThumbLX", ctypes.c_short),
        ("sThumbLY", ctypes.c_short),
        ("sThumbRX", ctypes.c_short),
        ("sThumbRY", ctypes.c_short),
    ]


class XINPUT_STATE(ctypes.Structure):
    _fields_ = [
        ("dwPacketNumber", ctypes.c_ulong),
        ("Gamepad", XINPUT_GAMEPAD),
    ]


class XINPUT_VIBRATION(ctypes.Structure):
    _fields_ = [
        ("wLeftMotorSpeed", ctypes.c_ushort),
        ("wRightMotorSpeed", ctypes.c_ushort),
    ]


class XInputController:
    """Ultra-fast, zero-overhead XInput reader for Xbox One and compatible controllers."""

    def __init__(self, controller_index: int = 0):
        self.controller_index = controller_index
        self._xinput_dll = None
        self._get_state_func = None
        self._get_state_ex_func = None
        self._set_state_func = None
        self.has_guide_button = False

        self.left_deadzone = XINPUT_GAMEPAD_LEFT_THUMB_DEADZONE
        self.right_deadzone = XINPUT_GAMEPAD_RIGHT_THUMB_DEADZONE
        self.trigger_threshold = XINPUT_GAMEPAD_TRIGGER_THRESHOLD
        self.stick_threshold = 0.5  # Analog stick deflection threshold to trigger digital direction

        self._state_buffer = XINPUT_STATE()
        self._init_dll()

    def _init_dll(self):
        """Attempt to load the best available XInput DLL."""
        dll_candidates = ["xinput1_4.dll", "xinput1_3.dll", "xinput9_1_0.dll"]
        for dll_name in dll_candidates:
            try:
                self._xinput_dll = ctypes.windll.LoadLibrary(dll_name)
                # Standard XInputGetState
                self._get_state_func = self._xinput_dll.XInputGetState
                self._get_state_func.argtypes = [ctypes.c_ulong, ctypes.POINTER(XINPUT_STATE)]
                self._get_state_func.restype = ctypes.c_ulong

                # Standard XInputSetState (Rumble)
                self._set_state_func = getattr(self._xinput_dll, "XInputSetState", None)
                if self._set_state_func:
                    self._set_state_func.argtypes = [ctypes.c_ulong, ctypes.POINTER(XINPUT_VIBRATION)]
                    self._set_state_func.restype = ctypes.c_ulong

                # Try resolving undocumented ordinal 100 for Guide Button (XInputGetStateEx)
                try:
                    self._get_state_ex_func = self._xinput_dll[100]
                    self._get_state_ex_func.argtypes = [ctypes.c_ulong, ctypes.POINTER(XINPUT_STATE)]
                    self._get_state_ex_func.restype = ctypes.c_ulong
                    self.has_guide_button = True
                except Exception:
                    self._get_state_ex_func = None
                    self.has_guide_button = False

                return
            except OSError:
                continue

        raise RuntimeError("No compatible XInput DLL found on this Windows system.")

    def is_connected(self) -> bool:
        """Quick check if controller is connected."""
        if not self._get_state_func:
            return False
        res = self._get_state_func(self.controller_index, ctypes.byref(self._state_buffer))
        return res == ERROR_SUCCESS

    def set_vibration(self, left_motor: float = 0.0, right_motor: float = 0.0) -> bool:
        """
        Set rumble vibration motors.
        Values range from 0.0 (off) to 1.0 (maximum intensity).
        """
        if not self._set_state_func:
            return False
        vib = XINPUT_VIBRATION()
        vib.wLeftMotorSpeed = int(max(0.0, min(1.0, left_motor)) * 65535)
        vib.wRightMotorSpeed = int(max(0.0, min(1.0, right_motor)) * 65535)
        res = self._set_state_func(self.controller_index, ctypes.byref(vib))
        return res == ERROR_SUCCESS

    def get_state(self) -> Dict[str, Any]:
        """
        Poll current controller state with sub-millisecond execution.
        Returns a rich state dictionary with normalized analog values and deadzones applied.
        """
        # Prefer XInputGetStateEx to capture the Guide button if available
        poll_func = self._get_state_ex_func if self._get_state_ex_func else self._get_state_func
        res = poll_func(self.controller_index, ctypes.byref(self._state_buffer))

        if res != ERROR_SUCCESS:
            return {
                "connected": False,
                "packet_number": 0,
                "buttons": {},
                "triggers": {"LT": 0.0, "RT": 0.0, "raw_LT": 0, "raw_RT": 0, "LT_pressed": False, "RT_pressed": False},
                "left_stick": {"x": 0.0, "y": 0.0, "raw_x": 0, "raw_y": 0, "magnitude": 0.0},
                "right_stick": {"x": 0.0, "y": 0.0, "raw_x": 0, "raw_y": 0, "magnitude": 0.0},
                "stick_directions": {
                    "LS_Up": False, "LS_Down": False, "LS_Left": False, "LS_Right": False,
                    "RS_Up": False, "RS_Down": False, "RS_Left": False, "RS_Right": False
                }
            }

        gp = self._state_buffer.Gamepad
        buttons_raw = gp.wButtons

        # Buttons evaluation
        buttons = {
            "A": bool(buttons_raw & XINPUT_GAMEPAD_A),
            "B": bool(buttons_raw & XINPUT_GAMEPAD_B),
            "X": bool(buttons_raw & XINPUT_GAMEPAD_X),
            "Y": bool(buttons_raw & XINPUT_GAMEPAD_Y),
            "LB": bool(buttons_raw & XINPUT_GAMEPAD_LEFT_SHOULDER),
            "RB": bool(buttons_raw & XINPUT_GAMEPAD_RIGHT_SHOULDER),
            "Back": bool(buttons_raw & XINPUT_GAMEPAD_BACK),
            "Start": bool(buttons_raw & XINPUT_GAMEPAD_START),
            "LS_Click": bool(buttons_raw & XINPUT_GAMEPAD_LEFT_THUMB),
            "RS_Click": bool(buttons_raw & XINPUT_GAMEPAD_RIGHT_THUMB),
            "DPad_Up": bool(buttons_raw & XINPUT_GAMEPAD_DPAD_UP),
            "DPad_Down": bool(buttons_raw & XINPUT_GAMEPAD_DPAD_DOWN),
            "DPad_Left": bool(buttons_raw & XINPUT_GAMEPAD_DPAD_LEFT),
            "DPad_Right": bool(buttons_raw & XINPUT_GAMEPAD_DPAD_RIGHT),
            "Guide": bool(buttons_raw & XINPUT_GAMEPAD_GUIDE) if self.has_guide_button else False,
        }

        # Triggers (0-255)
        raw_lt = gp.bLeftTrigger
        raw_rt = gp.bRightTrigger
        norm_lt = max(0.0, (raw_lt - self.trigger_threshold) / (255.0 - self.trigger_threshold)) if raw_lt > self.trigger_threshold else 0.0
        norm_rt = max(0.0, (raw_rt - self.trigger_threshold) / (255.0 - self.trigger_threshold)) if raw_rt > self.trigger_threshold else 0.0
        lt_pressed = raw_lt >= self.trigger_threshold
        rt_pressed = raw_rt >= self.trigger_threshold

        # Left Stick with Radial Deadzone
        lx_raw = gp.sThumbLX
        ly_raw = gp.sThumbLY
        lx_norm, ly_norm, l_mag = self._normalize_stick(lx_raw, ly_raw, self.left_deadzone)

        # Right Stick with Radial Deadzone
        rx_raw = gp.sThumbRX
        ry_raw = gp.sThumbRY
        rx_norm, ry_norm, r_mag = self._normalize_stick(rx_raw, ry_raw, self.right_deadzone)

        # Digital 4-way direction breakdown
        stick_dirs = {
            "LS_Up": ly_norm > self.stick_threshold,
            "LS_Down": ly_norm < -self.stick_threshold,
            "LS_Left": lx_norm < -self.stick_threshold,
            "LS_Right": lx_norm > self.stick_threshold,
            "RS_Up": ry_norm > self.stick_threshold,
            "RS_Down": ry_norm < -self.stick_threshold,
            "RS_Left": rx_norm < -self.stick_threshold,
            "RS_Right": rx_norm > self.stick_threshold,
        }

        return {
            "connected": True,
            "packet_number": self._state_buffer.dwPacketNumber,
            "buttons": buttons,
            "triggers": {
                "LT": norm_lt,
                "RT": norm_rt,
                "raw_LT": raw_lt,
                "raw_RT": raw_rt,
                "LT_pressed": lt_pressed,
                "RT_pressed": rt_pressed
            },
            "left_stick": {
                "x": lx_norm,
                "y": ly_norm,
                "raw_x": lx_raw,
                "raw_y": ly_raw,
                "magnitude": l_mag
            },
            "right_stick": {
                "x": rx_norm,
                "y": ry_norm,
                "raw_x": rx_raw,
                "raw_y": ry_raw,
                "magnitude": r_mag
            },
            "stick_directions": stick_dirs
        }

    @staticmethod
    def _normalize_stick(raw_x: int, raw_y: int, deadzone: int):
        """Radial deadzone calculation with smooth scaling to 0.0 - 1.0."""
        magnitude = math.sqrt(raw_x * raw_x + raw_y * raw_y)
        if magnitude <= deadzone:
            return 0.0, 0.0, 0.0

        # Normalized direction vector
        dir_x = raw_x / magnitude
        dir_y = raw_y / magnitude

        # Scaled magnitude from 0.0 to 1.0
        max_val = 32767.0
        scaled_mag = min(1.0, (magnitude - deadzone) / (max_val - deadzone))
        return dir_x * scaled_mag, dir_y * scaled_mag, scaled_mag

    @classmethod
    def list_connected_slots(cls) -> List[int]:
        """Returns a list of connected controller indices (0 to 3)."""
        connected = []
        for i in range(4):
            ctrl = cls(i)
            if ctrl.is_connected():
                connected.append(i)
        return connected

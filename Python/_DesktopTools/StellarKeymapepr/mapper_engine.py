# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: mapper_engine.py
# ☆ Description: Ultra-low-latency real-time controller mapping engine.
# ☆ Features: 250-1000Hz polling, winmm 1ms precision, edge detection, turbo, toggle, mouse look.
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import time
import math
import ctypes
import threading
from typing import Dict, Any, Optional, Callable, Set, Tuple, List

from xinput_core import XInputController
from input_sender import InputSender
from profiles import CONTROLLER_INPUTS

# Windows Multimedia Timer for 1ms precision
try:
    _winmm = ctypes.windll.winmm
    _time_begin_period = _winmm.timeBeginPeriod
    _time_end_period = _winmm.timeEndPeriod
except Exception:
    _time_begin_period = None
    _time_end_period = None


class MapperEngine:
    """High-frequency background engine converting XInput packets into hardware keyboard & mouse events."""

    def __init__(
        self,
        controller_index: int = 0,
        polling_rate_hz: int = 250,
        on_ui_update: Optional[Callable[[Dict[str, Any]], None]] = None,
        on_log: Optional[Callable[[str, str], None]] = None
    ):
        self.controller_index = controller_index
        self.polling_rate_hz = max(50, min(1000, polling_rate_hz))
        self.on_ui_update = on_ui_update
        self.on_log = on_log

        # Subsystems
        self.controller = XInputController(controller_index)
        self.sender = InputSender()

        # Engine State
        self._running = False
        self._is_paused = False
        self._thread: Optional[threading.Thread] = None

        # Profile & Mappings
        self.active_profile: Dict[str, Any] = {}
        self._mappings: Dict[str, Dict[str, Any]] = {}
        self._left_stick_mode = "directional"
        self._right_stick_mode = "mouse"
        self._mouse_speed = 16.0
        self._mouse_curve = "exponential"

        # Input Tracking State
        self._prev_physical_inputs: Dict[str, bool] = {inp: False for inp in CONTROLLER_INPUTS}
        self._toggle_latched: Dict[str, bool] = {inp: False for inp in CONTROLLER_INPUTS}
        # Turbo state: {input_name: {"is_down": bool, "next_toggle_time": float, "interval": float}}
        self._turbo_states: Dict[str, Dict[str, Any]] = {}

        # Mouse Sub-pixel Accumulators
        self._accum_mouse_x = 0.0
        self._accum_mouse_y = 0.0

        # Diagnostics & Performance Monitoring
        self.actual_hz = 0.0
        self._poll_count = 0
        self._last_hz_calc_time = time.perf_counter()
        self._last_ui_dispatch_time = time.perf_counter()

    def set_profile(self, profile: Dict[str, Any]):
        """Update active profile rules and safely flush held keys."""
        self.sender.release_all()
        self._turbo_states.clear()
        self._toggle_latched = {inp: False for inp in CONTROLLER_INPUTS}
        self._prev_physical_inputs = {inp: False for inp in CONTROLLER_INPUTS}

        self.active_profile = profile
        self._mappings = profile.get("mappings", {})
        self._left_stick_mode = profile.get("left_stick_mode", "directional")
        self._right_stick_mode = profile.get("right_stick_mode", "mouse")
        self._mouse_speed = float(profile.get("mouse_speed", 16.0))
        self._mouse_curve = profile.get("mouse_curve", "exponential")

        # Sync deadzones with controller reader
        deadzones = profile.get("deadzones", {})
        if "left_stick" in deadzones:
            self.controller.left_deadzone = int(deadzones["left_stick"])
        if "right_stick" in deadzones:
            self.controller.right_deadzone = int(deadzones["right_stick"])
        if "triggers" in deadzones:
            self.controller.trigger_threshold = int(deadzones["triggers"])

    def set_polling_rate(self, hz: int):
        """Set target polling rate in Hz (50 to 1000)."""
        self.polling_rate_hz = max(50, min(1000, hz))

    def set_controller_index(self, index: int):
        """Switch active controller slot (0 to 3)."""
        self.sender.release_all()
        self.controller_index = index
        self.controller.controller_index = index

    def start(self):
        """Start the lagless background loop."""
        if self._running:
            return

        self._running = True
        self._is_paused = False

        if _time_begin_period:
            try:
                _time_begin_period(1)
            except Exception:
                pass

        self._thread = threading.Thread(target=self._worker_loop, name="StellarKeymapperEngine", daemon=True)
        self._thread.start()

    def stop(self):
        """Stop background engine and release resources."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

        if _time_end_period:
            try:
                _time_end_period(1)
            except Exception:
                pass

        self.sender.release_all()
        self._turbo_states.clear()

    def pause(self):
        """Temporarily pause mapping (releases simulated inputs)."""
        self._is_paused = True
        self.sender.release_all()
        self._turbo_states.clear()

    def resume(self):
        """Resume active mapping."""
        self._is_paused = False

    def is_active(self) -> bool:
        """Check if engine is currently running and active."""
        return self._running and not self._is_paused

    def _worker_loop(self):
        """Ultra-tight low-latency polling loop."""
        self._last_hz_calc_time = time.perf_counter()
        self._poll_count = 0

        while self._running:
            loop_start = time.perf_counter()
            target_period = 1.0 / self.polling_rate_hz

            # Measure actual poll frequency every 0.5s
            self._poll_count += 1
            elapsed_hz = loop_start - self._last_hz_calc_time
            if elapsed_hz >= 0.5:
                self.actual_hz = self._poll_count / elapsed_hz
                self._poll_count = 0
                self._last_hz_calc_time = loop_start

            # Read controller state via zero-overhead ctypes
            state = self.controller.get_state()
            connected = state["connected"]

            if connected and not self._is_paused:
                self._process_controller_state(state, loop_start)
            else:
                if not connected and any(self._prev_physical_inputs.values()):
                    self.sender.release_all()
                    self._turbo_states.clear()
                    self._prev_physical_inputs = {inp: False for inp in CONTROLLER_INPUTS}

            # Periodic UI feedback dispatch (~60 FPS / every 16ms)
            if loop_start - self._last_ui_dispatch_time >= 0.016:
                self._dispatch_ui_update(state)
                self._last_ui_dispatch_time = loop_start

            # High-precision sleep to maintain target poll rate
            loop_elapsed = time.perf_counter() - loop_start
            sleep_remaining = target_period - loop_elapsed

            if sleep_remaining > 0.0015:
                # Sleep most of the remaining time to save CPU
                time.sleep(sleep_remaining - 0.001)
                # Spin-wait the last millisecond for microsecond accuracy
                while (time.perf_counter() - loop_start) < target_period:
                    pass
            elif sleep_remaining > 0:
                # Fast spin-wait for remaining tiny fraction
                while (time.perf_counter() - loop_start) < target_period:
                    pass

    def _process_controller_state(self, state: Dict[str, Any], current_time: float):
        """Evaluate physical button and stick transitions."""
        # 1. Flatten all 24 physical inputs into a unified boolean dictionary
        buttons = state["buttons"]
        triggers = state["triggers"]
        stick_dirs = state["stick_directions"]

        current_inputs: Dict[str, bool] = {
            # Face buttons
            "A": buttons.get("A", False),
            "B": buttons.get("B", False),
            "X": buttons.get("X", False),
            "Y": buttons.get("Y", False),
            # Bumpers
            "LB": buttons.get("LB", False),
            "RB": buttons.get("RB", False),
            # Triggers (Digital threshold)
            "LT": triggers.get("LT_pressed", False),
            "RT": triggers.get("RT_pressed", False),
            # Stick clicks
            "LS_Click": buttons.get("LS_Click", False),
            "RS_Click": buttons.get("RS_Click", False),
            # System
            "Back": buttons.get("Back", False),
            "Start": buttons.get("Start", False),
            "Guide": buttons.get("Guide", False),
            # D-Pad
            "DPad_Up": buttons.get("DPad_Up", False),
            "DPad_Down": buttons.get("DPad_Down", False),
            "DPad_Left": buttons.get("DPad_Left", False),
            "DPad_Right": buttons.get("DPad_Right", False),
            # Left Stick digital 4-way
            "LS_Up": stick_dirs.get("LS_Up", False) if self._left_stick_mode == "directional" else False,
            "LS_Down": stick_dirs.get("LS_Down", False) if self._left_stick_mode == "directional" else False,
            "LS_Left": stick_dirs.get("LS_Left", False) if self._left_stick_mode == "directional" else False,
            "LS_Right": stick_dirs.get("LS_Right", False) if self._left_stick_mode == "directional" else False,
            # Right Stick digital 4-way
            "RS_Up": stick_dirs.get("RS_Up", False) if self._right_stick_mode == "directional" else False,
            "RS_Down": stick_dirs.get("RS_Down", False) if self._right_stick_mode == "directional" else False,
            "RS_Left": stick_dirs.get("RS_Left", False) if self._right_stick_mode == "directional" else False,
            "RS_Right": stick_dirs.get("RS_Right", False) if self._right_stick_mode == "directional" else False,
        }

        # 2. Process edge detection for each input
        for inp_name, is_pressed in current_inputs.items():
            was_pressed = self._prev_physical_inputs.get(inp_name, False)
            mapping = self._mappings.get(inp_name)

            if not mapping or mapping.get("type") == "none" or not mapping.get("target"):
                self._prev_physical_inputs[inp_name] = is_pressed
                continue

            mode = mapping.get("mode", "normal")

            # --- Just Pressed Transition (0 -> 1) ---
            if is_pressed and not was_pressed:
                if mode == "normal":
                    self._dispatch_action_down(mapping)
                elif mode == "toggle":
                    # Flip toggle latch
                    latched = not self._toggle_latched.get(inp_name, False)
                    self._toggle_latched[inp_name] = latched
                    if latched:
                        self._dispatch_action_down(mapping)
                    else:
                        self._dispatch_action_up(mapping)
                elif mode == "turbo":
                    rate = max(1, min(50, int(mapping.get("turbo_rate", 10))))
                    interval = 1.0 / (rate * 2)  # half cycle down, half cycle up
                    self._dispatch_action_down(mapping)
                    self._turbo_states[inp_name] = {
                        "is_down": True,
                        "next_toggle": current_time + interval,
                        "interval": interval,
                        "mapping": mapping
                    }

            # --- Continuously Held (1 -> 1) ---
            elif is_pressed and was_pressed:
                if mode == "turbo" and inp_name in self._turbo_states:
                    t_info = self._turbo_states[inp_name]
                    if current_time >= t_info["next_toggle"]:
                        t_info["is_down"] = not t_info["is_down"]
                        t_info["next_toggle"] = current_time + t_info["interval"]
                        if t_info["is_down"]:
                            self._dispatch_action_down(mapping)
                        else:
                            self._dispatch_action_up(mapping)

            # --- Just Released Transition (1 -> 0) ---
            elif not is_pressed and was_pressed:
                if mode == "normal":
                    self._dispatch_action_up(mapping)
                elif mode == "turbo":
                    if inp_name in self._turbo_states:
                        del self._turbo_states[inp_name]
                    self._dispatch_action_up(mapping)
                # Toggle mode deliberately ignores release of physical button

            self._prev_physical_inputs[inp_name] = is_pressed

        # 3. Process Analog Mouse Cursor Emulation (Left or Right stick)
        self._process_mouse_look(state)

    def _process_mouse_look(self, state: Dict[str, Any]):
        """Convert analog stick deflection into buttery smooth mouse cursor movement."""
        mouse_stick = None
        if self._right_stick_mode == "mouse":
            mouse_stick = state["right_stick"]
        elif self._left_stick_mode == "mouse":
            mouse_stick = state["left_stick"]

        if not mouse_stick:
            return

        mag = mouse_stick["magnitude"]
        if mag <= 0.001:
            self._accum_mouse_x = 0.0
            self._accum_mouse_y = 0.0
            return

        # Curve processing
        if self._mouse_curve == "exponential":
            scaled_speed = (mag ** 1.8) * self._mouse_speed
        else:
            scaled_speed = mag * self._mouse_speed

        dir_x = mouse_stick["x"] / mag if mag > 0 else 0.0
        dir_y = mouse_stick["y"] / mag if mag > 0 else 0.0

        # Invert Y for screen coordinates (Windows Y goes down, stick Y goes up)
        step_fx = dir_x * scaled_speed
        step_fy = -dir_y * scaled_speed

        # Sub-pixel accumulation
        self._accum_mouse_x += step_fx
        self._accum_mouse_y += step_fy

        dx_int = int(self._accum_mouse_x)
        dy_int = int(self._accum_mouse_y)

        if dx_int != 0 or dy_int != 0:
            self.sender.mouse_move(dx_int, dy_int)
            self._accum_mouse_x -= dx_int
            self._accum_mouse_y -= dy_int

    def _dispatch_action_down(self, mapping: Dict[str, Any]):
        """Send key down or mouse down."""
        act_type = mapping.get("type")
        target = mapping.get("target")

        if act_type == "key" and target:
            self.sender.key_down(target)
        elif act_type == "mouse" and target:
            if target in ("Mouse_Wheel_Up", "Mouse_Wheel_Down"):
                delta = 1 if target == "Mouse_Wheel_Up" else -1
                self.sender.mouse_wheel(delta)
            else:
                self.sender.mouse_down(target)
        elif act_type == "combo" and target:
            # Parse combo e.g. "Ctrl+Shift+Esc" or "Alt+Tab"
            keys = [k.strip() for k in target.replace("+", " ").split()]
            self.sender.send_key_combo_down(keys)

    def _dispatch_action_up(self, mapping: Dict[str, Any]):
        """Send key up or mouse up."""
        act_type = mapping.get("type")
        target = mapping.get("target")

        if act_type == "key" and target:
            self.sender.key_up(target)
        elif act_type == "mouse" and target:
            if target not in ("Mouse_Wheel_Up", "Mouse_Wheel_Down"):
                self.sender.mouse_up(target)
        elif act_type == "combo" and target:
            keys = [k.strip() for k in target.replace("+", " ").split()]
            self.sender.send_key_combo_up(keys)

    def _dispatch_ui_update(self, state: Dict[str, Any]):
        """Dispatch throttled UI update callback for visualizer rendering."""
        if not self.on_ui_update:
            return

        pressed_set: Set[str] = set()
        for k, v in self._prev_physical_inputs.items():
            if v:
                pressed_set.add(k)

        summary = {
            "connected": state["connected"],
            "packet_number": state["packet_number"],
            "pressed_inputs": pressed_set,
            "left_stick": state["left_stick"],
            "right_stick": state["right_stick"],
            "triggers": state["triggers"],
            "actual_hz": self.actual_hz,
            "is_active": self.is_active(),
            "active_profile": self.active_profile.get("name", "None")
        }

        try:
            self.on_ui_update(summary)
        except Exception:
            pass

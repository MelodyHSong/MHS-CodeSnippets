# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: profiles.py
# ☆ Description: Xbox One controller mapping profiles, presets, and serialization engine.
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import json
import os
import copy
from typing import Dict, Any, List, Optional

# List of all standard Xbox One controller mappable inputs (24 distinct physical inputs)
CONTROLLER_INPUTS = [
    # Face Buttons
    "A", "B", "X", "Y",
    # Bumpers & Triggers
    "LB", "RB", "LT", "RT",
    # Thumbstick Clicks
    "LS_Click", "RS_Click",
    # System / Menu
    "Back", "Start", "Guide",
    # D-Pad
    "DPad_Up", "DPad_Down", "DPad_Left", "DPad_Right",
    # Left Thumbstick (Digital 4-way)
    "LS_Up", "LS_Down", "LS_Left", "LS_Right",
    # Right Thumbstick (Digital 4-way)
    "RS_Up", "RS_Down", "RS_Left", "RS_Right"
]

DEFAULT_PROFILES: Dict[str, Dict[str, Any]] = {
    "FPS & Action (WASD + Mouse)": {
        "name": "FPS & Action (WASD + Mouse)",
        "description": "Standard modern first-person shooter layout with WASD movement and smooth analog mouse aim.",
        "left_stick_mode": "directional",     # "directional", "mouse", "disabled"
        "right_stick_mode": "mouse",          # "directional", "mouse", "disabled"
        "mouse_speed": 16.0,
        "mouse_curve": "exponential",         # "linear", "exponential"
        "deadzones": {
            "left_stick": 7849,
            "right_stick": 8689,
            "triggers": 30
        },
        "mappings": {
            # Face Buttons
            "A": {"type": "key", "target": "Space", "mode": "normal", "turbo_rate": 10},
            "B": {"type": "key", "target": "C", "mode": "normal", "turbo_rate": 10},
            "X": {"type": "key", "target": "R", "mode": "normal", "turbo_rate": 10},
            "Y": {"type": "key", "target": "E", "mode": "normal", "turbo_rate": 10},
            # Bumpers & Triggers
            "LB": {"type": "key", "target": "LShift", "mode": "normal", "turbo_rate": 10},
            "RB": {"type": "key", "target": "G", "mode": "normal", "turbo_rate": 10},
            "LT": {"type": "mouse", "target": "Mouse_Right", "mode": "normal", "turbo_rate": 10},
            "RT": {"type": "mouse", "target": "Mouse_Left", "mode": "normal", "turbo_rate": 10},
            # Thumbstick Clicks
            "LS_Click": {"type": "key", "target": "LShift", "mode": "normal", "turbo_rate": 10},
            "RS_Click": {"type": "key", "target": "F", "mode": "normal", "turbo_rate": 10},
            # System
            "Back": {"type": "key", "target": "Tab", "mode": "normal", "turbo_rate": 10},
            "Start": {"type": "key", "target": "Escape", "mode": "normal", "turbo_rate": 10},
            "Guide": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            # D-Pad (Weapons / Items)
            "DPad_Up": {"type": "key", "target": "1", "mode": "normal", "turbo_rate": 10},
            "DPad_Down": {"type": "key", "target": "2", "mode": "normal", "turbo_rate": 10},
            "DPad_Left": {"type": "key", "target": "3", "mode": "normal", "turbo_rate": 10},
            "DPad_Right": {"type": "key", "target": "4", "mode": "normal", "turbo_rate": 10},
            # Left Stick (WASD)
            "LS_Up": {"type": "key", "target": "W", "mode": "normal", "turbo_rate": 10},
            "LS_Down": {"type": "key", "target": "S", "mode": "normal", "turbo_rate": 10},
            "LS_Left": {"type": "key", "target": "A", "mode": "normal", "turbo_rate": 10},
            "LS_Right": {"type": "key", "target": "D", "mode": "normal", "turbo_rate": 10},
            # Right Stick (Unused for keys because mode is mouse)
            "RS_Up": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Down": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Left": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Right": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
        }
    },
    "Retro Platformer & Arcade": {
        "name": "Retro Platformer & Arcade",
        "description": "Ideal for retro emulation, 2D platformers, and fighting games.",
        "left_stick_mode": "directional",
        "right_stick_mode": "directional",
        "mouse_speed": 12.0,
        "mouse_curve": "linear",
        "deadzones": {
            "left_stick": 7849,
            "right_stick": 8689,
            "triggers": 30
        },
        "mappings": {
            "A": {"type": "key", "target": "Z", "mode": "normal", "turbo_rate": 15},
            "B": {"type": "key", "target": "X", "mode": "normal", "turbo_rate": 15},
            "X": {"type": "key", "target": "A", "mode": "normal", "turbo_rate": 15},
            "Y": {"type": "key", "target": "S", "mode": "normal", "turbo_rate": 15},
            "LB": {"type": "key", "target": "Q", "mode": "normal", "turbo_rate": 10},
            "RB": {"type": "key", "target": "W", "mode": "normal", "turbo_rate": 10},
            "LT": {"type": "key", "target": "LShift", "mode": "normal", "turbo_rate": 10},
            "RT": {"type": "key", "target": "Space", "mode": "normal", "turbo_rate": 10},
            "LS_Click": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Click": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "Back": {"type": "key", "target": "Escape", "mode": "normal", "turbo_rate": 10},
            "Start": {"type": "key", "target": "Enter", "mode": "normal", "turbo_rate": 10},
            "Guide": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "DPad_Up": {"type": "key", "target": "Up", "mode": "normal", "turbo_rate": 10},
            "DPad_Down": {"type": "key", "target": "Down", "mode": "normal", "turbo_rate": 10},
            "DPad_Left": {"type": "key", "target": "Left", "mode": "normal", "turbo_rate": 10},
            "DPad_Right": {"type": "key", "target": "Right", "mode": "normal", "turbo_rate": 10},
            "LS_Up": {"type": "key", "target": "Up", "mode": "normal", "turbo_rate": 10},
            "LS_Down": {"type": "key", "target": "Down", "mode": "normal", "turbo_rate": 10},
            "LS_Left": {"type": "key", "target": "Left", "mode": "normal", "turbo_rate": 10},
            "LS_Right": {"type": "key", "target": "Right", "mode": "normal", "turbo_rate": 10},
            "RS_Up": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Down": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Left": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Right": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
        }
    },
    "Desktop Navigator & Media": {
        "name": "Desktop Navigator & Media",
        "description": "Navigate Windows, control volume & media, and browse from your couch.",
        "left_stick_mode": "mouse",
        "right_stick_mode": "mouse",
        "mouse_speed": 18.0,
        "mouse_curve": "exponential",
        "deadzones": {
            "left_stick": 7849,
            "right_stick": 8689,
            "triggers": 30
        },
        "mappings": {
            "A": {"type": "key", "target": "Enter", "mode": "normal", "turbo_rate": 10},
            "B": {"type": "key", "target": "Backspace", "mode": "normal", "turbo_rate": 10},
            "X": {"type": "key", "target": "LWin", "mode": "normal", "turbo_rate": 10},
            "Y": {"type": "key", "target": "MediaPlayPause", "mode": "normal", "turbo_rate": 10},
            "LB": {"type": "mouse", "target": "Mouse_Wheel_Up", "mode": "turbo", "turbo_rate": 15},
            "RB": {"type": "mouse", "target": "Mouse_Wheel_Down", "mode": "turbo", "turbo_rate": 15},
            "LT": {"type": "mouse", "target": "Mouse_Right", "mode": "normal", "turbo_rate": 10},
            "RT": {"type": "mouse", "target": "Mouse_Left", "mode": "normal", "turbo_rate": 10},
            "LS_Click": {"type": "mouse", "target": "Mouse_Middle", "mode": "normal", "turbo_rate": 10},
            "RS_Click": {"type": "combo", "target": "Alt+Tab", "mode": "normal", "turbo_rate": 10},
            "Back": {"type": "key", "target": "Escape", "mode": "normal", "turbo_rate": 10},
            "Start": {"type": "key", "target": "LWin", "mode": "normal", "turbo_rate": 10},
            "Guide": {"type": "combo", "target": "Win+D", "mode": "normal", "turbo_rate": 10},
            "DPad_Up": {"type": "key", "target": "VolumeUp", "mode": "turbo", "turbo_rate": 10},
            "DPad_Down": {"type": "key", "target": "VolumeDown", "mode": "turbo", "turbo_rate": 10},
            "DPad_Left": {"type": "key", "target": "MediaPrev", "mode": "normal", "turbo_rate": 10},
            "DPad_Right": {"type": "key", "target": "MediaNext", "mode": "normal", "turbo_rate": 10},
            "LS_Up": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "LS_Down": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "LS_Left": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "LS_Right": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Up": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Down": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Left": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
            "RS_Right": {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10},
        }
    }
}


class ProfileManager:
    """Manages active profiles, custom user profiles, and storage."""

    def __init__(self, config_data: Optional[Dict[str, Any]] = None):
        self.profiles: Dict[str, Dict[str, Any]] = copy.deepcopy(DEFAULT_PROFILES)
        self.active_profile_name: str = "FPS & Action (WASD + Mouse)"

        if config_data:
            self.load_from_config(config_data)

    def get_active_profile(self) -> Dict[str, Any]:
        """Return reference to currently active profile dict."""
        if self.active_profile_name not in self.profiles:
            self.active_profile_name = list(self.profiles.keys())[0]
        return self.profiles[self.active_profile_name]

    def set_active_profile(self, name: str) -> bool:
        """Switch active profile by name."""
        if name in self.profiles:
            self.active_profile_name = name
            return True
        return False

    def list_profile_names(self) -> List[str]:
        """Return list of profile names."""
        return list(self.profiles.keys())

    def create_profile(self, name: str, base_name: Optional[str] = None) -> bool:
        """Create a new profile, optionally cloned from an existing one."""
        name = name.strip()
        if not name or name in self.profiles:
            return False

        if base_name and base_name in self.profiles:
            new_p = copy.deepcopy(self.profiles[base_name])
            new_p["name"] = name
            new_p["description"] = f"Custom profile cloned from {base_name}"
        else:
            new_p = {
                "name": name,
                "description": "Custom user profile",
                "left_stick_mode": "directional",
                "right_stick_mode": "mouse",
                "mouse_speed": 16.0,
                "mouse_curve": "exponential",
                "deadzones": {"left_stick": 7849, "right_stick": 8689, "triggers": 30},
                "mappings": {inp: {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10} for inp in CONTROLLER_INPUTS}
            }

        self.profiles[name] = new_p
        self.active_profile_name = name
        return True

    def delete_profile(self, name: str) -> bool:
        """Delete a profile (prevents deleting last remaining profile)."""
        if len(self.profiles) <= 1 or name not in self.profiles:
            return False

        del self.profiles[name]
        if self.active_profile_name == name:
            self.active_profile_name = list(self.profiles.keys())[0]
        return True

    def rename_profile(self, old_name: str, new_name: str) -> bool:
        """Rename an existing profile."""
        new_name = new_name.strip()
        if not new_name or old_name not in self.profiles or new_name in self.profiles:
            return False

        p = self.profiles.pop(old_name)
        p["name"] = new_name
        self.profiles[new_name] = p
        if self.active_profile_name == old_name:
            self.active_profile_name = new_name
        return True

    def export_profile_json(self, name: str, filepath: str) -> bool:
        """Export a single profile to a standalone JSON file."""
        if name not in self.profiles:
            return False
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(self.profiles[name], f, indent=2)
            return True
        except Exception:
            return False

    def import_profile_json(self, filepath: str) -> Optional[str]:
        """Import a profile from a standalone JSON file. Returns imported profile name."""
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            name = data.get("name", "Imported Profile")
            base_name = name
            count = 1
            while name in self.profiles:
                count += 1
                name = f"{base_name} ({count})"

            data["name"] = name
            self._validate_profile_structure(data)
            self.profiles[name] = data
            self.active_profile_name = name
            return name
        except Exception:
            return None

    def _validate_profile_structure(self, p: Dict[str, Any]):
        """Ensure all required keys and controller inputs exist in the profile."""
        if "mappings" not in p or not isinstance(p["mappings"], dict):
            p["mappings"] = {}
        for inp in CONTROLLER_INPUTS:
            if inp not in p["mappings"]:
                p["mappings"][inp] = {"type": "none", "target": "", "mode": "normal", "turbo_rate": 10}
        if "deadzones" not in p:
            p["deadzones"] = {"left_stick": 7849, "right_stick": 8689, "triggers": 30}
        p.setdefault("left_stick_mode", "directional")
        p.setdefault("right_stick_mode", "mouse")
        p.setdefault("mouse_speed", 16.0)
        p.setdefault("mouse_curve", "exponential")

    def to_config_dict(self) -> Dict[str, Any]:
        """Serialize profiles state for saving in config.json."""
        return {
            "active_profile": self.active_profile_name,
            "profiles": self.profiles
        }

    def load_from_config(self, config_data: Dict[str, Any]):
        """Load profiles state from config dictionary."""
        saved_profiles = config_data.get("profiles")
        if saved_profiles and isinstance(saved_profiles, dict):
            for name, p in saved_profiles.items():
                self._validate_profile_structure(p)
                self.profiles[name] = p

        saved_active = config_data.get("active_profile")
        if saved_active and saved_active in self.profiles:
            self.active_profile_name = saved_active

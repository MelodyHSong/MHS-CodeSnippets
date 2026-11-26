# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: presets.py
# ☆ Description: Curated Resolution Presets & Custom Profile Manager
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import json
import os
from typing import List, Dict, Any, Optional


BUILTIN_PRESETS: List[Dict[str, Any]] = [
    # ── Picture-by-Picture (PBP) & Split Screen ───────────────────────
    {
        "category": "Picture-by-Picture (PBP)",
        "name": "1920x2160 (Samsung 4K PBP Native 1:1)",
        "width": 1920,
        "height": 2160,
        "aspect": "8:9",
        "recommended_hz": [60],
        "description": "Native physical 1:1 resolution for Samsung 4K monitors (U28E590 / S28E590) in Picture-by-Picture (PBP) mode. Fixes blurry 1280x1440 scaling with 4.15 million crystal-clear pixels.",
    },
    {
        "category": "Picture-by-Picture (PBP)",
        "name": "1280x1440 (Scaled PBP 8:9 Fallback)",
        "width": 1280,
        "height": 1440,
        "aspect": "8:9",
        "recommended_hz": [60],
        "description": "Lower-resolution scaled 8:9 fallback mode (66% native resolution). Use 1920x2160 instead for full sharpness.",
    },
    {
        "category": "Picture-by-Picture (PBP)",
        "name": "3840x1080 (32:9 Horizontal Split)",
        "width": 3840,
        "height": 1080,
        "aspect": "32:9",
        "recommended_hz": [60],
        "description": "Horizontal split-screen mode across the top or bottom half of a 4K monitor.",
    },
    # ── Competitive & Stretched ───────────────────────────────────────
    {
        "category": "Competitive / Stretched",
        "name": "1440x1080 (HD 4:3 Stretched)",
        "width": 1440,
        "height": 1080,
        "aspect": "4:3",
        "recommended_hz": [144, 165, 240, 280, 360],
        "description": "The gold-standard stretched resolution for CS2 & Apex. Crisp 1080p vertical clarity with wider player models.",
    },
    {
        "category": "Competitive / Stretched",
        "name": "1280x960 (CS Classic 4:3)",
        "width": 1280,
        "height": 960,
        "aspect": "4:3",
        "recommended_hz": [144, 165, 240, 360],
        "description": "Most popular resolution among Counter-Strike esports professionals. Fast frame pacing and optimal model width.",
    },
    {
        "category": "Competitive / Stretched",
        "name": "1024x768 (Legacy Pro 4:3)",
        "width": 1024,
        "height": 768,
        "aspect": "4:3",
        "recommended_hz": [144, 240],
        "description": "Legacy 4:3 tournament resolution. Maximum FPS throughput for low-latency competitive play.",
    },
    {
        "category": "Competitive / Stretched",
        "name": "1280x1024 (5:4 Ultra-Stretched)",
        "width": 1280,
        "height": 1024,
        "aspect": "5:4",
        "recommended_hz": [144, 240],
        "description": "5:4 aspect ratio creates significantly wider hitboxes and targets than 4:3 without letterboxing.",
    },
    {
        "category": "Competitive / Stretched",
        "name": "1728x1080 (16:10 Stretched)",
        "width": 1728,
        "height": 1080,
        "aspect": "16:10",
        "recommended_hz": [144, 165, 240],
        "description": "Subtle stretch that preserves high fidelity while giving slight target enlargement and vertical FOV.",
    },
    {
        "category": "Competitive / Stretched",
        "name": "1680x1050 (16:10 WS Pro)",
        "width": 1680,
        "height": 1050,
        "aspect": "16:10",
        "recommended_hz": [120, 144, 240],
        "description": "Classic 16:10 widescreen gaming resolution balancing field of view with frame rate.",
    },

    # ── Ultrawide Emulation on 16:9 ───────────────────────────────────
    {
        "category": "Ultrawide / Cinema",
        "name": "1920x810 (21:9 Cinematic Letterbox)",
        "width": 1920,
        "height": 810,
        "aspect": "21:9",
        "recommended_hz": [60, 120, 144],
        "description": "Simulates 21:9 ultrawide monitor on standard 1080p display. Massive peripheral vision in racing, flight, and RPGs.",
    },
    {
        "category": "Ultrawide / Cinema",
        "name": "2560x1080 (21:9 Ultrawide FHD)",
        "width": 2560,
        "height": 1080,
        "aspect": "21:9",
        "recommended_hz": [60, 75, 144],
        "description": "Native 21:9 ultrawide format with full horizontal peripheral expansion.",
    },
    {
        "category": "Ultrawide / Cinema",
        "name": "3840x1620 (21:9 on 4K Display)",
        "width": 3840,
        "height": 1620,
        "aspect": "21:9",
        "recommended_hz": [60, 120, 144],
        "description": "Ultra HD 4K 21:9 aspect ratio emulation with razor-sharp pixel density.",
    },
    {
        "category": "Ultrawide / Cinema",
        "name": "3840x1080 (32:9 Super Ultrawide)",
        "width": 3840,
        "height": 1080,
        "aspect": "32:9",
        "recommended_hz": [60, 120, 144],
        "description": "Double 1080p side-by-side super ultrawide panoramic emulation.",
    },

    # ── Downsampling / Super Resolution (DSR) ─────────────────────────
    {
        "category": "Super Resolution (DSR)",
        "name": "2560x1440 (1440p DSR on 1080p)",
        "width": 2560,
        "height": 1440,
        "aspect": "16:9",
        "recommended_hz": [60, 120, 144],
        "description": "1.77x downsampling super resolution. Eliminates aliasing and shimmer across 3D games.",
    },
    {
        "category": "Super Resolution (DSR)",
        "name": "2880x1620 (1.5x DSR on 1080p)",
        "width": 2880,
        "height": 1620,
        "aspect": "16:9",
        "recommended_hz": [60, 120],
        "description": "2.25x total pixel downsampling for pristine image stability without full 4K GPU overhead.",
    },
    {
        "category": "Super Resolution (DSR)",
        "name": "3840x2160 (4K UHD DSR)",
        "width": 3840,
        "height": 2160,
        "aspect": "16:9",
        "recommended_hz": [60, 120, 144],
        "description": "Exact 4:1 pixel mapping downsample on 1080p displays for flawless anti-aliasing.",
    },

    # ── Streaming & Content Creation ──────────────────────────────────
    {
        "category": "Streaming & Creator",
        "name": "1664x936 (Twitch 936p Sweet Spot)",
        "width": 1664,
        "height": 936,
        "aspect": "16:9",
        "recommended_hz": [60, 120, 144],
        "description": "Exact 16:9 resolution perfectly divisible by 8 and 16. Best compression quality under 6000 kbps Twitch cap.",
    },
    {
        "category": "Streaming & Creator",
        "name": "1536x864 (864p High Bitrate Efficiency)",
        "width": 1536,
        "height": 864,
        "aspect": "16:9",
        "recommended_hz": [60, 120],
        "description": "Macroblock-aligned 16:9 resolution offering high clarity at moderate 4500-5000 kbps bitrates.",
    },
    {
        "category": "Streaming & Creator",
        "name": "1280x720 (720p HD Standard)",
        "width": 1280,
        "height": 720,
        "aspect": "16:9",
        "recommended_hz": [60, 120, 144],
        "description": "Standard 720p high-efficiency broadcast format.",
    },
]


class PresetManager:
    """Manages built-in resolution templates and user-created custom presets."""

    def __init__(self, config_presets: Optional[List[Dict[str, Any]]] = None):
        self.user_presets: List[Dict[str, Any]] = config_presets or []

    def get_all_presets(self) -> List[Dict[str, Any]]:
        all_list = list(BUILTIN_PRESETS)
        for u in self.user_presets:
            item = dict(u)
            item["category"] = "User Presets"
            all_list.append(item)
        return all_list

    def add_user_preset(self, name: str, width: int, height: int, refresh_rate: int, description: str = "") -> Dict[str, Any]:
        preset = {
            "category": "User Presets",
            "name": name,
            "width": width,
            "height": height,
            "aspect": f"{width}:{height}",
            "recommended_hz": [refresh_rate],
            "description": description or f"Custom resolution {width}x{height} @ {refresh_rate}Hz",
        }
        # Avoid duplicate names
        self.user_presets = [p for p in self.user_presets if p.get("name") != name]
        self.user_presets.append(preset)
        return preset

    def remove_user_preset(self, name: str) -> bool:
        init_len = len(self.user_presets)
        self.user_presets = [p for p in self.user_presets if p.get("name") != name]
        return len(self.user_presets) < init_len

    def export_presets_json(self, file_path: str) -> None:
        data = {
            "format": "CustomResolutionAdapter",
            "version": "1.0",
            "presets": self.user_presets,
        }
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def import_presets_json(self, file_path: str) -> int:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        imported = data.get("presets", [])
        added = 0
        for p in imported:
            if "name" in p and "width" in p and "height" in p:
                self.user_presets = [x for x in self.user_presets if x.get("name") != p["name"]]
                self.user_presets.append(p)
                added += 1
        return added

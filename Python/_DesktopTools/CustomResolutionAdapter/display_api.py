# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: display_api.py
# ☆ Description: Windows Display Configuration, Multi-Monitor Enumeration, EDID Parser & Mode Switching API
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import sys
import os
import time
import winreg
import ctypes
from ctypes import wintypes
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# ==============================================================================
# ☆ WIN32 API CONSTANTS & STRUCTURES
# ==============================================================================
CCHDEVICENAME = 32
CCHFORMNAME = 32

# Display Device State Flags
DISPLAY_DEVICE_ATTACHED_TO_DESKTOP = 0x00000001
DISPLAY_DEVICE_MULTI_DRIVER = 0x00000002
DISPLAY_DEVICE_PRIMARY_DEVICE = 0x00000004
DISPLAY_DEVICE_MIRRORING_DRIVER = 0x00000008
DISPLAY_DEVICE_VGA_COMPATIBLE = 0x00000010
DISPLAY_DEVICE_REMOVABLE = 0x00000020
DISPLAY_DEVICE_MODESPRUNED = 0x08000000
DISPLAY_DEVICE_ACTIVE = 0x00000001
DISPLAY_DEVICE_ATTACHED = 0x00000002

# EnumDisplaySettings modes
ENUM_CURRENT_SETTINGS = -1
ENUM_REGISTRY_SETTINGS = -2

# ChangeDisplaySettingsEx Flags
CDS_UPDATEREGISTRY = 0x00000001
CDS_TEST = 0x00000002
CDS_FULLSCREEN = 0x00000004
CDS_GLOBAL = 0x00000008
CDS_SET_PRIMARY = 0x00000010
CDS_VIDEOPARAMETERS = 0x00000020
CDS_ENABLE_UNSAFE_MODES = 0x00000200
CDS_DISABLE_UNSAFE_MODES = 0x00000400
CDS_RESET = 0x40000000
CDS_NORESET = 0x10000000

# ChangeDisplaySettingsEx Return Values
DISP_CHANGE_SUCCESSFUL = 0
DISP_CHANGE_RESTART = 1
DISP_CHANGE_FAILED = -1
DISP_CHANGE_BADMODE = -2
DISP_CHANGE_NOTUPDATED = -3
DISP_CHANGE_BADFLAGS = -4
DISP_CHANGE_BADPARAM = -5
DISP_CHANGE_BADDUALVIEW = -6

# DEVMODE dmFields
DM_ORIENTATION = 0x00000001
DM_PAPERSIZE = 0x00000002
DM_PAPERLENGTH = 0x00000004
DM_PAPERWIDTH = 0x00000008
DM_SCALE = 0x00000010
DM_COPIES = 0x00000100
DM_DEFAULTSOURCE = 0x00000200
DM_PRINTQUALITY = 0x00000400
DM_COLOR = 0x00000800
DM_DUPLEX = 0x00001000
DM_YRESOLUTION = 0x00002000
DM_TTOPTION = 0x00004000
DM_COLLATE = 0x00008000
DM_FORMNAME = 0x00010000
DM_LOGPIXELS = 0x00020000
DM_BITSPERPEL = 0x00040000
DM_PELSWIDTH = 0x00080000
DM_PELSHEIGHT = 0x00100000
DM_DISPLAYFLAGS = 0x00200000
DM_DISPLAYFREQUENCY = 0x00400000
DM_DISPLAYORIENTATION = 0x00800000
DM_DISPLAYFIXEDOUTPUT = 0x20000000

# Orientation constants
DMDO_DEFAULT = 0
DMDO_90 = 1
DMDO_180 = 2
DMDO_270 = 3

# Virtual Key Codes for Driver Restart
VK_LWIN = 0x5B
VK_CONTROL = 0x11
VK_SHIFT = 0x10
VK_KEY_B = 0x42
KEYEVENTF_KEYUP = 0x0002


class DISPLAY_DEVICEW(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("DeviceName", wintypes.WCHAR * 32),
        ("DeviceString", wintypes.WCHAR * 128),
        ("StateFlags", wintypes.DWORD),
        ("DeviceID", wintypes.WCHAR * 128),
        ("DeviceKey", wintypes.WCHAR * 128),
    ]


class DEVMODEW(ctypes.Structure):
    _fields_ = [
        ("dmDeviceName", wintypes.WCHAR * CCHDEVICENAME),
        ("dmSpecVersion", wintypes.WORD),
        ("dmDriverVersion", wintypes.WORD),
        ("dmSize", wintypes.WORD),
        ("dmDriverExtra", wintypes.WORD),
        ("dmFields", wintypes.DWORD),
        ("dmOrientation", wintypes.SHORT),
        ("dmPaperSize", wintypes.SHORT),
        ("dmPaperLength", wintypes.SHORT),
        ("dmPaperWidth", wintypes.SHORT),
        ("dmScale", wintypes.SHORT),
        ("dmCopies", wintypes.SHORT),
        ("dmDefaultSource", wintypes.SHORT),
        ("dmPrintQuality", wintypes.SHORT),
        ("dmColor", wintypes.SHORT),
        ("dmDuplex", wintypes.SHORT),
        ("dmYResolution", wintypes.SHORT),
        ("dmTTOption", wintypes.SHORT),
        ("dmCollate", wintypes.SHORT),
        ("dmFormName", wintypes.WCHAR * CCHFORMNAME),
        ("dmLogPixels", wintypes.WORD),
        ("dmBitsPerPel", wintypes.DWORD),
        ("dmPelsWidth", wintypes.DWORD),
        ("dmPelsHeight", wintypes.DWORD),
        ("dmDisplayFlags", wintypes.DWORD),
        ("dmDisplayFrequency", wintypes.DWORD),
        ("dmICMMethod", wintypes.DWORD),
        ("dmICMIntent", wintypes.DWORD),
        ("dmMediaType", wintypes.DWORD),
        ("dmDitherType", wintypes.DWORD),
        ("dmReserved1", wintypes.DWORD),
        ("dmReserved2", wintypes.DWORD),
        ("dmPanningWidth", wintypes.DWORD),
        ("dmPanningHeight", wintypes.DWORD),
    ]


# Data classes for clean presentation
@dataclass
class DisplayModeInfo:
    width: int
    height: int
    refresh_rate: int
    bits_per_pel: int
    orientation: int = 0

    @property
    def aspect_ratio_str(self) -> str:
        def gcd(a, b):
            while b:
                a, b = b, a % b
            return a
        g = gcd(self.width, self.height)
        rw, rh = self.width // g, self.height // g
        if rw == 8 and rh == 5:
            return "16:10"
        if rw == 64 and rh == 27:
            return "21:9"
        if rw == 43 and rh == 18:
            return "21:9"
        return f"{rw}:{rh}"

    @property
    def label(self) -> str:
        return f"{self.width}x{self.height} @ {self.refresh_rate}Hz ({self.bits_per_pel}-bit, {self.aspect_ratio_str})"


@dataclass
class MonitorInfo:
    device_name: str           # e.g., \\.\DISPLAY1
    adapter_name: str          # e.g., AMD Radeon RX 6700 XT
    monitor_name: str          # e.g., LG UltraGear 27GN800 or Generic PnP Monitor
    hardware_id: str           # e.g., MONITOR\GSM5BB8\{...}
    device_key: str            # Registry path in CurrentControlSet
    is_primary: bool
    is_attached: bool
    current_mode: Optional[DisplayModeInfo]
    registry_mode: Optional[DisplayModeInfo]
    supported_modes: List[DisplayModeInfo] = field(default_factory=list)
    edid_raw: Optional[bytes] = None
    edid_parsed: Dict[str, Any] = field(default_factory=dict)
    registry_path: str = ""


# ==============================================================================
# ☆ EDID PARSING UTILITY
# ==============================================================================
def parse_edid(edid_bytes: bytes) -> Dict[str, Any]:
    """Extract manufacturer, monitor model name, serial, and detailed timing from raw EDID bytes."""
    res: Dict[str, Any] = {
        "valid": False,
        "manufacturer": "Unknown",
        "product_code": 0,
        "serial_number": "",
        "model_name": "",
        "edid_version": "",
        "max_h_size_cm": 0,
        "max_v_size_cm": 0,
        "gamma": 0.0,
        "detailed_timings": [],
    }

    if not edid_bytes or len(edid_bytes) < 128:
        return res

    # Validate 8-byte EDID header 00 FF FF FF FF FF FF 00
    if edid_bytes[:8] != b"\x00\xFF\xFF\xFF\xFF\xFF\xFF\x00":
        return res

    res["valid"] = True
    # Manufacturer code (bits 14-0 in big-endian across byte 8-9)
    mfg_raw = (edid_bytes[8] << 8) | edid_bytes[9]
    c1 = chr(((mfg_raw >> 10) & 0x1F) + 64)
    c2 = chr(((mfg_raw >> 5) & 0x1F) + 64)
    c3 = chr((mfg_raw & 0x1F) + 64)
    res["manufacturer"] = f"{c1}{c2}{c3}"

    # Product code (bytes 10-11, little endian)
    res["product_code"] = edid_bytes[10] | (edid_bytes[11] << 8)

    # EDID Version / Revision (bytes 18, 19)
    res["edid_version"] = f"{edid_bytes[18]}.{edid_bytes[19]}"

    # Physical screen size in cm (bytes 21, 22)
    res["max_h_size_cm"] = edid_bytes[21]
    res["max_v_size_cm"] = edid_bytes[22]

    # Gamma (byte 23: (value + 100) / 100)
    if edid_bytes[23] != 0xFF:
        res["gamma"] = round((edid_bytes[23] + 100) / 100.0, 2)

    # Four 18-byte descriptors starting at offset 54, 72, 90, 108
    for offset in (54, 72, 90, 108):
        block = edid_bytes[offset:offset + 18]
        if len(block) < 18:
            continue

        # Check if descriptor block is a display descriptor (first two bytes 0x00 0x00)
        if block[0] == 0 and block[1] == 0:
            tag = block[3]
            if tag == 0xFC:
                # Monitor Model Name
                text = block[5:].split(b"\x0a")[0].decode("ascii", errors="replace").strip()
                if text:
                    res["model_name"] = text
            elif tag == 0xFF:
                # Monitor Serial Number string
                sn = block[5:].split(b"\x0a")[0].decode("ascii", errors="replace").strip()
                if sn:
                    res["serial_number"] = sn
        else:
            # Detailed Timing Descriptor (Pixel clock > 0)
            pclk = (block[0] | (block[1] << 8)) * 10  # in kHz
            if pclk > 0:
                h_active = block[2] | ((block[4] >> 4) << 8)
                h_blank = block[3] | ((block[4] & 0x0F) << 8)
                v_active = block[5] | ((block[7] >> 4) << 8)
                v_blank = block[6] | ((block[7] & 0x0F) << 8)
                h_fp = block[8] | (((block[11] >> 6) & 0x03) << 8)
                h_sync = block[9] | (((block[11] >> 4) & 0x03) << 8)
                v_fp = (block[10] >> 4) | (((block[11] >> 2) & 0x03) << 4)
                v_sync = (block[10] & 0x0F) | ((block[11] & 0x03) << 4)

                h_total = h_active + h_blank
                v_total = v_active + v_blank
                freq = round((pclk * 1000.0) / (h_total * v_total), 2) if h_total * v_total > 0 else 0

                res["detailed_timings"].append({
                    "pixel_clock_mhz": round(pclk / 1000.0, 3),
                    "h_active": h_active,
                    "v_active": v_active,
                    "h_blank": h_blank,
                    "v_blank": v_blank,
                    "h_fp": h_fp,
                    "h_sync": h_sync,
                    "v_fp": v_fp,
                    "v_sync": v_sync,
                    "refresh_rate_hz": freq,
                })

    return res


def find_monitor_edid(hardware_id: str) -> Tuple[Optional[bytes], str]:
    """Search Windows Registry for EDID associated with the given monitor hardware ID."""
    raw_edid: Optional[bytes] = None
    matched_path = ""

    # Strategy 1: Search HKLM\SYSTEM\CurrentControlSet\Enum\DISPLAY
    base_path = r"SYSTEM\CurrentControlSet\Enum\DISPLAY"
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_path) as k:
            num_keys, _, _ = winreg.QueryInfoKey(k)
            for i in range(num_keys):
                mon_id = winreg.EnumKey(k, i)
                # Compare prefix (e.g. GSM5BB8 in MONITOR\GSM5BB8\...)
                if hardware_id and mon_id.lower() in hardware_id.lower():
                    with winreg.OpenKey(k, mon_id) as mk:
                        inst_count, _, _ = winreg.QueryInfoKey(mk)
                        for j in range(inst_count):
                            inst_name = winreg.EnumKey(mk, j)
                            full_sub = rf"{base_path}\{mon_id}\{inst_name}\Device Parameters"
                            try:
                                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, full_sub) as dp:
                                    val, typ = winreg.QueryValueEx(dp, "EDID")
                                    if isinstance(val, (bytes, bytearray)):
                                        raw_edid = bytes(val)
                                        matched_path = full_sub
                                        return raw_edid, matched_path
                            except Exception:
                                pass
    except Exception:
        pass

    # Strategy 2: Search all subkeys in Enum\DISPLAY if specific ID didn't match
    if not raw_edid:
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_path) as k:
                num_keys, _, _ = winreg.QueryInfoKey(k)
                for i in range(num_keys):
                    mon_id = winreg.EnumKey(k, i)
                    with winreg.OpenKey(k, mon_id) as mk:
                        inst_count, _, _ = winreg.QueryInfoKey(mk)
                        for j in range(inst_count):
                            inst_name = winreg.EnumKey(mk, j)
                            full_sub = rf"{base_path}\{mon_id}\{inst_name}\Device Parameters"
                            try:
                                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, full_sub) as dp:
                                    val, _ = winreg.QueryValueEx(dp, "EDID")
                                    if isinstance(val, (bytes, bytearray)):
                                        return bytes(val), full_sub
                            except Exception:
                                pass
        except Exception:
            pass

    return raw_edid, matched_path


# ==============================================================================
# ☆ DISPLAY SYSTEM ENUMERATION & QUERY
# ==============================================================================
class DisplayManager:
    """High-level controller for Windows display queries, modes, and resolution switching."""

    @staticmethod
    def get_all_displays() -> List[MonitorInfo]:
        """Enumerate all connected and active displays on the Windows desktop."""
        monitors: List[MonitorInfo] = []
        dd = DISPLAY_DEVICEW()
        dd.cb = ctypes.sizeof(dd)
        dev_idx = 0

        while ctypes.windll.user32.EnumDisplayDevicesW(None, dev_idx, ctypes.byref(dd), 0):
            flags = dd.StateFlags
            is_attached = bool(flags & DISPLAY_DEVICE_ATTACHED_TO_DESKTOP)
            is_primary = bool(flags & DISPLAY_DEVICE_PRIMARY_DEVICE)
            dev_name = dd.DeviceName
            adapter_str = dd.DeviceString

            if is_attached:
                # Query child monitor device attached to this adapter
                m_dd = DISPLAY_DEVICEW()
                m_dd.cb = ctypes.sizeof(m_dd)
                mon_idx = 0
                mon_name = "Generic PnP Monitor"
                hardware_id = ""
                device_key = ""

                while ctypes.windll.user32.EnumDisplayDevicesW(dev_name, mon_idx, ctypes.byref(m_dd), 0):
                    if m_dd.StateFlags & DISPLAY_DEVICE_ATTACHED_TO_DESKTOP or m_dd.StateFlags & DISPLAY_DEVICE_ACTIVE:
                        mon_name = m_dd.DeviceString
                        hardware_id = m_dd.DeviceID
                        device_key = m_dd.DeviceKey
                        break
                    mon_idx += 1

                # If no active sub-monitor flagged, take first available
                if not hardware_id and ctypes.windll.user32.EnumDisplayDevicesW(dev_name, 0, ctypes.byref(m_dd), 0):
                    mon_name = m_dd.DeviceString
                    hardware_id = m_dd.DeviceID
                    device_key = m_dd.DeviceKey

                # Query EDID from registry
                raw_edid, reg_path = find_monitor_edid(hardware_id)
                parsed_edid = parse_edid(raw_edid) if raw_edid else {}

                # Use parsed EDID model name if available
                friendly_name = parsed_edid.get("model_name")
                if friendly_name:
                    display_mon_name = f"{friendly_name} ({mon_name})"
                else:
                    display_mon_name = mon_name

                # Query Current Settings
                current_mode = DisplayManager.get_display_mode(dev_name, ENUM_CURRENT_SETTINGS)
                # Query Registry Settings
                registry_mode = DisplayManager.get_display_mode(dev_name, ENUM_REGISTRY_SETTINGS)
                # Enumerate Supported Modes
                supported_modes = DisplayManager.get_supported_modes(dev_name)

                mon_obj = MonitorInfo(
                    device_name=dev_name,
                    adapter_name=adapter_str,
                    monitor_name=display_mon_name,
                    hardware_id=hardware_id,
                    device_key=device_key,
                    is_primary=is_primary,
                    is_attached=is_attached,
                    current_mode=current_mode,
                    registry_mode=registry_mode,
                    supported_modes=supported_modes,
                    edid_raw=raw_edid,
                    edid_parsed=parsed_edid,
                    registry_path=reg_path,
                )
                monitors.append(mon_obj)

            dev_idx += 1

        return monitors

    @staticmethod
    def get_display_mode(device_name: str, mode_type: int) -> Optional[DisplayModeInfo]:
        """Query either ENUM_CURRENT_SETTINGS or ENUM_REGISTRY_SETTINGS for a display device."""
        dm = DEVMODEW()
        dm.dmSize = ctypes.sizeof(dm)
        if ctypes.windll.user32.EnumDisplaySettingsW(device_name, mode_type, ctypes.byref(dm)):
            return DisplayModeInfo(
                width=dm.dmPelsWidth,
                height=dm.dmPelsHeight,
                refresh_rate=dm.dmDisplayFrequency,
                bits_per_pel=dm.dmBitsPerPel,
                orientation=dm.dmOrientation,
            )
        return None

    @staticmethod
    def get_supported_modes(device_name: str) -> List[DisplayModeInfo]:
        """Enumerate all supported display modes exposed by the graphics driver for a monitor."""
        modes: List[DisplayModeInfo] = []
        seen = set()
        dm = DEVMODEW()
        dm.dmSize = ctypes.sizeof(dm)
        idx = 0

        while ctypes.windll.user32.EnumDisplaySettingsW(device_name, idx, ctypes.byref(dm)):
            key = (dm.dmPelsWidth, dm.dmPelsHeight, dm.dmDisplayFrequency, dm.dmBitsPerPel)
            if key not in seen and dm.dmBitsPerPel >= 16:
                seen.add(key)
                modes.append(DisplayModeInfo(
                    width=dm.dmPelsWidth,
                    height=dm.dmPelsHeight,
                    refresh_rate=dm.dmDisplayFrequency,
                    bits_per_pel=dm.dmBitsPerPel,
                    orientation=dm.dmOrientation,
                ))
            idx += 1

        # Sort descending by width, height, refresh rate
        modes.sort(key=lambda m: (m.width, m.height, m.refresh_rate), reverse=True)
        return modes

    # ==========================================================================
    # ☆ RESOLUTION SWITCHING, TESTING & REGISTRY ACTIONS
    # ==========================================================================
    @staticmethod
    def set_display_resolution(
        device_name: str,
        width: int,
        height: int,
        refresh_rate: int = 0,
        bits_per_pel: int = 32,
        orientation: int = DMDO_DEFAULT,
        test_only: bool = False,
        permanent: bool = False,
    ) -> Tuple[int, str]:
        """
        Apply or test a display mode on the target display device.
        test_only: Uses CDS_TEST to verify if the driver accepts the resolution without switching.
        permanent: Uses CDS_UPDATEREGISTRY | CDS_GLOBAL to make resolution persistent across reboots.
        """
        dm = DEVMODEW()
        dm.dmSize = ctypes.sizeof(dm)

        # First read current settings into dm to preserve other fields
        if not ctypes.windll.user32.EnumDisplaySettingsW(device_name, ENUM_CURRENT_SETTINGS, ctypes.byref(dm)):
            # If current settings cannot be read, initialize clean struct
            dm.dmFields = 0

        dm.dmPelsWidth = width
        dm.dmPelsHeight = height
        dm.dmBitsPerPel = bits_per_pel
        dm.dmOrientation = orientation
        dm.dmFields = DM_PELSWIDTH | DM_PELSHEIGHT | DM_BITSPERPEL

        if refresh_rate > 0:
            dm.dmDisplayFrequency = refresh_rate
            dm.dmFields |= DM_DISPLAYFREQUENCY

        if orientation != 0:
            dm.dmFields |= DM_DISPLAYORIENTATION

        # Determine flags
        if test_only:
            flags = CDS_TEST
        elif permanent:
            flags = CDS_UPDATEREGISTRY | CDS_GLOBAL
        else:
            # Temporary session switch
            flags = 0

        res = ctypes.windll.user32.ChangeDisplaySettingsExW(
            device_name,
            ctypes.byref(dm),
            None,
            flags,
            None
        )

        msg = DisplayManager.format_disp_change_result(res)
        return res, msg

    @staticmethod
    def reset_display_resolution(device_name: str) -> Tuple[int, str]:
        """Reset display resolution to default configuration stored in the registry."""
        res = ctypes.windll.user32.ChangeDisplaySettingsExW(
            device_name,
            None,
            None,
            CDS_RESET,
            None
        )
        msg = DisplayManager.format_disp_change_result(res)
        return res, msg

    @staticmethod
    def format_disp_change_result(code: int) -> str:
        """Translate ChangeDisplaySettingsEx return code into human-readable status message."""
        status_map = {
            DISP_CHANGE_SUCCESSFUL: "Mode accepted and applied successfully.",
            DISP_CHANGE_RESTART: "A system restart is required for changes to take effect.",
            DISP_CHANGE_BADMODE: "Display mode is not supported by the graphics driver.",
            DISP_CHANGE_FAILED: "The graphics driver rejected the requested display mode.",
            DISP_CHANGE_NOTUPDATED: "Unable to write display settings to the Windows registry.",
            DISP_CHANGE_BADFLAGS: "Invalid flag set passed to Windows Display Subsystem.",
            DISP_CHANGE_BADPARAM: "Invalid parameter or DEVMODE configuration supplied.",
            DISP_CHANGE_BADDUALVIEW: "DualView settings error on multi-display configuration.",
        }
        return status_map.get(code, f"Unknown Windows display error code: {code}")

    # ==========================================================================
    # ☆ GRAPHICS DRIVER RESTART SEQUENCE
    # ==========================================================================
    @staticmethod
    def restart_graphics_driver() -> bool:
        """
        Triggers Windows WDDM Graphics Driver Reset Sequence (Win + Ctrl + Shift + B).
        Causes screen to momentarily flash and the display driver to reload fresh timings and EDIDs.
        """
        try:
            user32 = ctypes.windll.user32
            # Key down: Win, Ctrl, Shift, B
            user32.keybd_event(VK_LWIN, 0, 0, 0)
            user32.keybd_event(VK_CONTROL, 0, 0, 0)
            user32.keybd_event(VK_SHIFT, 0, 0, 0)
            user32.keybd_event(VK_KEY_B, 0, 0, 0)
            time.sleep(0.08)
            # Key up: B, Shift, Ctrl, Win
            user32.keybd_event(VK_KEY_B, 0, KEYEVENTF_KEYUP, 0)
            user32.keybd_event(VK_SHIFT, 0, KEYEVENTF_KEYUP, 0)
            user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)
            user32.keybd_event(VK_LWIN, 0, KEYEVENTF_KEYUP, 0)
            return True
        except Exception:
            return False

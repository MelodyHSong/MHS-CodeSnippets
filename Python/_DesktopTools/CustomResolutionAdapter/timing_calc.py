# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: timing_calc.py
# ☆ Description: VESA CVT, CVT-RB, Manual Timings, Aspect Ratio Analyzer & VESA DTD 18-Byte Synthesizer
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import math
from dataclasses import dataclass
from typing import Dict, Any, Tuple, Optional


@dataclass
class DisplayTimings:
    # Mode details
    h_active: int
    v_active: int
    v_freq: float
    standard: str  # "CVT-RB", "CVT-Standard", "Manual"

    # Horizontal Timings (pixels)
    h_front_porch: int
    h_sync_pulse: int
    h_back_porch: int
    h_blanking: int
    h_total: int

    # Vertical Timings (lines)
    v_front_porch: int
    v_sync_pulse: int
    v_back_porch: int
    v_blanking: int
    v_total: int

    # Polarities & Derived Clock
    h_polarity_pos: bool = True   # True = +, False = -
    v_polarity_pos: bool = False  # True = +, False = -
    pixel_clock_mhz: float = 0.0
    h_freq_khz: float = 0.0

    # 18-Byte VESA Detailed Timing Descriptor (Hex string)
    dtd_hex: str = ""

    def __post_init__(self):
        if self.pixel_clock_mhz == 0.0 and self.h_total > 0 and self.v_total > 0:
            self.pixel_clock_mhz = round((self.h_total * self.v_total * self.v_freq) / 1000000.0, 3)
        if self.h_freq_khz == 0.0 and self.h_total > 0:
            self.h_freq_khz = round((self.pixel_clock_mhz * 1000.0) / self.h_total, 2)
        if not self.dtd_hex:
            self.dtd_hex = encode_dtd(self)


# ==============================================================================
# ☆ ASPECT RATIO & RESOLUTION ANALYZER
# ==============================================================================
def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def analyze_aspect_ratio(width: int, height: int) -> Dict[str, Any]:
    """Calculate aspect ratio, simplified ratio string, megapixels, and category description."""
    if width <= 0 or height <= 0:
        return {
            "ratio_str": "0:0",
            "decimal_ratio": 0.0,
            "megapixels": 0.0,
            "category": "Invalid",
            "is_standard": False,
        }

    g = gcd(width, height)
    rw, rh = width // g, height // g

    # Standard aspect ratio overrides for common gaming/display resolutions
    ratio_str = f"{rw}:{rh}"
    category = "Custom"
    is_standard = False

    dec = round(width / height, 3)
    mp = round((width * height) / 1000000.0, 2)

    # Recognize common display aspect ratios
    if (rw == 16 and rh == 9) or (rw == 64 and rh == 36) or abs(dec - 1.778) < 0.01:
        ratio_str = "16:9"
        category = "Standard Widescreen (16:9)"
        is_standard = True
    elif (rw == 16 and rh == 10) or (rw == 8 and rh == 5) or abs(dec - 1.6) < 0.01:
        ratio_str = "16:10"
        category = "Extended Widescreen (16:10)"
        is_standard = True
    elif (rw == 4 and rh == 3) or abs(dec - 1.333) < 0.01:
        ratio_str = "4:3"
        category = "Competitive Stretched / CRT (4:3)"
        is_standard = True
    elif (rw == 5 and rh == 4) or abs(dec - 1.25) < 0.01:
        ratio_str = "5:4"
        category = "Competitive Square / 5:4"
        is_standard = True
    elif (rw == 21 and rh == 9) or (rw == 64 and rh == 27) or (rw == 43 and rh == 18) or abs(dec - 2.37) < 0.05:
        ratio_str = "21:9"
        category = "Cinematic Ultrawide (21:9)"
        is_standard = True
    elif (rw == 32 and rh == 9) or abs(dec - 3.555) < 0.05:
        ratio_str = "32:9"
        category = "Super Ultrawide (32:9)"
        is_standard = True
    elif (rw == 8 and rh == 9) or abs(dec - 0.889) < 0.01:
        ratio_str = "8:9"
        category = "Picture-by-Picture (PBP 8:9 Half-4K)"
        is_standard = True
    elif rw == rh:
        ratio_str = "1:1"
        category = "Square (1:1)"
        is_standard = True
    elif width < height:
        category = "Portrait / Vertical Display"
    else:
        category = f"Custom ({ratio_str})"

    return {
        "ratio_str": ratio_str,
        "decimal_ratio": dec,
        "megapixels": mp,
        "category": category,
        "is_standard": is_standard,
    }


# ==============================================================================
# ☆ VESA TIMING FORMULAS (CVT & CVT-RB)
# ==============================================================================
def calculate_cvt_rb(h_active: int, v_active: int, v_freq: float) -> DisplayTimings:
    """
    VESA Coordinated Video Timing - Reduced Blanking (CVT-RB v1).
    Optimized for modern LCD/OLED high-refresh displays over DisplayPort & HDMI.
    Reduces blanking intervals to conserve pixel clock bandwidth.
    """
    # Vertical parameters (constant for CVT-RB v1)
    v_fp = 3
    v_sync = 4
    v_bp = 6
    v_blank = v_fp + v_sync + v_bp  # 13 lines
    v_total = v_active + v_blank

    # Horizontal parameters (constant for CVT-RB v1)
    h_blank = 160
    h_sync = 32
    h_bp = 80
    h_fp = h_blank - h_sync - h_bp  # 48 pixels
    h_total = h_active + h_blank

    # Pixel clock calculation (accurate to 3 decimals)
    pixel_clock = round((h_total * v_total * v_freq) / 1000000.0, 3)
    h_freq = round((pixel_clock * 1000.0) / h_total, 2)

    return DisplayTimings(
        h_active=h_active,
        v_active=v_active,
        v_freq=v_freq,
        standard="CVT-RB",
        h_front_porch=h_fp,
        h_sync_pulse=h_sync,
        h_back_porch=h_bp,
        h_blanking=h_blank,
        h_total=h_total,
        h_polarity_pos=True,
        v_front_porch=v_fp,
        v_sync_pulse=v_sync,
        v_back_porch=v_bp,
        v_blanking=v_blank,
        v_total=v_total,
        v_polarity_pos=False,
        pixel_clock_mhz=pixel_clock,
        h_freq_khz=h_freq,
    )


def calculate_cvt_standard(h_active: int, v_active: int, v_freq: float) -> DisplayTimings:
    """
    VESA Coordinated Video Timing (CVT Standard).
    Standard blanking algorithm for CRT and legacy displays.
    """
    h_cell_size = 8
    v_sync_duty = 4
    v_fp = 3
    min_v_sync_bp = 550.0  # in microseconds

    # Estimated horizontal frequency
    h_period_est = ((1000000.0 / v_freq) - min_v_sync_bp) / (v_active + v_fp)
    v_sync_bp = int(min_v_sync_bp / h_period_est) + 1
    v_bp = v_sync_bp - v_sync_duty
    v_blank = v_fp + v_sync_duty + v_bp
    v_total = v_active + v_blank

    # Standard blanking percentage calculation (VESA 2003)
    c_prime = 30.0
    m_prime = 300.0
    ideal_duty_cycle = c_prime - (m_prime * h_period_est / 1000.0)
    if ideal_duty_cycle < 20.0:
        ideal_duty_cycle = 20.0

    h_blank = int((h_active * ideal_duty_cycle / (100.0 - ideal_duty_cycle) / (2 * h_cell_size))) * (2 * h_cell_size)
    h_sync = int((h_blank * 0.08 / h_cell_size)) * h_cell_size
    if h_sync < 16:
        h_sync = 16
    h_bp = h_blank // 2
    h_fp = h_blank - h_sync - h_bp
    if h_fp < 8:
        h_fp = 8
        h_bp = h_blank - h_sync - h_fp
    h_total = h_active + h_blank

    pixel_clock = round((h_total * v_total * v_freq) / 1000000.0, 3)
    h_freq = round((pixel_clock * 1000.0) / h_total, 2)

    return DisplayTimings(
        h_active=h_active,
        v_active=v_active,
        v_freq=v_freq,
        standard="CVT-Standard",
        h_front_porch=h_fp,
        h_sync_pulse=h_sync,
        h_back_porch=h_bp,
        h_blanking=h_blank,
        h_total=h_total,
        h_polarity_pos=False,
        v_front_porch=v_fp,
        v_sync_pulse=v_sync_duty,
        v_back_porch=v_bp,
        v_blanking=v_blank,
        v_total=v_total,
        v_polarity_pos=True,
        pixel_clock_mhz=pixel_clock,
        h_freq_khz=h_freq,
    )


# ==============================================================================
# ☆ VESA DETAILED TIMING DESCRIPTOR (18-BYTE DTD) ENCODER & DECODER
# ==============================================================================
def encode_dtd(timings: DisplayTimings) -> str:
    """
    Encode display timings into an 18-byte VESA Detailed Timing Descriptor (DTD) block.
    Returns uppercase hex string formatted for registry / CRU injection.
    """
    h_act = timings.h_active
    h_fp = timings.h_front_porch
    h_sync = timings.h_sync_pulse
    h_bp = timings.h_back_porch
    h_blank = h_fp + h_sync + h_bp

    v_act = timings.v_active
    v_fp = timings.v_front_porch
    v_sync = timings.v_sync_pulse
    v_bp = timings.v_back_porch
    v_blank = v_fp + v_sync + v_bp

    # Pixel clock in 10 kHz units (little-endian 16-bit)
    pclk_10khz = int(round(timings.pixel_clock_mhz * 100))

    b = bytearray(18)
    b[0] = pclk_10khz & 0xFF
    b[1] = (pclk_10khz >> 8) & 0xFF

    # Byte 2: H active lower 8 bits
    b[2] = h_act & 0xFF
    # Byte 3: H blanking lower 8 bits
    b[3] = h_blank & 0xFF
    # Byte 4: H active upper 4 bits | H blanking upper 4 bits
    b[4] = (((h_act >> 8) & 0x0F) << 4) | ((h_blank >> 8) & 0x0F)

    # Byte 5: V active lower 8 bits
    b[5] = v_act & 0xFF
    # Byte 6: V blanking lower 8 bits
    b[6] = v_blank & 0xFF
    # Byte 7: V active upper 4 bits | V blanking upper 4 bits
    b[7] = (((v_act >> 8) & 0x0F) << 4) | ((v_blank >> 8) & 0x0F)

    # Byte 8: H front porch lower 8 bits
    b[8] = h_fp & 0xFF
    # Byte 9: H sync pulse width lower 8 bits
    b[9] = h_sync & 0xFF

    # Byte 10: V front porch lower 4 bits | V sync pulse width lower 4 bits
    b[10] = ((v_fp & 0x0F) << 4) | (v_sync & 0x0F)

    # Byte 11: High 2 bits for H FP, H Sync, V FP, V Sync
    b[11] = (
        (((h_fp >> 8) & 0x03) << 6)
        | (((h_sync >> 8) & 0x03) << 4)
        | (((v_fp >> 4) & 0x03) << 2)
        | ((v_sync >> 4) & 0x03)
    )

    # Bytes 12-14: Physical Image dimensions in mm (optional/0)
    b[12] = 0
    b[13] = 0
    b[14] = 0

    # Bytes 15-16: Horizontal & Vertical Borders (0)
    b[15] = 0
    b[16] = 0

    # Byte 17: Sync flags (digital separate sync = 0x18, +H = 0x02, +V = 0x04)
    flags = 0x18
    if timings.h_polarity_pos:
        flags |= 0x02
    if timings.v_polarity_pos:
        flags |= 0x04
    b[17] = flags

    return b.hex().upper()


def format_hex_pretty(hex_str: str) -> str:
    """Format hex string with spaces between byte pairs (e.g., 5F 62 A0 ...)."""
    clean = hex_str.replace(" ", "").upper()
    return " ".join(clean[i:i + 2] for i in range(0, len(clean), 2))


# ==============================================================================
# ☆ EDID OVERRIDE & WINDOWS REGISTRY EXPORT GENERATOR
# ==============================================================================
def generate_edid_override_reg(
    registry_path: str,
    original_edid: Optional[bytes],
    timings: DisplayTimings,
    descriptor_index: int = 0,
) -> str:
    """
    Generates a Windows Registry (.reg) script that registers an EDID Override
    with the synthesized custom timing descriptor injected into the EDID block.
    """
    # 18-byte DTD binary
    dtd_bytes = bytes.fromhex(timings.dtd_hex)

    # Construct 128-byte EDID block (clone original or synthesize baseline)
    edid = bytearray(original_edid) if original_edid and len(original_edid) >= 128 else bytearray(128)

    if not original_edid or len(original_edid) < 128:
        # Standard EDID Header
        edid[0:8] = b"\x00\xFF\xFF\xFF\xFF\xFF\xFF\x00"
        # Generic Manufacturer & product
        edid[8:12] = b"\x1E\x6D\x01\x00"
        # EDID 1.3
        edid[18] = 1
        edid[19] = 3
        # Basic display params
        edid[20] = 0x80  # digital
        edid[24] = 0x21  # DPMS standby/suspend/active-off

    # Offsets for the four 18-byte descriptors: 54, 72, 90, 108
    target_offset = 54 + (max(0, min(3, descriptor_index)) * 18)
    edid[target_offset:target_offset + 18] = dtd_bytes

    # Recalculate EDID Checksum (Byte 127 must make sum of all 128 bytes mod 256 == 0)
    checksum = (256 - (sum(edid[:127]) % 256)) % 256
    edid[127] = checksum

    # Format hex list for .reg file
    hex_lines = []
    chunk_size = 16
    for i in range(0, len(edid), chunk_size):
        chunk = edid[i:i + chunk_size]
        hex_str = ",".join(f"{b:02x}" for b in chunk)
        if i + chunk_size < len(edid):
            hex_str += ",\\"
        hex_lines.append(f"  {hex_str}")

    reg_content = f"""; ⭐ Custom Resolution Adapter — Windows Display EDID Override
; Target Device: {registry_path}
; Custom Resolution: {timings.h_active}x{timings.v_active} @ {timings.v_freq}Hz ({timings.standard})
; Pixel Clock: {timings.pixel_clock_mhz} MHz | DTD: {format_hex_pretty(timings.dtd_hex)}

Windows Registry Editor Version 5.00

[HKEY_LOCAL_MACHINE\\{registry_path}]
"EDID_OVERRIDE"=hex:\\
{chr(10).join(hex_lines)}
"""
    return reg_content

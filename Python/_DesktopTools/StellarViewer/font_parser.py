# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: font_parser.py
# ☆ Description: Pure-Python TrueType/OpenType (SFNT) binary table inspector & Pillow specimen renderer
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import os
import zlib
import struct


NAME_ID_LABELS = {
    0: "Copyright",
    1: "Font Family",
    2: "Font Subfamily",
    3: "Unique Identifier",
    4: "Full Font Name",
    5: "Version",
    6: "PostScript Name",
    7: "Trademark",
    8: "Manufacturer",
    9: "Designer",
    10: "Description",
    11: "Vendor URL",
    12: "Designer URL",
    13: "License Description",
    14: "License URL",
    16: "Preferred Family",
    17: "Preferred Subfamily",
}

WEIGHT_CLASS_NAMES = {
    100: "100 (Thin)",
    200: "200 (Extra-Light)",
    300: "300 (Light)",
    400: "400 (Regular / Normal)",
    500: "500 (Medium)",
    600: "600 (Semi-Bold)",
    700: "700 (Bold)",
    800: "800 (Extra-Bold)",
    900: "900 (Black / Heavy)",
}


class FontMetadata:
    """Stores extracted OpenType / TrueType metadata and SFNT tables."""
    def __init__(self, file_path=""):
        self.file_path = file_path
        self.format_type = "TrueType / OpenType"
        self.names = {}          # label -> string
        self.metrics = {}        # metric_name -> value
        self.tables = []         # list of {"tag", "checksum", "offset", "length"}
        self.is_woff = False

    @property
    def family_name(self):
        return (
            self.names.get("Preferred Family")
            or self.names.get("Font Family")
            or os.path.splitext(os.path.basename(self.file_path))[0]
        )

    @property
    def subfamily_name(self):
        return (
            self.names.get("Preferred Subfamily")
            or self.names.get("Font Subfamily")
            or "Regular"
        )


def parse_font_file(file_path):
    """Parses SFNT (.ttf, .otf) or WOFF 1.0 (.woff) headers, name records, and metric tables."""
    meta = FontMetadata(file_path)
    with open(file_path, "rb") as f:
        data = f.read()

    if len(data) < 12:
        return meta

    magic = data[:4]
    table_map = {}  # tag -> raw_table_bytes

    if magic == b"wOFF":
        meta.is_woff = True
        meta.format_type = "WOFF 1.0 Web Font"
        if len(data) >= 44:
            flavor, length, num_tables = struct.unpack_from(">4sIH", data, 4)
            meta.metrics["Flavor"] = "OpenType CFF" if flavor == b"OTTO" else "TrueType"
            pos = 44
            for _ in range(num_tables):
                if pos + 20 > len(data):
                    break
                tag_b, offset, comp_len, orig_len, checksum = struct.unpack_from(">4sIIII", data, pos)
                pos += 20
                tag = tag_b.decode("ascii", errors="replace")
                meta.tables.append({
                    "tag": tag,
                    "checksum": f"0x{checksum:08X}",
                    "offset": offset,
                    "length": orig_len,
                })
                if tag in ("name", "head", "hhea", "maxp", "OS/2", "post") and offset + comp_len <= len(data):
                    raw_chunk = data[offset:offset + comp_len]
                    if comp_len < orig_len:
                        try:
                            raw_chunk = zlib.decompress(raw_chunk)
                        except Exception:
                            continue
                    table_map[tag] = raw_chunk
    elif magic in (b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1"):
        meta.format_type = "OpenType (CFF)" if magic == b"OTTO" else "TrueType (SFNT)"
        num_tables = struct.unpack_from(">H", data, 4)[0]
        pos = 12
        for _ in range(num_tables):
            if pos + 16 > len(data):
                break
            tag_b, checksum, offset, length = struct.unpack_from(">4sIII", data, pos)
            pos += 16
            tag = tag_b.decode("ascii", errors="replace")
            meta.tables.append({
                "tag": tag,
                "checksum": f"0x{checksum:08X}",
                "offset": offset,
                "length": length,
            })
            if tag in ("name", "head", "hhea", "maxp", "OS/2", "post") and offset + length <= len(data):
                table_map[tag] = data[offset:offset + length]
    else:
        meta.format_type = f"Font ({os.path.splitext(file_path)[1].upper()})"
        return meta

    # 1. Parse 'name' table
    if "name" in table_map:
        _parse_name_table(table_map["name"], meta)

    # 2. Parse 'head' table (UnitsPerEm, bounding box)
    if "head" in table_map and len(table_map["head"]) >= 54:
        tb = table_map["head"]
        upem = struct.unpack_from(">H", tb, 18)[0]
        xmin, ymin, xmax, ymax = struct.unpack_from(">hhhh", tb, 36)
        meta.metrics["Units Per Em"] = str(upem)
        meta.metrics["Font Bounding Box"] = f"[{xmin}, {ymin}, {xmax}, {ymax}]"

    # 3. Parse 'maxp' table (NumGlyphs)
    if "maxp" in table_map and len(table_map["maxp"]) >= 6:
        num_glyphs = struct.unpack_from(">H", table_map["maxp"], 4)[0]
        meta.metrics["Total Glyphs"] = f"{num_glyphs:,}"

    # 4. Parse 'hhea' table (Ascender, Descender, LineGap)
    if "hhea" in table_map and len(table_map["hhea"]) >= 10:
        asc, desc, lgap = struct.unpack_from(">hhh", table_map["hhea"], 4)
        meta.metrics["Ascender"] = str(asc)
        meta.metrics["Descender"] = str(desc)
        meta.metrics["Line Gap"] = str(lgap)

    # 5. Parse 'OS/2' table (WeightClass, WidthClass, VendorID)
    if "OS/2" in table_map and len(table_map["OS/2"]) >= 62:
        tb = table_map["OS/2"]
        weight_cls, width_cls = struct.unpack_from(">HH", tb, 4)
        vendor = tb[58:62].decode("ascii", errors="replace").strip()
        meta.metrics["Weight Class"] = WEIGHT_CLASS_NAMES.get(weight_cls, str(weight_cls))
        meta.metrics["Width Class"] = str(width_cls)
        if vendor:
            meta.metrics["ACH Vendor ID"] = vendor

    # 6. Parse 'post' table (ItalicAngle, IsFixedPitch)
    if "post" in table_map and len(table_map["post"]) >= 16:
        tb = table_map["post"]
        italic_fixed = struct.unpack_from(">i", tb, 4)[0] / 65536.0
        is_fixed = struct.unpack_from(">I", tb, 12)[0]
        meta.metrics["Italic Angle"] = f"{italic_fixed:.1f}°"
        meta.metrics["Monospaced (Fixed Pitch)"] = "Yes" if is_fixed else "No"

    return meta


def _parse_name_table(tb, meta):
    if len(tb) < 6:
        return
    fmt, count, str_offset = struct.unpack_from(">HHH", tb, 0)
    pos = 6
    for _ in range(count):
        if pos + 12 > len(tb):
            break
        plat_id, enc_id, lang_id, name_id, length, offset = struct.unpack_from(">HHHHHH", tb, pos)
        pos += 12
        if name_id not in NAME_ID_LABELS:
            continue

        s_start = str_offset + offset
        s_end = s_start + length
        if s_end > len(tb):
            continue
        raw_bytes = tb[s_start:s_end]

        text = ""
        # Prefer Windows Unicode (Platform 3) or Unicode (Platform 0)
        if plat_id in (0, 3):
            try:
                text = raw_bytes.decode("utf-16-be", errors="replace").strip("\x00 ")
            except Exception:
                pass
        elif plat_id == 1 and enc_id == 0:  # Macintosh Roman
            try:
                text = raw_bytes.decode("mac_roman", errors="replace").strip("\x00 ")
            except Exception:
                pass

        if text:
            label = NAME_ID_LABELS[name_id]
            # Windows English (0x0409) takes priority, otherwise store if not set
            if label not in meta.names or (plat_id == 3 and lang_id == 0x0409):
                meta.names[label] = text


# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: generate_icon.py
# ☆ Description: Generates multi-resolution .ico asset for CustomResolutionAdapter
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import os
import sys
import math

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("[!] Pillow is not installed. Please install it with: pip install pillow")
    sys.exit(1)


def draw_star(draw, cx, cy, r_outer, r_inner, points=5, fill=(242, 204, 96, 255), outline=None, width=1):
    """Draws a star polygon given center, outer radius, and inner radius."""
    poly = []
    angle_step = math.pi / points
    start_angle = -math.pi / 2
    for i in range(2 * points):
        r = r_outer if i % 2 == 0 else r_inner
        ang = start_angle + i * angle_step
        x = cx + r * math.cos(ang)
        y = cy + r * math.sin(ang)
        poly.append((x, y))
    draw.polygon(poly, fill=fill, outline=outline, width=width)


def create_tool_icon(output_path):
    """Synthesizes a multi-resolution Windows .ico file with cosmic tool badge styling."""
    sizes = [(256, 256), (48, 48), (32, 32), (16, 16)]
    images = []

    for width, height in sizes:
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        s = width / 256.0

        # Background rounded badge: Deep space obsidian (#0d1117)
        pad = max(1, int(8 * s))
        corner_radius = max(3, int(46 * s))
        badge_box = [pad, pad, width - pad, height - pad]
        draw.rounded_rectangle(
            badge_box,
            radius=corner_radius,
            fill=(13, 17, 23, 255),
            outline=(88, 166, 255, 255),  # Starlight Cyan border
            width=max(1, int(8 * s))
        )

        # Inner workstation console frame (#161b22)
        inner_pad = max(2, int(28 * s))
        inner_box = [inner_pad, inner_pad, width - inner_pad, height - inner_pad]
        draw.rounded_rectangle(
            inner_box,
            radius=max(2, int(26 * s)),
            fill=(22, 27, 34, 255),
            outline=(48, 54, 61, 255),   # Rim border
            width=max(1, int(4 * s))
        )

        # Header bar with decorative console dots
        header_y1 = int(68 * s)
        draw.rectangle(
            [inner_pad + int(4 * s), inner_pad + int(4 * s), width - inner_pad - int(4 * s), header_y1],
            fill=(33, 38, 45, 255)
        )

        # 3 console dots (Coral, Gold, Mint)
        dot_r = max(1, int(5 * s))
        dot_colors = [(248, 81, 73, 255), (242, 204, 96, 255), (126, 231, 135, 255)]
        start_x = inner_pad + int(16 * s)
        dot_y = inner_pad + int(18 * s)
        for i, col in enumerate(dot_colors):
            dx = start_x + int(i * 16 * s)
            draw.ellipse([dx - dot_r, dot_y - dot_r, dx + dot_r, dot_y + dot_r], fill=col)

        # Center motif: High-tech monitor display with resolution scaling brackets
        # Monitor outer frame
        mon_w = int(140 * s)
        mon_h = int(90 * s)
        mon_x1 = int((width - mon_w) / 2.0)
        mon_y1 = int(52 * s)
        mon_x2 = mon_x1 + mon_w
        mon_y2 = mon_y1 + mon_h

        # Monitor screen frame
        draw.rounded_rectangle(
            [mon_x1, mon_y1, mon_x2, mon_y2],
            radius=max(2, int(8 * s)),
            fill=(22, 27, 34, 255),
            outline=(88, 166, 255, 255),
            width=max(1, int(4 * s))
        )

        # Monitor display surface (deep cosmic navy / obsidian)
        screen_pad = max(1, int(5 * s))
        draw.rounded_rectangle(
            [mon_x1 + screen_pad, mon_y1 + screen_pad, mon_x2 - screen_pad, mon_y2 - screen_pad],
            radius=max(1, int(4 * s)),
            fill=(10, 14, 20, 255)
        )

        # Resolution grid lines (subtle cyan mesh)
        if width >= 32:
            sc_cx = (mon_x1 + mon_x2) / 2.0
            sc_cy = (mon_y1 + mon_y2) / 2.0
            draw.line([mon_x1 + screen_pad + 2, sc_cy, mon_x2 - screen_pad - 2, sc_cy], fill=(48, 80, 110, 120), width=1)
            draw.line([sc_cx, mon_y1 + screen_pad + 2, sc_cx, mon_y2 - screen_pad - 2], fill=(48, 80, 110, 120), width=1)

            # Resolution scaling corner brackets (Golden celestial amber)
            br_len = int(14 * s)
            br_col = (242, 204, 96, 255)
            br_w = max(1, int(3 * s))
            # Top-left bracket
            draw.line([mon_x1 + screen_pad + 4, mon_y1 + screen_pad + 4, mon_x1 + screen_pad + 4 + br_len, mon_y1 + screen_pad + 4], fill=br_col, width=br_w)
            draw.line([mon_x1 + screen_pad + 4, mon_y1 + screen_pad + 4, mon_x1 + screen_pad + 4, mon_y1 + screen_pad + 4 + br_len], fill=br_col, width=br_w)
            # Bottom-right bracket
            draw.line([mon_x2 - screen_pad - 4, mon_y2 - screen_pad - 4, mon_x2 - screen_pad - 4 - br_len, mon_y2 - screen_pad - 4], fill=br_col, width=br_w)
            draw.line([mon_x2 - screen_pad - 4, mon_y2 - screen_pad - 4, mon_x2 - screen_pad - 4, mon_y2 - screen_pad - 4 - br_len], fill=br_col, width=br_w)

        # Monitor stand stem & base
        stand_w = int(22 * s)
        stand_h = int(18 * s)
        stand_x = int((width - stand_w) / 2.0)
        draw.rectangle([stand_x, mon_y2, stand_x + stand_w, mon_y2 + stand_h], fill=(88, 166, 255, 200))
        base_w = int(60 * s)
        base_h = int(6 * s)
        base_x = int((width - base_w) / 2.0)
        base_y = mon_y2 + stand_h
        draw.rounded_rectangle([base_x, base_y, base_x + base_w, base_y + base_h], radius=max(1, int(3 * s)), fill=(88, 166, 255, 255))

        # Center glowing pulse / 4-point star on display
        if width >= 48:
            star_cx = (mon_x1 + mon_x2) / 2.0
            star_cy = (mon_y1 + mon_y2) / 2.0
            draw_star(draw, star_cx, star_cy, 18 * s, 7 * s, points=4, fill=(126, 231, 135, 240), outline=(255, 255, 255, 255), width=1)
        elif width >= 16:
            star_cx = (mon_x1 + mon_x2) / 2.0
            star_cy = (mon_y1 + mon_y2) / 2.0
            draw.ellipse([star_cx - 2, star_cy - 2, star_cx + 2, star_cy + 2], fill=(126, 231, 135, 255))

        images.append(img)

    # Ensure target directory exists
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    # Save as multi-resolution ICO file
    images[0].save(
        output_path,
        format="ICO",
        sizes=[(im.width, im.height) for im in images],
        append_images=images[1:]
    )
    print(f"[✓] Successfully generated multi-resolution icon at:\n    {output_path}")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(base_dir, "assets")
    output_ico = os.path.join(assets_dir, "app_icon.ico")
    create_tool_icon(output_ico)


if __name__ == "__main__":
    main()

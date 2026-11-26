# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: generate_icon.py
# ☆ Description: Generates multi-resolution .ico asset for StellarViewer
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


def draw_star(draw, cx, cy, r_outer, r_inner, points=4, fill=(242, 204, 96, 255), outline=None, width=1):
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
    """Synthesizes a multi-resolution Windows .ico file with a holographic 3D prism & cosmic lens."""
    sizes = [(256, 256), (48, 48), (32, 32), (16, 16)]
    images = []

    for width, height in sizes:
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        s = width / 256.0

        # Outer badge: Deep space obsidian (#0d1117)
        pad = max(1, int(8 * s))
        corner_radius = max(3, int(48 * s))
        badge_box = [pad, pad, width - pad, height - pad]
        draw.rounded_rectangle(
            badge_box,
            radius=corner_radius,
            fill=(13, 17, 23, 255),
            outline=(88, 166, 255, 255),
            width=max(1, int(8 * s))
        )

        # Inner holographic viewport (#161b22)
        inner_pad = max(2, int(24 * s))
        inner_box = [inner_pad, inner_pad, width - inner_pad, height - inner_pad]
        draw.rounded_rectangle(
            inner_box,
            radius=max(2, int(30 * s)),
            fill=(22, 27, 34, 255),
            outline=(48, 54, 61, 255),
            width=max(1, int(4 * s))
        )

        cx = width / 2.0
        cy = height / 2.0

        # Glowing orbital lens ring
        ring_r = int(78 * s)
        draw.ellipse(
            [cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
            outline=(88, 166, 255, 110),
            width=max(1, int(5 * s))
        )

        # Isometric 3D Hexagonal Prism / Cube inside viewport
        r_hex = 58 * s
        hex_pts = []
        for i in range(6):
            ang = -math.pi / 2 + i * (math.pi / 3)
            hex_pts.append((cx + r_hex * math.cos(ang), cy + r_hex * math.sin(ang)))

        # Top face (bright cyan-tinted)
        draw.polygon([hex_pts[5], hex_pts[0], hex_pts[1], (cx, cy)], fill=(56, 139, 253, 190))
        # Left face (medium indigo-cyan)
        draw.polygon([hex_pts[3], hex_pts[4], hex_pts[5], (cx, cy)], fill=(31, 111, 235, 210))
        # Right face (deep space blue)
        draw.polygon([hex_pts[1], hex_pts[2], hex_pts[3], (cx, cy)], fill=(20, 70, 160, 230))

        # Crisp wireframe edges
        line_w = max(1, int(4 * s))
        draw.polygon(hex_pts, outline=(121, 192, 255, 255), width=line_w)
        for idx in (1, 3, 5):
            draw.line([ (cx, cy), hex_pts[idx] ], fill=(242, 204, 96, 255), width=line_w)

        # Golden sparkle in top-right corner
        if width >= 32:
            draw_star(
                draw,
                cx + 58 * s,
                cy - 58 * s,
                int(20 * s),
                int(7 * s),
                points=4,
                fill=(242, 204, 96, 255),
                outline=(255, 245, 190, 255),
                width=1
            )

        images.append(img)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    images[0].save(
        output_path,
        format="ICO",
        sizes=[(im.width, im.height) for im in images],
        append_images=images[1:]
    )
    print(f"[✓] Successfully generated StellarViewer icon at:\n    {output_path}")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(base_dir, "assets")
    output_ico = os.path.join(assets_dir, "app_icon.ico")
    create_tool_icon(output_ico)


if __name__ == "__main__":
    main()

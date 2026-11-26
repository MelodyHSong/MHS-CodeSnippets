# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: generate_icon.py
# ☆ Description: Generates multi-resolution .ico asset for StellarClicker with cosmic mouse cursor & click burst motif.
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


def create_clicker_icon(output_path):
    """Synthesizes a multi-resolution Windows .ico file with cosmic auto-clicker styling."""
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
            width=max(1, int(7 * s))
        )

        # Inner workstation console frame (#161b22)
        inner_pad = max(2, int(24 * s))
        inner_box = [inner_pad, inner_pad, width - inner_pad, height - inner_pad]
        draw.rounded_rectangle(
            inner_box,
            radius=max(2, int(22 * s)),
            fill=(22, 27, 34, 255),
            outline=(48, 54, 61, 255),   # Rim border
            width=max(1, int(3 * s))
        )

        cx = width / 2.0
        cy = height / 2.0

        # Click shockwaves / pulse rings centered near top-left target
        pulse_cx = cx - 20 * s
        pulse_cy = cy - 25 * s

        # Outer pulse rings
        for r_factor, alpha in [(68 * s, 45), (50 * s, 75), (32 * s, 120)]:
            r = int(r_factor)
            if r > 2:
                draw.ellipse(
                    [pulse_cx - r, pulse_cy - r, pulse_cx + r, pulse_cy + r],
                    outline=(88, 166, 255, alpha),
                    width=max(1, int(3 * s))
                )

        # Target crosshair ticks at pulse center
        tick_len = 14 * s
        if tick_len >= 2:
            draw.line([pulse_cx - tick_len, pulse_cy, pulse_cx + tick_len, pulse_cy], fill=(242, 204, 96, 180), width=max(1, int(2 * s)))
            draw.line([pulse_cx, pulse_cy - tick_len, pulse_cx, pulse_cy + tick_len], fill=(242, 204, 96, 180), width=max(1, int(2 * s)))

        # Precision Cursor Pointer arrow (high-tech angle)
        # Tip touches pulse_cx, pulse_cy
        tip_x = pulse_cx
        tip_y = pulse_cy
        poly_cursor = [
            (tip_x, tip_y),
            (tip_x, tip_y + 88 * s),
            (tip_x + 24 * s, tip_y + 68 * s),
            (tip_x + 52 * s, tip_y + 104 * s),
            (tip_x + 72 * s, tip_y + 88 * s),
            (tip_x + 44 * s, tip_y + 54 * s),
            (tip_x + 72 * s, tip_y + 54 * s),
        ]

        draw.polygon(
            poly_cursor,
            fill=(88, 166, 255, 240),
            outline=(226, 232, 240, 255),
            width=max(1, int(3 * s))
        )

        # Celestial Star in lower-right corner
        star_cx = cx + 52 * s
        star_cy = cy + 42 * s
        if width >= 32:
            draw_star(
                draw, star_cx, star_cy, 26 * s, 11 * s, points=5,
                fill=(242, 204, 96, 255),
                outline=(255, 248, 200, 255),
                width=max(1, int(2 * s))
            )

        # Speed / Lightning sparks for rapid-fire auto clicking
        if width >= 48:
            # Mint activity spark near top right
            draw.ellipse([cx + 48 * s, cy - 48 * s, cx + 58 * s, cy - 38 * s], fill=(126, 231, 135, 255))
            draw.ellipse([cx + 45 * s, cy - 51 * s, cx + 61 * s, cy - 35 * s], outline=(126, 231, 135, 100), width=max(1, int(2 * s)))

            # Nebula purple mini star
            draw_star(draw, cx - 50 * s, cy + 48 * s, 10 * s, 4 * s, points=4, fill=(188, 140, 255, 220))

        images.append(img)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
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
    create_clicker_icon(output_ico)


if __name__ == "__main__":
    main()

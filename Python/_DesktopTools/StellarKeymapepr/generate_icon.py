# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆
# ☆ Author: ☆ MelodyHSong ☆
# ☆ Language: Python
# ☆ File Name: generate_icon.py
# ☆ Description: Generates bespoke multi-resolution .ico asset for StellarKeymapper
# ☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆☆

import os
import sys
import math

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


def create_tool_icon(output_path):
    """Synthesizes a multi-resolution Windows .ico file with cosmic Xbox One controller styling."""
    sizes = [(256, 256), (48, 48), (32, 32), (16, 16)]
    images = []

    for width, height in sizes:
        img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        s = width / 256.0

        # Background rounded badge: Deep space obsidian (#0d1117)
        pad = max(1, int(6 * s))
        corner_radius = max(3, int(48 * s))
        badge_box = [pad, pad, width - pad, height - pad]
        draw.rounded_rectangle(
            badge_box,
            radius=corner_radius,
            fill=(13, 17, 23, 255),
            outline=(88, 166, 255, 255),  # Starlight Cyan border
            width=max(1, int(7 * s))
        )

        # Subtle inner dark console glow (#161b22)
        inner_pad = max(2, int(22 * s))
        inner_box = [inner_pad, inner_pad, width - inner_pad, height - inner_pad]
        draw.rounded_rectangle(
            inner_box,
            radius=max(2, int(34 * s)),
            fill=(22, 27, 34, 255),
            outline=(48, 54, 61, 255),
            width=max(1, int(3 * s))
        )

        # Draw Stylized Xbox Controller Silhouette
        # Controller Center
        cx = width / 2.0
        cy = (height / 2.0) + (4 * s)

        # Main controller chassis body
        body_w = 176 * s
        body_h = 110 * s
        body_box = [cx - body_w / 2, cy - body_h / 2, cx + body_w / 2, cy + body_h / 2]
        draw.rounded_rectangle(
            body_box,
            radius=max(2, int(30 * s)),
            fill=(33, 38, 45, 255),
            outline=(88, 166, 255, 180),
            width=max(1, int(4 * s))
        )

        # Bumpers on top (LB & RB)
        bump_y = cy - (body_h / 2) - int(10 * s)
        bump_h = int(12 * s)
        # Left Bumper
        draw.rounded_rectangle(
            [cx - int(72 * s), bump_y, cx - int(24 * s), bump_y + bump_h + int(6 * s)],
            radius=max(1, int(6 * s)),
            fill=(48, 54, 61, 255),
            outline=(88, 166, 255, 120),
            width=max(1, int(2 * s))
        )
        # Right Bumper
        draw.rounded_rectangle(
            [cx + int(24 * s), bump_y, cx + int(72 * s), bump_y + bump_h + int(6 * s)],
            radius=max(1, int(6 * s)),
            fill=(48, 54, 61, 255),
            outline=(88, 166, 255, 120),
            width=max(1, int(2 * s))
        )

        # Center Guide Button (Glowing Xbox Emblem)
        guide_r = max(2, int(15 * s))
        guide_y = cy - int(22 * s)
        # Glowing aura
        draw.ellipse(
            [cx - guide_r - int(4 * s), guide_y - guide_r - int(4 * s), cx + guide_r + int(4 * s), guide_y + guide_r + int(4 * s)],
            fill=(242, 204, 96, 60)
        )
        # Solid guide sphere
        draw.ellipse(
            [cx - guide_r, guide_y - guide_r, cx + guide_r, guide_y + guide_r],
            fill=(242, 204, 96, 255),
            outline=(255, 255, 255, 255),
            width=max(1, int(2 * s))
        )

        # Left Thumbstick (Offset Up-Left: classic Xbox layout)
        ls_x = cx - int(50 * s)
        ls_y = cy - int(12 * s)
        ls_r = max(2, int(18 * s))
        draw.ellipse(
            [ls_x - ls_r, ls_y - ls_r, ls_x + ls_r, ls_y + ls_r],
            fill=(22, 27, 34, 255),
            outline=(88, 166, 255, 255),
            width=max(1, int(3 * s))
        )
        inner_ls_r = max(1, int(8 * s))
        draw.ellipse(
            [ls_x - inner_ls_r, ls_y - inner_ls_r, ls_x + inner_ls_r, ls_y + inner_ls_r],
            fill=(88, 166, 255, 200)
        )

        # D-Pad (Down-Left: classic Xbox layout)
        dp_x = cx - int(28 * s)
        dp_y = cy + int(24 * s)
        dp_arm = max(2, int(9 * s))
        dp_w = max(1, int(6 * s))
        # Cross arms
        draw.rectangle([dp_x - dp_arm, dp_y - dp_w, dp_x + dp_arm, dp_y + dp_w], fill=(139, 148, 158, 255))
        draw.rectangle([dp_x - dp_w, dp_y - dp_arm, dp_x + dp_w, dp_y + dp_arm], fill=(139, 148, 158, 255))

        # Right Thumbstick (Down-Right: classic Xbox layout)
        rs_x = cx + int(28 * s)
        rs_y = cy + int(24 * s)
        rs_r = max(2, int(18 * s))
        draw.ellipse(
            [rs_x - rs_r, rs_y - rs_r, rs_x + rs_r, rs_y + rs_r],
            fill=(22, 27, 34, 255),
            outline=(88, 166, 255, 255),
            width=max(1, int(3 * s))
        )
        draw.ellipse(
            [rs_x - inner_ls_r, rs_y - inner_ls_r, rs_x + inner_ls_r, rs_y + inner_ls_r],
            fill=(88, 166, 255, 200)
        )

        # ABXY Face Buttons Diamond (Up-Right: classic Xbox layout)
        abxy_cx = cx + int(52 * s)
        abxy_cy = cy - int(12 * s)
        btn_r = max(1, int(6 * s))
        offset = int(14 * s)

        # A: Green (#7ee787) - Bottom
        draw.ellipse([abxy_cx - btn_r, abxy_cy + offset - btn_r, abxy_cx + btn_r, abxy_cy + offset + btn_r], fill=(126, 231, 135, 255))
        # B: Red (#f85149) - Right
        draw.ellipse([abxy_cx + offset - btn_r, abxy_cy - btn_r, abxy_cx + offset + btn_r, abxy_cy + btn_r], fill=(248, 81, 73, 255))
        # X: Cyan (#58a6ff) - Left
        draw.ellipse([abxy_cx - offset - btn_r, abxy_cy - btn_r, abxy_cx - offset + btn_r, abxy_cy + btn_r], fill=(88, 166, 255, 255))
        # Y: Gold (#f2cc60) - Top
        draw.ellipse([abxy_cx - btn_r, abxy_cy - offset - btn_r, abxy_cx + btn_r, abxy_cy - offset + btn_r], fill=(242, 204, 96, 255))

        images.append(img)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    images[0].save(
        output_path,
        format="ICO",
        sizes=[(im.width, im.height) for im in images],
        append_images=images[1:]
    )
    print(f"[✓] Successfully generated bespoke Xbox controller icon at:\n    {output_path}")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.join(base_dir, "assets")
    output_ico = os.path.join(assets_dir, "app_icon.ico")
    create_tool_icon(output_ico)


if __name__ == "__main__":
    main()

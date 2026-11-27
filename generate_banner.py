"""
Generate an animated banner GIF for the GitHub README.
This script creates a professional, animated hero banner for ClimateShield AI.
"""

from PIL import Image, ImageDraw, ImageFont
import math
import os

W, H = 1200, 300
FRAMES = 40
DURATION = 90  # ms per frame

FONT_TITLE = "C:/Windows/Fonts/seguisb.ttf"
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_REG = "C:/Windows/Fonts/segoeui.ttf"

title_font = ImageFont.truetype(FONT_TITLE, 58)
sub_font = ImageFont.truetype(FONT_REG, 22)
stat_num_font = ImageFont.truetype(FONT_BOLD, 30)
stat_label_font = ImageFont.truetype(FONT_REG, 15)
badge_font = ImageFont.truetype(FONT_BOLD, 16)

TEAL = (0, 212, 170)
PURPLE = (99, 102, 241)
WHITE = (240, 244, 248)


def lerp_color(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def make_gradient(shift):
    """Create animated dark gradient background."""
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / H
        # Animated blend between dark navy shades
        base = lerp_color((8, 13, 22), (19, 30, 45), t)
        wave = int(6 * math.sin(shift + t * 3))
        r = max(0, min(255, base[0] + wave))
        g = max(0, min(255, base[1] + wave))
        b = max(0, min(255, base[2] + wave))
        for x in range(W):
            px[x, y] = (r, g, b)
    return img


def draw_grid(draw, frame):
    """Draw animated perspective grid."""
    offset = (frame * 3) % 60
    for x in range(-60 + offset, W + 60, 60):
        draw.line([(x, 0), (x, H)], fill=(0, 212, 170, 12), width=1)
    for y in range(0, H, 60):
        draw.line([(0, y), (W, y)], fill=(0, 212, 170, 10), width=1)


def draw_orb(img, cx, cy, radius, color, intensity):
    """Draw a soft radial glow orb."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for r in range(radius, 0, -4):
        alpha = int(intensity * (1 - r / radius) ** 2)
        d.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            fill=(color[0], color[1], color[2], alpha)
        )
    img.alpha_composite(layer)


def draw_shimmer_title(img, frame):
    """Draw the title with an animated shimmer sweep using a mask."""
    draw = ImageDraw.Draw(img)
    text = "ClimateShield AI"
    bbox = draw.textbbox((0, 0), text, font=title_font)
    tw = bbox[2] - bbox[0]
    x0 = (W - tw) // 2
    y0 = 48

    # Base white text
    draw.text((x0, y0), text, font=title_font, fill=WHITE)

    # Mask for text
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.text((x0, y0), text, font=title_font, fill=255)

    # Moving shimmer band
    shimmer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shimmer)
    sx = int((frame / FRAMES) * (W + 400)) - 200
    for i in range(220):
        alpha = int(90 * math.sin(math.pi * i / 220))
        xx = sx + i
        sd.rectangle([xx, y0 - 10, xx + 1, y0 + 70], fill=(0, 212, 170, alpha))

    img.paste(Image.composite(shimmer.convert("RGB"), img, mask), (0, 0))


def draw_badge(img, frame):
    """Draw pulsing badge above title."""
    draw = ImageDraw.Draw(img)
    text = "🚀 AI-POWERED CLIMATE RISK PREDICTION"
    bbox = draw.textbbox((0, 0), text, font=badge_font)
    tw = bbox[2] - bbox[0]
    x0 = (W - tw) // 2 - 16
    y0 = 16
    pulse = int(40 + 25 * math.sin(frame * 0.35))
    draw.rounded_rectangle(
        [x0, y0, x0 + tw + 32, y0 + 30], radius=15,
        fill=(0, 50, 45), outline=(0, 212, 170), width=1
    )
    draw.text((x0 + 16, y0 + 6), text, font=badge_font, fill=TEAL)


def draw_subtitle(img):
    draw = ImageDraw.Draw(img)
    text = "Supply Chain Early Warning System  ·  Random Forest ML  ·  85.10% Test Accuracy"
    bbox = draw.textbbox((0, 0), text, font=sub_font)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, 122), text, font=sub_font, fill=(169, 184, 204))


def draw_stats(img, frame):
    """Draw 4 animated stat boxes."""
    draw = ImageDraw.Draw(img)
    stats = [
        ("85.10%", "TEST ACCURACY"),
        ("5,000", "SYNTHETIC SAMPLES"),
        ("7", "INPUT FEATURES"),
        ("3", "RISK LEVELS"),
    ]
    box_w = 250
    gap = 20
    total = box_w * 4 + gap * 3
    start = (W - total) // 2
    y0 = 172

    for i, (num, label) in enumerate(stats):
        x0 = start + i * (box_w + gap)
        # subtle pulse on border
        a = int(60 + 40 * math.sin(frame * 0.25 + i))
        draw.rounded_rectangle(
            [x0, y0, x0 + box_w, y0 + 92], radius=14,
            fill=(22, 32, 47), outline=(0, 180, 150), width=1
        )
        nb = draw.textbbox((0, 0), num, font=stat_num_font)
        draw.text((x0 + (box_w - (nb[2] - nb[0])) // 2, y0 + 16), num, font=stat_num_font, fill=TEAL)
        lb = draw.textbbox((0, 0), label, font=stat_label_font)
        draw.text((x0 + (box_w - (lb[2] - lb[0])) // 2, y0 + 58), label, font=stat_label_font, fill=(148, 163, 184))


def draw_progress(img, frame):
    """Draw animated progress bar at bottom."""
    draw = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 100, 282, W - 100, 290
    draw.rounded_rectangle([x0, y0, x1, y1], radius=4, fill=(30, 41, 59))

    fill_w = int((x1 - x0) * 0.851)
    # shimmer the fill end
    animation = 0.5 + 0.5 * math.sin(frame * 0.3)
    end_x = x0 + int(fill_w * (0.97 + 0.03 * animation))
    draw.rounded_rectangle([x0, y0, end_x, y1], radius=4, fill=TEAL)


def make_frame(frame):
    img = make_gradient(frame * 0.15).convert("RGBA")
    draw_grid(ImageDraw.Draw(img), frame)
    # Animated glowing orbs
    orb1_x = 250 + int(120 * math.sin(frame * 0.12))
    orb1_y = 60 + int(40 * math.cos(frame * 0.1))
    draw_orb(img, orb1_x, orb1_y, 220, TEAL, 45)
    orb2_x = 950 + int(100 * math.cos(frame * 0.09))
    orb2_y = 180 + int(50 * math.sin(frame * 0.11))
    draw_orb(img, orb2_x, orb2_y, 200, PURPLE, 40)
    draw_badge(img, frame)
    draw_shimmer_title(img, frame)
    draw_subtitle(img)
    draw_stats(img, frame)
    draw_progress(img, frame)
    return img.convert("RGB")


def main():
    print("Generating animated banner...")
    frames = [make_frame(f) for f in range(FRAMES)]

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "banner.gif")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION,
        loop=0,
        optimize=True,
        disposal=2
    )
    print(f"Saved: {out_path}")
    print(f"Size: {os.path.getsize(out_path) / 1024:.1f} KB | {FRAMES} frames")


if __name__ == "__main__":
    main()

"""Generate an animated banner GIF for the GitHub README - gold/coral identity."""
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1200, 260
FRAMES = 30
DUR = 70

FONT_TITLE = "C:/Windows/Fonts/seguisb.ttf"
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_REG = "C:/Windows/Fonts/segoeui.ttf"

title_font = ImageFont.truetype(FONT_TITLE, 52)
sub_font = ImageFont.truetype(FONT_REG, 22)
stat_font = ImageFont.truetype(FONT_BOLD, 28)
label_font = ImageFont.truetype(FONT_REG, 15)
badge_font = ImageFont.truetype(FONT_BOLD, 16)

GOLD = (245, 185, 66)
CORAL = (255, 107, 87)
WHITE = (245, 241, 232)
MUTED = (154, 166, 178)
BG = (12, 15, 20)


def frame(i):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # moving grid
    off = (i * 3) % 48
    for x in range(-48, W + 48, 48):
        d.line([(x + off, 0), (x + off, H)], fill=(22, 27, 34), width=1)
    for y in range(0, H, 48):
        d.line([(0, y), (W, y)], fill=(22, 27, 34), width=1)
    # pulsing accent bar
    pulse = int(4 + 4 * (1 + math.sin(i * 0.4)) / 2)
    d.rectangle([0, 0, 6, H], fill=GOLD)
    # diamond logo with pulse
    cx, cy = 52, 52
    s = 10 + pulse // 3
    d.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], fill=GOLD)

    d.text((80, 30), "ClimateShield AI", font=title_font, fill=WHITE)
    d.text((82, 96), "AI-Powered Climate Risk Prediction & Supply Chain Early Warning", font=sub_font, fill=MUTED)

    # animated badge - shimmer
    bx = 82
    badge_text = "LIVE  -  REAL CLIMATE DATA"
    bw = d.textbbox((0, 0), badge_text, font=badge_font)[2] + 30
    d.rectangle([bx, 134, bx + bw, 170], outline=GOLD, width=2)
    shimmer_x = bx + int((i / FRAMES) * bw)
    d.line([(shimmer_x, 136), (shimmer_x, 168)], fill=GOLD, width=2)
    d.text((bx + 15, 141), badge_text, font=badge_font, fill=GOLD)

    # stats with counting animation
    stats = [("10,960", "REAL RECORDS"), ("10", "INDIAN CITIES"), ("200", "DECISION TREES"), ("99.95%", "TEST ACCURACY")]
    sx = 80
    prog = min(1.0, (i + 1) / 12)
    for val, label in stats:
        num = val
        if val == "99.95%":
            num = f"{99.95 * prog:.2f}%"
        elif val == "10,960":
            num = f"{int(10960 * prog):,}"
        elif val == "200":
            num = str(int(200 * prog))
        d.text((sx, 196), num, font=stat_font, fill=GOLD if i % 6 < 3 else CORAL)
        d.text((sx, 232), label, font=label_font, fill=MUTED)
        sx += 275
    return img


frames = [frame(i) for i in range(FRAMES)]
frames[0].save("C:/Users/ASUS/Desktop/ClimateShield_Vercel/assets_banner.gif",
               save_all=True, append_images=frames[1:], duration=DUR, loop=0, optimize=True)
print("Banner saved")

#!/usr/bin/env python3
"""Render the Doppio poster (1600x900) with PIL — final revision.

Design: dark premium purple poster. Big hook on the left, a clean
notes card on the right showing a meeting turning into action items,
the official Doppio logo top-left, language chips, and three trust
badges along the bottom. A small spaced-caps label above the card
sells the transformation: live talk in, clean notes out.
All text in English, kept short for X timeline size.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H = 1600, 900
REPO = "/home/hatch/workspace/makefun/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401-entry"
OUT = REPO + "/poster.png"

OUTFIT = "/tmp/Outfit-Bold.ttf"
LIB_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
LIB_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
BENGALI_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansBengali-Condensed.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansBengali-Medium.ttf",
]


def pick_bengali():
    for p in BENGALI_CANDIDATES:
        if os.path.exists(p):
            return p
    return LIB_REG


def load_font(path, size, want_bold=False):
    try:
        f = ImageFont.truetype(path, size)
        try:
            f.set_variation_by_name("Bold")
        except Exception:
            pass
        return f
    except Exception:
        return ImageFont.truetype(LIB_BOLD if want_bold else LIB_REG, size)


def bold(size):
    return load_font(OUTFIT, size, want_bold=True)


def regular(size):
    return load_font(LIB_REG, size)


def bengali(size):
    return load_font(pick_bengali(), size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def paint_gradient(img, top, bottom):
    px = img.load()
    for y in range(H):
        c = lerp(top, bottom, y / (H - 1))
        for x in range(W):
            px[x, y] = c


def soft_blob(base, cx, cy, r, color, alpha):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.55))
    base.alpha_composite(layer)


def spaced_caps(text):
    """Letter-space a caps label, keeping word gaps wider than letter gaps."""
    def space_word(w):
        return " ".join(list(w))

    def space_phrase(phrase):
        return "   ".join(space_word(w) for w in phrase.split(" "))

    return "   →   ".join(space_phrase(p) for p in text.split(" → "))


def draw_logo(img, d, x, y, s):
    """Official Doppio mark, unaltered. On dark, #3B2C56 -> #F3EEE9.
    viewBox 330x100: cream circle (42,46,r26), coral circle (62,58,r22),
    peach overlap clipped to the cream circle, Outfit 700 wordmark."""
    ink = (243, 238, 233)      # #F3EEE9
    coral = (240, 102, 74)     # #F0664A
    peach = (244, 164, 126)    # #F4A47E

    cx1, cy1 = x + 42 * s, y + 46 * s
    cx2, cy2 = x + 62 * s, y + 58 * s
    d.ellipse([cx1 - 26 * s, cy1 - 26 * s, cx1 + 26 * s, cy1 + 26 * s], fill=ink)
    d.ellipse([cx2 - 22 * s, cy2 - 22 * s, cx2 + 22 * s, cy2 + 22 * s], fill=coral)

    # peach overlap clipped to the cream circle: build it on its own
    # layer, then keep only the part inside the cream circle's mask.
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse(
        [cx1 - 26 * s, cy1 - 26 * s, cx1 + 26 * s, cy1 + 26 * s], fill=255)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(
        [cx2 - 22 * s, cy2 - 22 * s, cx2 + 22 * s, cy2 + 22 * s],
        fill=peach + (255,))
    a = layer.split()[3]
    layer.putalpha(ImageChops.multiply(a, mask))
    img.alpha_composite(layer)

    f = bold(int(50 * s))
    tx, ty = x + 100 * s, y + 68 * s
    d.text((tx, ty), "Dop", font=f, fill=ink, anchor="ls")
    w1 = d.textlength("Dop", font=f)
    d.text((tx + w1, ty), "p", font=f, fill=coral, anchor="ls")
    w2 = d.textlength("p", font=f)
    d.text((tx + w1 + w2, ty), "io", font=f, fill=ink, anchor="ls")


def pill(d, x, y, text, font, fg, bg, pad_x=26, pad_y=13):
    tw = d.textlength(text, font=font)
    th = font.size
    d.rounded_rectangle([x, y, x + tw + 2 * pad_x, y + th + 2 * pad_y],
                        radius=(th + 2 * pad_y) // 2, fill=bg)
    d.text((x + pad_x, y + pad_y + th // 2), text, font=font, fill=fg, anchor="lm")
    return x + tw + 2 * pad_x


base = Image.new("RGBA", (W, H), (22, 10, 42, 255))
paint_gradient(base, (26, 12, 52), (46, 17, 84))
soft_blob(base, 1380, 140, 320, (124, 92, 255), 60)
soft_blob(base, 240, 780, 300, (240, 102, 74), 42)
soft_blob(base, 1560, 820, 260, (244, 164, 126), 36)

d = ImageDraw.Draw(base)

# ---- logo, top left (slightly larger for timeline legibility) ----
draw_logo(base, d, 88, 58, 0.78)

# ---- hook, left column ----
hook = bold(118)
d.text((88, 268), "Every word.", font=hook, fill=(255, 255, 255))
d.text((88, 388), "Noted.", font=hook, fill=(244, 164, 126))
d.rectangle([92, 516, 212, 524], fill=(240, 102, 74))
sub = regular(40)
d.text((92, 548), "AI notes for meetings, classes & calls —", font=sub, fill=(226, 216, 240))
d.text((92, 600), "in 60+ languages, even mid-sentence.", font=sub, fill=(226, 216, 240))

# language chips: white pills, dark text, Bangla in its own script
chip_font = bold(30)
cx = 92
cx = pill(d, cx, 676, "English", chip_font, (59, 44, 86), (247, 242, 234), pad_x=22, pad_y=10) + 16
cx = pill(d, cx, 676, "বাংলা", bengali(30), (59, 44, 86), (247, 242, 234), pad_x=22, pad_y=10) + 16
cx = pill(d, cx, 676, "Español", chip_font, (59, 44, 86), (247, 242, 234), pad_x=22, pad_y=10) + 16
cx = pill(d, cx, 676, "60+ more", chip_font, (59, 44, 86), (247, 242, 234), pad_x=22, pad_y=10) + 16

# ---- transformation label above the card ----
label = spaced_caps("LIVE TALK → CLEAN NOTES")
d.text((920, 148), label, font=bold(24), fill=(244, 164, 126))

# ---- notes card, right side ----
card_x, card_y, card_w, card_h = 920, 190, 592, 480
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.rounded_rectangle([card_x + 10, card_y + 14, card_x + card_w + 10, card_y + card_h + 14],
                     radius=28, fill=(0, 0, 0, 110))
shadow = shadow.filter(ImageFilter.GaussianBlur(14))
base.alpha_composite(shadow)
d = ImageDraw.Draw(base)
d.rounded_rectangle([card_x, card_y, card_x + card_w, card_y + card_h],
                    radius=28, fill=(247, 242, 234))
d.rounded_rectangle([card_x, card_y, card_x + card_w, card_y + 74],
                    radius=28, fill=(240, 102, 74))
d.rectangle([card_x, card_y + 40, card_x + card_w, card_y + 74], fill=(240, 102, 74))
d.text((card_x + 30, card_y + 37), "Meeting notes — Product sync", font=bold(30), fill=(255, 255, 255))

lines = [
    ("Aisha", "Ship the new onboarding by Friday.", (124, 92, 255)),
    ("Rahul", "Pricing page needs the free tier first.", (240, 102, 74)),
    ("Maya", "I will draft the launch post today.", (38, 160, 120)),
]
ly = card_y + 108
for name, text, dot in lines:
    d.ellipse([card_x + 30, ly + 6, card_x + 48, ly + 24], fill=dot)
    d.text((card_x + 62, ly), name, font=bold(27), fill=(59, 44, 86))
    d.text((card_x + 62, ly + 34), text, font=regular(25), fill=(90, 78, 110))
    ly += 88

d.line([card_x + 30, ly + 4, card_x + card_w - 30, ly + 4], fill=(214, 205, 225), width=2)
ly += 22
d.text((card_x + 30, ly), "✓  Action items", font=bold(27), fill=(59, 44, 86))
d.text((card_x + 30, ly + 40), "✓  Ask Doppio — answers with timestamps", font=bold(25), fill=(90, 78, 110))

# ---- bottom badges ----
badge_font = bold(30)
bx = 88
for label in ["No bot joins", "Audio never stored", "Free · 2 hrs / month"]:
    bx = pill(d, bx, 800, label, badge_font, (26, 12, 52), (244, 164, 126), pad_x=26, pad_y=13) + 18

d.text((1512, 838), "heydoppio.com", font=bold(28), fill=(200, 185, 220), anchor="rs")

base.convert("RGB").save(OUT, quality=95)
print("saved", OUT)

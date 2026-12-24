import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
WIN = ROOT / "windows"
ANDROID_RES = ROOT / "android" / "res"
WEB = ROOT / "web" / "chromebook"
WEB_SIZES = [192, 512]
ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]

# Coordinates are in the Android adaptive-icon 108x108 viewport.
VIEWPORT = 108.0
SS = 2048  # supersampled working size
SCALE = SS / VIEWPORT

BG_TOP = (22, 35, 63)
BG_BOTTOM = (7, 13, 25)
SHIELD_TOP = (56, 189, 248)
SHIELD_BOTTOM = (29, 78, 216)
CHECK = (248, 250, 252)

SHIELD_CUBIC_RIGHT = [(76, 67), (66, 79), (54, 86)]
SHIELD_CUBIC_LEFT = [(42, 79), (32, 67), (32, 52)]
CHECK_POINTS = [(42, 57), (51, 66), (68, 45)]
CHECK_WIDTH = 8.0


def s(value):
    return value * SCALE


def bezier(p0, p1, p2, p3, steps=32):
    out = []
    for i in range(1, steps + 1):
        t = i / steps
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def shield_points():
    pts = [(36, 30), (72, 30)]
    for i in range(1, 9):
        a = -math.pi / 2 + i * (math.pi / 2) / 8
        pts.append((72 + 4 * math.cos(a), 34 + 4 * math.sin(a)))
    pts.append((76, 52))
    pts += bezier((76, 52), *SHIELD_CUBIC_RIGHT)
    pts += bezier((54, 86), *SHIELD_CUBIC_LEFT)
    pts.append((32, 34))
    for i in range(1, 9):
        a = math.pi + i * (math.pi / 2) / 8
        pts.append((36 + 4 * math.cos(a), 34 + 4 * math.sin(a)))
    return [(s(x), s(y)) for x, y in pts]


def gradient(size, top, bottom):
    ramp = ImageOps.colorize(Image.linear_gradient("L"), black=top, white=bottom)
    return ramp.resize(size, Image.Resampling.BILINEAR).convert("RGB")


def rounded_bg():
    canvas = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    mask = Image.new("L", (SS, SS), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, SS - 1, SS - 1], radius=s(24), fill=255
    )
    bg = gradient((SS, SS), BG_TOP, BG_BOTTOM).convert("RGBA")
    canvas.paste(bg, (0, 0), mask)
    return canvas


def draw_shield(canvas):
    mask = Image.new("L", (SS, SS), 0)
    ImageDraw.Draw(mask).polygon(shield_points(), fill=255)
    shield = gradient((SS, SS), SHIELD_TOP, SHIELD_BOTTOM).convert("RGBA")
    canvas.paste(shield, (0, 0), mask)

    draw = ImageDraw.Draw(canvas)
    width = max(1, round(s(CHECK_WIDTH)))
    draw.line([(s(x), s(y)) for x, y in CHECK_POINTS], fill=CHECK, width=width, joint="curve")
    r = width / 2
    for x, y in (CHECK_POINTS[0], CHECK_POINTS[-1]):
        cx, cy = s(x), s(y)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CHECK)


def render_full_bleed():
    canvas = gradient((SS, SS), BG_TOP, BG_BOTTOM).convert("RGBA")
    draw_shield(canvas)
    return canvas


def render_rounded():
    canvas = rounded_bg()
    draw_shield(canvas)
    return canvas


def main():
    rounded = render_rounded()
    full = render_full_bleed()

    WIN.mkdir(exist_ok=True)
    big = rounded.resize((256, 256), Image.Resampling.LANCZOS)
    big.save(WIN / "icon.png")
    big.save(WIN / "icon.ico", sizes=[(size, size) for size in ICO_SIZES])
    print(f"wrote {WIN / 'icon.png'} and {WIN / 'icon.ico'}")

    WEB.mkdir(parents=True, exist_ok=True)
    for size in WEB_SIZES:
        rounded.resize((size, size), Image.Resampling.LANCZOS).save(WEB / f"icon-{size}.png")
    # Maskable icons must be full-bleed; the shield already sits inside the safe zone.
    full.resize((512, 512), Image.Resampling.LANCZOS).save(WEB / "icon-maskable-512.png")
    print(f"wrote the web icons into {WEB}")


if __name__ == "__main__":
    main()

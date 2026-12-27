#!/usr/bin/env python3
"""Generate Integrity Client brand assets from branding/logo.svg.

    pip install pillow resvg-py
    python tools/gen_branding.py

Inputs:
    branding/logo.svg            the source emblem (black backdrop is ignored)
    branding/credits-source.png  the full-size credits illustration

Outputs:
    branding/logo.png, branding/logo-lockup.png, branding/credits.png
    windows/icon.png, windows/icon.ico
    web/chromebook/icon-*.png
    fastlane/metadata/android/en-US/images/icon.png
    android/res/drawable-nodpi/ic_launcher_foreground.png
"""

from __future__ import annotations

import io
import re
from pathlib import Path

import resvg_py
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "branding"
WIN = ROOT / "windows"
ANDROID_RES = ROOT / "android" / "res"
WEB = ROOT / "web" / "chromebook"
FASTLANE = ROOT / "fastlane" / "metadata" / "android" / "en-US" / "images"

ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]
BLACK = (0, 0, 0, 255)

FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\bahnschrift.ttf"),
    Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
]


def emblem() -> Image.Image:
    """Render the white emblem from the SVG on transparency, cropped to its ink."""
    svg = (BRAND / "logo.svg").read_text(encoding="utf-8")
    # The source SVG has two full-canvas backdrop rects; drop them.
    svg = re.sub(r'<rect[^>]*x="-150"[^>]*/>', "", svg)
    png = resvg_py.svg_to_bytes(svg_string=svg, width=1400, height=1400)
    img = Image.open(io.BytesIO(bytes(png))).convert("RGBA")
    bbox = img.getchannel("A").getbbox()
    if bbox is None:
        raise SystemExit("branding/logo.svg rendered empty")
    return img.crop(bbox)


def fit_height(img: Image.Image, height: int) -> Image.Image:
    width = max(1, round(img.width * height / img.height))
    return img.resize((width, height), Image.Resampling.LANCZOS)


def rounded_icon(emblem: Image.Image, size: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    radius = round(size * 24 / 108)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size - 1, size - 1], radius=radius, fill=255
    )
    icon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    icon.paste(Image.new("RGBA", (size, size), BLACK), (0, 0), mask)
    mark = fit_height(emblem, round(size * 0.70))
    icon.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return icon


def full_icon(emblem: Image.Image, size: int) -> Image.Image:
    icon = Image.new("RGBA", (size, size), BLACK)
    mark = fit_height(emblem, round(size * 0.74))
    icon.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return icon


def tracked_text_layer(
    text: str, font: ImageFont.FreeTypeFont, tracking: int, fill: tuple[int, int, int, int]
) -> Image.Image:
    asc, desc = font.getmetrics()
    widths = [font.getlength(c) for c in text]
    width = int(sum(widths) + tracking * (len(text) - 1)) + 48
    layer = Image.new("RGBA", (width, asc + desc + 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x = 24.0
    for char, adv in zip(text, widths):
        draw.text((x, 24), char, font=font, fill=fill)
        x += adv + tracking
    bbox = layer.getchannel("A").getbbox()
    if bbox is None:
        raise SystemExit(f"empty text layer for {text!r}")
    return layer.crop(bbox)


def lockup(emblem: Image.Image, out_width: int = 528) -> Image.Image:
    font_path = next((p for p in FONT_CANDIDATES if p.is_file()), None)
    if font_path is None:
        raise SystemExit("no bold font found for the wordmark")
    font = ImageFont.truetype(str(font_path), 176)
    if font_path.name == "bahnschrift.ttf":
        try:
            font.set_variation_by_name("SemiBold")
        except (OSError, ValueError):
            pass
    line1 = tracked_text_layer("INTEGRITY", font, 14, (255, 255, 255, 255))
    line2 = tracked_text_layer("CLIENT", font, 14, (203, 213, 225, 255))
    line_gap = 26
    text_w = max(line1.width, line2.width)
    text_h = line1.height + line_gap + line2.height
    text = Image.new("RGBA", (text_w, text_h), (0, 0, 0, 0))
    text.alpha_composite(line1, (0, 0))
    text.alpha_composite(line2, (0, line1.height + line_gap))

    mark = fit_height(emblem, text_h + 6)
    gap_x = 62
    pad = 24
    content_w = mark.width + gap_x + text_w
    content_h = max(mark.height, text_h)
    fg = Image.new("RGBA", (content_w + pad * 2, content_h + pad * 2), (0, 0, 0, 0))
    fg.alpha_composite(mark, (pad, pad + (content_h - mark.height) // 2))
    fg.alpha_composite(text, (pad + mark.width + gap_x, pad + (content_h - text_h) // 2))

    alpha = fg.getchannel("A")
    shadow = Image.new("RGBA", fg.size, (0, 0, 0, 0))
    shadow.paste(Image.new("RGBA", fg.size, (0, 0, 0, 170)), (0, 0), alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    out = Image.new("RGBA", fg.size, (0, 0, 0, 0))
    out.alpha_composite(shadow, (0, 8))
    out.alpha_composite(fg)
    bbox = out.getchannel("A").getbbox()
    if bbox is None:
        raise SystemExit("empty lockup")
    out = out.crop(bbox)
    height = round(out.height * out_width / out.width)
    return out.resize((out_width, height), Image.Resampling.LANCZOS)


def credits_art(out_width: int = 468) -> Image.Image:
    src = Image.open(BRAND / "credits-source.png").convert("RGBA")
    height = round(src.height * out_width / src.width)
    resized = src.resize((out_width, height), Image.Resampling.LANCZOS)
    # The line art is two ink colours plus antialiasing, so a palette PNG is tiny.
    return resized.quantize(
        colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE
    )


def main() -> int:
    mark = emblem()

    BRAND.mkdir(exist_ok=True)
    rounded_icon(mark, 512).save(BRAND / "logo.png", optimize=True)
    lockup(mark).save(BRAND / "logo-lockup.png", optimize=True)
    credits_art().save(BRAND / "credits.png", optimize=True)
    print("wrote branding/logo.png, branding/logo-lockup.png, branding/credits.png")

    WIN.mkdir(exist_ok=True)
    win_icon = rounded_icon(mark, 256)
    win_icon.save(WIN / "icon.png", optimize=True)
    win_icon.save(WIN / "icon.ico", sizes=[(s, s) for s in ICO_SIZES])
    print(f"wrote {WIN / 'icon.png'} and {WIN / 'icon.ico'}")

    WEB.mkdir(parents=True, exist_ok=True)
    for size in (192, 512):
        rounded_icon(mark, size).save(WEB / f"icon-{size}.png", optimize=True)
    # Maskable icons are full-bleed; keep the emblem inside the safe circle.
    full_icon(mark, 512).save(WEB / "icon-maskable-512.png", optimize=True)
    print(f"wrote the web icons into {WEB}")

    FASTLANE.mkdir(parents=True, exist_ok=True)
    rounded_icon(mark, 512).save(FASTLANE / "icon.png", optimize=True)

    fg_dir = ANDROID_RES / "drawable-nodpi"
    fg_dir.mkdir(parents=True, exist_ok=True)
    foreground = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    android_mark = fit_height(mark, round(432 * 0.46))
    foreground.alpha_composite(
        android_mark,
        ((432 - android_mark.width) // 2, (432 - android_mark.height) // 2),
    )
    foreground.save(fg_dir / "ic_launcher_foreground.png", optimize=True)
    print(f"wrote {fg_dir / 'ic_launcher_foreground.png'}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

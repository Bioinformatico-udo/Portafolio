#!/usr/bin/env python3
"""
Generate og-preview.png (1200x630) for José Gregorio Morillo Rojas' portfolio.
Robust font download with jsDelivr + GitHub raw fallback + system font fallback.

Usage:
    pip install pillow
    python make_og.py
"""

from __future__ import annotations

import math
import os
import platform
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
W, H = 1200, 630
OUT = "og-preview.png"

NAME_LINE_1 = "José Gregorio"
NAME_LINE_2 = "Morillo Rojas"
ROLE = "Scientific Programmer"
TAGLINE = "Computer Vision for Biological Imaging"
STACK = "Python & R"
URL = "bioinformatico-udo.github.io"
ORCID = "0009-0004-3569-1240"
BADGE = "Open to Remote"

# Palette
BG_DARK = (15, 23, 42)
BG_MID = (30, 58, 138)
BG_LIGHT = (14, 165, 233)
ACCENT = (56, 189, 248)
ACCENT_2 = (125, 211, 252)
GREEN = (34, 197, 94)
GREEN_SOFT = (134, 239, 172)
ORCID_GREEN = (166, 206, 57)
WHITE = (255, 255, 255)
MUTED = (203, 213, 225)

# Fonts: try jsDelivr first, then GitHub raw
FONT_DIR = Path("fonts")
FONT_SOURCES = {
    "regular": [
        "https://cdn.jsdelivr.net/gh/rsms/inter@master/docs/font-files/Inter-Regular.ttf",
        "https://raw.githubusercontent.com/rsms/inter/master/docs/font-files/Inter-Regular.ttf",
    ],
    "medium": [
        "https://cdn.jsdelivr.net/gh/rsms/inter@master/docs/font-files/Inter-Medium.ttf",
        "https://raw.githubusercontent.com/rsms/inter/master/docs/font-files/Inter-Medium.ttf",
    ],
    "semibold": [
        "https://cdn.jsdelivr.net/gh/rsms/inter@master/docs/font-files/Inter-SemiBold.ttf",
        "https://raw.githubusercontent.com/rsms/inter/master/docs/font-files/Inter-SemiBold.ttf",
    ],
    "bold": [
        "https://cdn.jsdelivr.net/gh/rsms/inter@master/docs/font-files/Inter-Bold.ttf",
        "https://raw.githubusercontent.com/rsms/inter/master/docs/font-files/Inter-Bold.ttf",
    ],
    "extrabold": [
        "https://cdn.jsdelivr.net/gh/rsms/inter@master/docs/font-files/Inter-ExtraBold.ttf",
        "https://raw.githubusercontent.com/rsms/inter/master/docs/font-files/Inter-ExtraBold.ttf",
    ],
    "mono": [
        "https://cdn.jsdelivr.net/gh/JetBrains/JetBrainsMono@master/fonts/ttf/JetBrainsMono-SemiBold.ttf",
        "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/fonts/ttf/JetBrainsMono-SemiBold.ttf",
    ],
}
FONT_FILENAMES = {
    "regular": "Inter-Regular.ttf",
    "medium": "Inter-Medium.ttf",
    "semibold": "Inter-SemiBold.ttf",
    "bold": "Inter-Bold.ttf",
    "extrabold": "Inter-ExtraBold.ttf",
    "mono": "JetBrainsMono-SemiBold.ttf",
}


# ---------------------------------------------------------------------------
# FONT HANDLING
# ---------------------------------------------------------------------------
def system_font_fallback(weight: str) -> Path | None:
    """Try to locate a decent system font for the given weight."""
    system = platform.system()
    candidates = {
        "Windows": {
            "regular": ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"],
            "medium": ["C:/Windows/Fonts/seguisb.ttf", "C:/Windows/Fonts/arial.ttf"],
            "semibold": ["C:/Windows/Fonts/seguisb.ttf", "C:/Windows/Fonts/arialbd.ttf"],
            "bold": ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"],
            "extrabold": ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"],
            "mono": ["C:/Windows/Fonts/consola.ttf"],
        },
        "Darwin": {
            "regular": ["/System/Library/Fonts/Helvetica.ttc"],
            "medium": ["/System/Library/Fonts/Helvetica.ttc"],
            "semibold": ["/System/Library/Fonts/Helvetica.ttc"],
            "bold": ["/System/Library/Fonts/Helvetica.ttc"],
            "extrabold": ["/System/Library/Fonts/Helvetica.ttc"],
            "mono": ["/System/Library/Fonts/Menlo.ttc"],
        },
        "Linux": {
            "regular": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
            "medium": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
            "semibold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
            "bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
            "extrabold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
            "mono": ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"],
        },
    }
    for path in candidates.get(system, {}).get(weight, []):
        if Path(path).exists():
            return Path(path)
    return None


def download_font(urls: list[str], dest: Path) -> bool:
    for url in urls:
        try:
            print(f"⬇️  {dest.name} ← {url.split('/')[2]}")
            urllib.request.urlretrieve(url, dest)
            if dest.exists() and dest.stat().st_size > 1000:
                return True
        except Exception as exc:  # noqa: BLE001
            print(f"   ↳ failed: {exc}")
    return False


def ensure_fonts() -> dict[str, Path]:
    """Ensure all fonts exist locally; download or fall back to system."""
    FONT_DIR.mkdir(exist_ok=True)
    paths: dict[str, Path] = {}
    for key, urls in FONT_SOURCES.items():
        dest = FONT_DIR / FONT_FILENAMES[key]
        if dest.exists() and dest.stat().st_size > 1000:
            paths[key] = dest
            continue
        if download_font(urls, dest):
            paths[key] = dest
            continue
        print(f"⚠️  {FONT_FILENAMES[key]} unavailable, using system fallback for '{key}'")
        sys_font = system_font_fallback(key)
        if sys_font:
            paths[key] = sys_font
    if not paths:
        print("❌ No fonts available at all; Pillow default will be used (low quality).")
    return paths


def font(paths: dict[str, Path], weight: str, size: int) -> ImageFont.FreeTypeFont:
    p = paths.get(weight) or paths.get("bold") or paths.get("regular")
    if p and p.exists():
        try:
            return ImageFont.truetype(str(p), size)
        except Exception:  # noqa: BLE001
            pass
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# DRAWING HELPERS
# ---------------------------------------------------------------------------
def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    return tuple(int(lerp(c1[i], c2[i], t)) for i in range(3))


def diagonal_gradient(size, c_start, c_mid, c_end):
    w, h = size
    grad = Image.new("RGB", (w, h))
    gpx = grad.load()
    for y in range(h):
        for x in range(w):
            t = (x / w + y / h) / 2
            c = lerp_color(c_start, c_mid, t * 2) if t < 0.5 else lerp_color(c_mid, c_end, (t - 0.5) * 2)
            gpx[x, y] = c
    return grad


def radial_glow(size, center, radius, color, alpha=90):
    w, h = size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = layer.load()
    cx, cy = center
    for y in range(max(0, cy - radius), min(h, cy + radius)):
        for x in range(max(0, cx - radius), min(w, cx + radius)):
            d = math.hypot(x - cx, y - cy)
            if d < radius:
                a = int(alpha * (1 - d / radius) ** 2)
                px[x, y] = (color[0], color[1], color[2], a)
    return layer


def text_with_shadow(draw, xy, text, fnt, fill, shadow=(0, 0, 0, 120),
                     offset=(0, 3), blur=6):
    x, y = xy
    if shadow:
        layer = Image.new("RGBA", draw._image.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(layer)
        sd.text((x + offset[0], y + offset[1]), text, font=fnt, fill=shadow)
        if blur:
            layer = layer.filter(ImageFilter.GaussianBlur(blur))
        draw._image.alpha_composite(layer)
    draw.text((x, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------------------
# BUILD
# ---------------------------------------------------------------------------
def build():
    print("🔤 Preparing fonts...")
    fonts = ensure_fonts()
    for k, v in fonts.items():
        print(f"   {k:10s} → {v}")

    # Background
    bg = diagonal_gradient((W, H), BG_DARK, BG_MID, BG_LIGHT).convert("RGBA")
    bg = Image.alpha_composite(bg, radial_glow((W, H), (180, 140), 420, ACCENT, 110))
    bg = Image.alpha_composite(bg, radial_glow((W, H), (1040, 520), 480, (168, 85, 247), 90))

    # Vignette
    vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vpx = vignette.load()
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - W / 2) / (W / 2), (y - H / 2) / (H / 2))
            a = min(int(max(0, d - 0.6) * 180), 120)
            vpx[x, y] = (0, 0, 0, a)
    bg = Image.alpha_composite(bg, vignette)

    draw = ImageDraw.Draw(bg)

    # Fonts
    f_logo   = font(fonts, "extrabold", 46)
    f_name   = font(fonts, "extrabold", 78)
    f_role   = font(fonts, "semibold", 28)
    f_badge  = font(fonts, "semibold", 20)
    f_url    = font(fonts, "mono", 20)
    f_orcid  = font(fonts, "semibold", 18)
    f_orcid_i = font(fonts, "extrabold", 18)

    PAD = 72

    # Logo
    logo_x, logo_y = PAD, 56
    text_with_shadow(draw, (logo_x, logo_y), "JM", f_logo, WHITE, offset=(0, 3))
    jm_w = draw.textlength("JM", font=f_logo)
    dot_x = logo_x + jm_w + 2
    dot_y = logo_y + f_logo.size * 0.72
    draw.ellipse((dot_x, dot_y, dot_x + 14, dot_y + 14), fill=ACCENT)

    # Badge
    badge_w = draw.textlength(BADGE, font=f_badge)
    dot_r = 7
    badge_h = 44
    badge_total_w = dot_r * 2 + 12 + badge_w + 48
    badge_x = W - PAD - badge_total_w
    badge_y = 58
    pill = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((badge_x, badge_y, badge_x + badge_total_w, badge_y + badge_h),
                         radius=badge_h // 2, fill=(34, 197, 94, 40),
                         outline=(34, 197, 94, 160), width=2)
    bg = Image.alpha_composite(bg, pill)
    draw = ImageDraw.Draw(bg)
    gdx = badge_x + 22
    gdy = badge_y + badge_h // 2
    draw.ellipse((gdx - dot_r - 4, gdy - dot_r - 4, gdx + dot_r + 4, gdy + dot_r + 4),
                 outline=(34, 197, 94, 120), width=2)
    draw.ellipse((gdx - dot_r, gdy - dot_r, gdx + dot_r, gdy + dot_r), fill=GREEN)
    draw.text((gdx + dot_r + 10, badge_y + 10), BADGE, font=f_badge, fill=GREEN_SOFT)

    # Name
    name_y = 200
    text_with_shadow(draw, (PAD, name_y), NAME_LINE_1, f_name, WHITE, offset=(0, 5))
    text_with_shadow(draw, (PAD, name_y + 88), NAME_LINE_2, f_name, WHITE, offset=(0, 5))

    # Role line
    role_y = 420
    parts = [ROLE, "|", TAGLINE, "|", STACK]
    widths = [draw.textlength(p, font=f_role) for p in parts]
    gap = 16
    total = sum(widths) + gap * (len(parts) - 1)
    if total > W - 2 * PAD:
        scale = (W - 2 * PAD) / total
        f_role = font(fonts, "semibold", int(28 * scale))
        widths = [draw.textlength(p, font=f_role) for p in parts]
        total = sum(widths) + gap * (len(parts) - 1)
    x = PAD
    for i, part in enumerate(parts):
        if part == "|":
            draw.text((x, role_y + 2), "|", font=f_role, fill=(255, 255, 255, 90))
        elif i == 0:
            draw.text((x, role_y), part, font=f_role, fill=WHITE)
        elif i == 2:
            draw.text((x, role_y), part, font=f_role, fill=ACCENT_2)
        else:
            draw.text((x, role_y), part, font=f_role, fill=WHITE)
        x += widths[i] + gap

    # Divider
    bottom_y = H - 78
    line_y = bottom_y - 26
    line_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(line_layer)
    ld.line((PAD, line_y, W - PAD, line_y), fill=(255, 255, 255, 40), width=1)
    bg = Image.alpha_composite(bg, line_layer)
    draw = ImageDraw.Draw(bg)

    # URL
    draw.ellipse((PAD, bottom_y + 8, PAD + 10, bottom_y + 18), fill=ACCENT)
    draw.text((PAD + 20, bottom_y), URL, font=f_url, fill=ACCENT)

    # ORCID
    orcid_text = f"ORCID  {ORCID}"
    orcid_w = draw.textlength(orcid_text, font=f_orcid)
    icon_r = 15
    icon_gap = 10
    total_orcid_w = icon_r * 2 + icon_gap + orcid_w
    orcid_x = W - PAD - total_orcid_w
    orcid_cy = bottom_y + 12
    draw.ellipse((orcid_x, orcid_cy - icon_r, orcid_x + icon_r * 2, orcid_cy + icon_r),
                 fill=ORCID_GREEN)
    id_w = draw.textlength("iD", font=f_orcid_i)
    draw.text((orcid_x + icon_r - id_w / 2, orcid_cy - 10), "iD", font=f_orcid_i, fill=WHITE)
    draw.text((orcid_x + icon_r * 2 + icon_gap, bottom_y), orcid_text, font=f_orcid, fill=MUTED)

    # Save
    bg.convert("RGB").save(OUT, "PNG", optimize=True)
    print(f"\n✅ {OUT} creado ({W}x{H}) → {os.path.abspath(OUT)}")


if __name__ == "__main__":
    build()
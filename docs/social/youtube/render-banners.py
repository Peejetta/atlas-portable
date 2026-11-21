#!/usr/bin/env python3
"""Draft YouTube banners for That AI Bloke. 2560x1440, text in 1546x423 safe area."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUT = Path("/workspace/social-butterfly/youtube")
FONT_PATH = "/usr/share/fonts/truetype/sand-box/google/Geist/Geist-VariableFont_wght.ttf"

# Brand tokens from thataibloke.com styles.css
INK = (13, 13, 20)
BG_LIGHT = (241, 241, 241)  # matches existing social wordmark covers
BG_SITE = (251, 250, 247)
MUTED = (86, 86, 102)
ACCENT = (255, 90, 31)
ACCENT2 = (226, 72, 15)
PINK = (255, 61, 139)
VIOLET = (123, 92, 255)
BLUE = (47, 123, 255)
LIME = (198, 255, 61)
DARK = (11, 11, 18)
WHITE = (255, 255, 255)
OFFWHITE = (236, 235, 243)

W, H = 2560, 1440
SAFE_W, SAFE_H = 1546, 423
SAFE_X = (W - SAFE_W) // 2  # 507
SAFE_Y = (H - SAFE_H) // 2  # 508


def font(size, weight):
    f = ImageFont.truetype(FONT_PATH, size)
    f.set_variation_by_axes([weight])
    return f


def text_width(draw, text, fnt, tracking=0):
    if not text:
        return 0
    # tracking is extra px added after each character except the last
    w = 0
    for i, ch in enumerate(text):
        w += draw.textlength(ch, font=fnt)
        if i < len(text) - 1:
            w += tracking
    return w


def draw_tracked(draw, xy, text, fnt, fill, tracking=0):
    x, y = xy
    for i, ch in enumerate(text):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt)
        if i < len(text) - 1:
            x += tracking
    return x


def wordmark_parts(draw, size_thin, size_bold, track_thin, track_bold, gap):
    """Return (parts, total_width, max_height, baseline-friendly)."""
    f_thin = font(size_thin, 330)
    f_bold = font(size_bold, 780)
    parts = [
        ("THAT", f_thin, track_thin),
        ("AI", f_thin, track_thin),
        ("BLOKE", f_bold, track_bold),
    ]
    widths = [text_width(draw, t, f, tr) for t, f, tr in parts]
    total = sum(widths) + gap * 2
    # vertical metrics
    asc = max(f_thin.getmetrics()[0], f_bold.getmetrics()[0])
    desc = max(f_thin.getmetrics()[1], f_bold.getmetrics()[1])
    return parts, widths, total, asc, desc, f_thin, f_bold


def draw_wordmark(draw, cx, top, parts, widths, gap, colors, asc):
    total = sum(widths) + gap * (len(parts) - 1)
    x = cx - total / 2
    ys = []
    for (text, fnt, tracking), w, color in zip(parts, widths, colors):
        # sit all on the same baseline (top is the top of the em box using asc)
        y = top
        draw_tracked(draw, (x, y), text, fnt, color, tracking)
        x += w + gap
    return total


def gradient_bar(img, x, y, w, h, colors):
    """Horizontal gradient bar with rounded-ish ends via a mask."""
    bar = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = bar.load()
    stops = len(colors) - 1
    for i in range(w):
        t = i / max(w - 1, 1)
        p = t * stops
        k = min(int(p), stops - 1)
        f = p - k
        c1, c2 = colors[k], colors[k + 1]
        col = tuple(int(c1[j] + (c2[j] - c1[j]) * f) for j in range(3)) + (255,)
        for yy in range(h):
            px[i, yy] = col
    # rounded cap
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, w - 1, h - 1), radius=h / 2, fill=255)
    img.paste(Image.alpha_composite(Image.new("RGBA", (w, h), (0, 0, 0, 0)), bar), (x, y), mask)


def soft_orb(base, cx, cy, radius, color, alpha=90):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    orb = Image.new("L", (radius * 2, radius * 2), 0)
    od = ImageDraw.Draw(orb)
    # concentric fade
    for r in range(radius, 0, -1):
        a = int(255 * (r / radius) ** 2)
        # invert: centre brighter
        a = int(255 * (1 - (r / radius) ** 1.15))
        od.ellipse((radius - r, radius - r, radius + r, radius + r), fill=a)
    orb = orb.filter(ImageFilter.GaussianBlur(radius * 0.18))
    colored = Image.new("RGBA", orb.size, color + (0,))
    colored.putalpha(orb.point(lambda p: int(p * alpha / 255)))
    layer.paste(colored, (int(cx - radius), int(cy - radius)), colored)
    return Image.alpha_composite(base, layer)


def compose(variant):
    scale = 2
    ww, hh = W * scale, H * scale
    if variant == "light":
        # soft vertical wash, close to existing cover grey and site cream
        img = Image.new("RGB", (ww, hh), BG_LIGHT)
        px_row = Image.new("RGB", (1, hh))
        p = px_row.load()
        for y in range(hh):
            t = y / (hh - 1)
            p[0, y] = (
                int(251 - 8 * t),
                int(250 - 7 * t),
                int(247 - 6 * t),
            )
        img = px_row.resize((ww, hh), Image.Resampling.BILINEAR)
        rgba = img.convert("RGBA")
        rgba = soft_orb(rgba, int(0.26 * ww), int(0.40 * hh), int(560 * scale), ACCENT, 26)
        rgba = soft_orb(rgba, int(0.70 * ww), int(0.62 * hh), int(520 * scale), PINK, 18)
        rgba = soft_orb(rgba, int(0.86 * ww), int(0.34 * hh), int(540 * scale), VIOLET, 20)
        rgba = soft_orb(rgba, int(0.48 * ww), int(0.92 * hh), int(460 * scale), BLUE, 14)
        mark_colors = [INK, ACCENT, INK]
        tag_color = MUTED
        site_color = (70, 70, 86)
        tag = "Practical AI, no hype"
    else:
        img = Image.new("RGB", (ww, hh), DARK)
        rgba = img.convert("RGBA")
        # site hero-style orbs: orange, pink, violet, blue
        rgba = soft_orb(rgba, int(0.22 * ww), int(0.38 * hh), int(700 * scale), (255, 138, 31), 140)
        rgba = soft_orb(rgba, int(0.55 * ww), int(0.58 * hh), int(660 * scale), PINK, 130)
        rgba = soft_orb(rgba, int(0.84 * ww), int(0.34 * hh), int(700 * scale), VIOLET, 140)
        rgba = soft_orb(rgba, int(0.70 * ww), int(0.92 * hh), int(560 * scale), BLUE, 110)
        # slight darkening veil so type stays sharp
        veil = Image.new("RGBA", (ww, hh), (11, 11, 18, 55))
        rgba = Image.alpha_composite(rgba, veil)
        mark_colors = [WHITE, ACCENT, WHITE]
        tag_color = OFFWHITE
        site_color = (201, 200, 216)
        tag = "Ex tradie. Useful AI."

    draw = ImageDraw.Draw(rgba)
    sx, sy, sw, sh = SAFE_X * scale, SAFE_Y * scale, SAFE_W * scale, SAFE_H * scale
    cx = sx + sw / 2

    size = 128 * scale
    track_thin = 12 * scale
    track_bold = 7 * scale
    gap = 70 * scale
    parts, widths, total, asc, desc, f_thin, f_bold = wordmark_parts(
        draw, size, size, track_thin, track_bold, gap
    )
    tag_f = font(40 * scale, 430)
    site_f = font(26 * scale, 450)
    site = "thataibloke.com"
    tag_track = 5 * scale
    site_track = 4 * scale
    bar_w = int(min(total * 0.38, 400 * scale))
    bar_h = max(int(6 * scale), 8)
    gap_bar = int(22 * scale)
    gap_tag = int(18 * scale)
    gap_site = int(8 * scale)

    mark_h = asc + desc
    tag_h = sum(tag_f.getmetrics())
    site_h = sum(site_f.getmetrics())
    stack_h = mark_h + gap_bar + bar_h + gap_tag + tag_h + gap_site + site_h
    # keep a generous inset inside the safe area
    top = sy + (sh - stack_h) / 2

    # safety: confirm stack sits inside safe + padding
    pad = 36 * scale
    assert top >= sy + pad, f"top overflow {top} vs {sy+pad}"
    assert top + stack_h <= sy + sh - pad, f"bottom overflow"

    draw_wordmark(draw, cx, top, parts, widths, gap, mark_colors, asc)
    bar_y = int(top + mark_h + gap_bar)
    gradient_bar(
        rgba,
        int(cx - bar_w / 2),
        bar_y,
        bar_w,
        bar_h,
        [ACCENT, PINK, VIOLET, BLUE],
    )
    # tagline
    tag_y = bar_y + bar_h + gap_tag
    tw = text_width(draw, tag, tag_f, tag_track)
    draw_tracked(draw, (cx - tw / 2, tag_y), tag, tag_f, tag_color, tag_track)
    site_y = tag_y + tag_h + gap_site
    sw_ = text_width(draw, site, site_f, site_track)
    draw_tracked(draw, (cx - sw_ / 2, site_y), site, site_f, site_color, site_track)

    # Downscale
    out = rgba.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    return out


def safe_crop(im):
    return im.crop((SAFE_X, SAFE_Y, SAFE_X + SAFE_W, SAFE_Y + SAFE_H))


def main():
    light = compose("light")
    dark = compose("dark")
    files = {
        "banner-a-light-2560x1440.png": light,
        "banner-a-light-safe-1546x423.png": safe_crop(light),
        "banner-b-dark-2560x1440.png": dark,
        "banner-b-dark-safe-1546x423.png": safe_crop(dark),
    }
    for name, im in files.items():
        path = OUT / name
        im.save(path, "PNG", optimize=True)
        print(f"wrote {path} {im.size}")


if __name__ == "__main__":
    main()

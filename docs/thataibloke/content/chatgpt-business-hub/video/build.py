#!/usr/bin/env python3
"""Build a DRAFT 60s vertical Business Hub video. Do not post."""
from __future__ import annotations

import json
import math
import os
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/workspace/thataibloke/content/chatgpt-business-hub")
VID = ROOT / "video"
ASSETS = VID / "assets"
PLATES = VID / "plates"
IMGS = ROOT / "images"
W, H = 1080, 1920
FPS = 30
DURATION = 60.0  # target
LOWER_THIRD = int(H / 3)  # 640
SAFE_BOTTOM = H - LOWER_THIRD  # 1280 — keep below this mostly clear

# Site colours
INK = (13, 13, 20, 255)
BG = (251, 250, 247, 255)
MUTED = (86, 86, 102, 255)
LINE = (231, 228, 221, 255)
ACCENT = (255, 90, 31, 255)
ACCENT2 = (226, 72, 15, 255)
PINK = (255, 61, 139, 255)
VIOLET = (123, 92, 255, 255)
BLUE = (47, 123, 255, 255)
LIME = (198, 255, 61, 255)
DARK = (11, 11, 18, 255)
DARK2 = (21, 21, 31, 255)
CREAM = BG
WHITE = (255, 255, 255, 255)
GRAD = [(255, 138, 31), (255, 61, 139), (123, 92, 255), (47, 123, 255)]

INTER = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"
INTER_ITALIC = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-Italic-VariableFont_opsz,wght.ttf"
TIGHT = "/usr/share/fonts/truetype/sand-box/google/Inter Tight/InterTight-VariableFont_wght.ttf"
AVATAR = ASSETS / "avatar.png"


def font(path, size, weight=400, optical=None):
    f = ImageFont.truetype(path, size)
    axes = []
    try:
        info = f.get_variation_axes()
        names = [a["name"].decode() if isinstance(a["name"], bytes) else a["name"] for a in info]
        if "Optical size" in names:
            axes.append(float(optical if optical is not None else min(32, max(14, size * 0.35))))
        if "Weight" in names:
            axes.append(float(weight))
        if axes:
            f.set_variation_by_axes(axes)
    except Exception:
        pass
    return f


def text_size(draw, text, fnt):
    b = draw.textbbox((0, 0), text, font=fnt)
    return b[2] - b[0], b[3] - b[1]


def wrap_text(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        tw, _ = text_size(draw, trial, fnt)
        if tw <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=255)
    return m


def paste_rounded(base, img, xy, radius=36, shadow=True):
    img = img.convert("RGBA")
    mask = rounded_mask(img.size, radius)
    img.putalpha(mask)
    if shadow:
        sh = Image.new("RGBA", (img.size[0] + 80, img.size[1] + 80), (0, 0, 0, 0))
        sd = Image.new("RGBA", img.size, (13, 13, 20, 80))
        sd.putalpha(mask.point(lambda p: int(p * 0.45)))
        sh.paste(sd, (20, 28), sd)
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        base.alpha_composite(sh, (xy[0] - 20, xy[1] - 28))
    base.alpha_composite(img, xy)


def logo_row(draw_img, xy, scale=1.0, light=False):
    """Draw avatar + That AI Bloke. Returns width used."""
    x, y = xy
    av = Image.open(AVATAR).convert("RGBA")
    side = int(72 * scale)
    av = av.resize((side, side), Image.Resampling.LANCZOS)
    # circular
    m = Image.new("L", (side, side), 0)
    ImageDraw.Draw(m).ellipse((0, 0, side, side), fill=255)
    av.putalpha(m)
    draw_img.alpha_composite(av, (x, y))
    d = ImageDraw.Draw(draw_img)
    fnt = font(INTER, int(44 * scale), 800)
    ink = WHITE if light else INK
    acc = ACCENT
    text_y = y + int((side - int(44 * scale)) / 2) - 4
    d.text((x + side + int(14 * scale), text_y), "That AI ", font=fnt, fill=ink)
    w1, _ = text_size(d, "That AI ", fnt)
    d.text((x + side + int(14 * scale) + w1, text_y), "Bloke", font=fnt, fill=acc)
    w2, _ = text_size(d, "Bloke", fnt)
    return side + int(14 * scale) + w1 + w2


def vertical_gradient(size, colors, angle=120):
    """Simple left-to-right-ish multi-stop gradient, then rotate feel via mapping."""
    w, h = size
    img = Image.new("RGBA", size, DARK)
    px = img.load()
    # 120deg-ish: mix x and y
    for y in range(h):
        for x in range(0, w, 2):  # slight skip then copy for speed
            t = (x / w) * 0.7 + (y / h) * 0.3
            t = min(1.0, max(0.0, t))
            segs = len(colors) - 1
            f = t * segs
            i = min(segs - 1, int(f))
            u = f - i
            c1, c2 = colors[i], colors[i + 1]
            r = int(c1[0] + (c2[0] - c1[0]) * u)
            g = int(c1[1] + (c2[1] - c1[1]) * u)
            b = int(c1[2] + (c2[2] - c1[2]) * u)
            px[x, y] = (r, g, b, 255)
            if x + 1 < w:
                px[x + 1, y] = (r, g, b, 255)
    return img


def cream_bg():
    img = Image.new("RGBA", (W, H), BG)
    # faint warm gradient wash top
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for i, col in enumerate([(255, 138, 31, 28), (255, 61, 139, 18), (123, 92, 255, 16)]):
        d.ellipse((200 + i * 220, -200 + i * 40, 900 + i * 180, 500 + i * 60), fill=col)
    overlay = overlay.filter(ImageFilter.GaussianBlur(80))
    img.alpha_composite(overlay)
    return img


def dark_bg():
    img = Image.new("RGBA", (W, H), DARK)
    # soft gradient glow
    glow = vertical_gradient((W, int(H * 0.55)), GRAD)
    glow = glow.filter(ImageFilter.GaussianBlur(2))
    # fade it down
    fade = Image.new("L", glow.size, 0)
    fd = ImageDraw.Draw(fade)
    for y in range(glow.size[1]):
        a = int(180 * (1 - y / glow.size[1]) ** 1.15)
        fd.line((0, y, W, y), fill=a)
    glow.putalpha(fade)
    img.alpha_composite(glow, (0, 0))
    # dim so text stays readable
    dim = Image.new("RGBA", (W, H), (11, 11, 18, 70))
    img.alpha_composite(dim)
    return img


def fit_cover_top(im, tw, th):
    im = im.convert("RGBA")
    scale = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    # top-center crop
    left = max(0, (nw - tw) // 2)
    im = im.crop((left, 0, left + tw, th))
    return im


def phone_plate(screenshot, kicker, headline=None, dark=False):
    img = dark_bg() if dark else cream_bg()
    d = ImageDraw.Draw(img)
    logo_row(img, (64, 110), scale=1.0, light=dark)
    # kicker
    kf = font(INTER, 28, 700)
    kcol = (255, 179, 143, 255) if dark else ACCENT2
    d.text((64, 210), kicker.upper(), font=kf, fill=kcol)
    # optional small headline above the phone, kept short
    top = 260
    if headline:
        hf = font(TIGHT, 56, 800)
        lines = wrap_text(d, headline, hf, W - 128)
        y = 250
        hcol = WHITE if dark else INK
        for line in lines[:2]:
            d.text((64, y), line, font=hf, fill=hcol)
            y += 66
        top = y + 20
    # Phone sits in the upper area; leave a clear caption band
    # (y ~1080-1260) above the lower third (1280-1920).
    CAPTION_TOP = 1080
    fw, fh = 920, max(640, CAPTION_TOP - top - 24)
    fx = (W - fw) // 2
    fy = top
    shot = fit_cover_top(screenshot, fw, fh)
    bezel = 10
    frame = Image.new("RGBA", (fw + bezel * 2, fh + bezel * 2), WHITE if not dark else (30, 30, 40, 255))
    paste_rounded(img, frame, (fx - bezel, fy - bezel), radius=44, shadow=True)
    paste_rounded(img, shot, (fx, fy), radius=36, shadow=False)
    # solid clean caption band + lower third
    band = DARK if dark else BG
    d.rectangle((0, CAPTION_TOP, W, H), fill=band)
    return img


def title_card(kicker, lines, sub=None, dark=True, accent_last=False):
    img = dark_bg() if dark else cream_bg()
    logo_row(img, (64, 120), scale=1.05, light=dark)
    d = ImageDraw.Draw(img)
    kf = font(INTER, 30, 700)
    kcol = (255, 179, 143, 255) if dark else ACCENT2
    d.text((64, 250), kicker.upper(), font=kf, fill=kcol)
    # big type in upper two-thirds
    hf = font(TIGHT, 92, 850)
    y = 320
    hcol = WHITE if dark else INK
    max_w = W - 128
    drawn = []
    for i, line in enumerate(lines):
        wrapped = wrap_text(d, line, hf, max_w) if " " in line and text_size(d, line, hf)[0] > max_w else [line]
        drawn.extend(wrapped)
    # if too many lines, shrink
    size = 92
    while len(drawn) > 5 and size > 64:
        size -= 4
        hf = font(TIGHT, size, 850)
        drawn = []
        for line in lines:
            drawn.extend(wrap_text(d, line, hf, max_w))
    for i, line in enumerate(drawn):
        col = ACCENT if (accent_last and i == len(drawn) - 1) else hcol
        d.text((64, y), line, font=hf, fill=col)
        y += int(size * 1.12)
    if sub:
        sf = font(INTER, 40, 500)
        y += 24
        for sl in wrap_text(d, sub, sf, max_w):
            d.text((64, y), sl, font=sf, fill=(185, 184, 200, 255) if dark else MUTED)
            y += 52
    # accent bar
    bar = Image.new("RGBA", (320, 10), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    for x in range(320):
        t = x / 319
        segs = len(GRAD) - 1
        f = t * segs
        i = min(segs - 1, int(f))
        u = f - i
        c1, c2 = GRAD[i], GRAD[i + 1]
        col = (
            int(c1[0] + (c2[0] - c1[0]) * u),
            int(c1[1] + (c2[1] - c1[1]) * u),
            int(c1[2] + (c2[2] - c1[2]) * u),
            255,
        )
        bd.line((x, 0, x, 9), fill=col)
    img.alpha_composite(bar, (64, min(y + 28, SAFE_BOTTOM - 40)))
    # solid clear lower third
    d.rectangle((0, SAFE_BOTTOM, W, H), fill=DARK if dark else BG)
    return img


def end_card():
    img = dark_bg()
    d = ImageDraw.Draw(img)
    # center content in the upper 2/3 so end card URL is well above platform UI
    logo_row(img, (64, 140), scale=1.15, light=True)
    kf = font(INTER, 30, 700)
    d.text((64, 290), "I'VE CLAIMED MINE", font=kf, fill=(255, 179, 143, 255))
    hf = font(TIGHT, 88, 850)
    y = 360
    for line in ["The guide is at", "thataibloke.com"]:
        col = ACCENT if "thataibloke" in line else WHITE
        d.text((64, y), line, font=hf, fill=col)
        y += 102
    sf = font(INTER, 40, 500)
    y += 20
    d.text((64, y), "Free 15-minute check for tradies", font=sf, fill=(185, 184, 200, 255))
    y += 56
    d.text((64, y), "thataibloke.com/tradies", font=font(INTER, 36, 650), fill=WHITE)
    # gradient bar
    bar = Image.new("RGBA", (420, 10), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    for x in range(420):
        t = x / 419
        segs = len(GRAD) - 1
        f = t * segs
        i = min(segs - 1, int(f))
        u = f - i
        c1, c2 = GRAD[i], GRAD[i + 1]
        col = (
            int(c1[0] + (c2[0] - c1[0]) * u),
            int(c1[1] + (c2[1] - c1[1]) * u),
            int(c1[2] + (c2[2] - c1[2]) * u),
            255,
        )
        bd.line((x, 0, x, 9), fill=col)
    img.alpha_composite(bar, (64, y + 48))
    d.rectangle((0, SAFE_BOTTOM, W, H), fill=DARK)
    return img


def thumbnail():
    img = dark_bg()
    d = ImageDraw.Draw(img)
    logo_row(img, (64, 160), scale=1.2, light=True)
    kf = font(INTER, 32, 700)
    d.text((64, 320), "NEW GUIDE", font=kf, fill=(255, 179, 143, 255))
    hf = font(TIGHT, 96, 850)
    y = 390
    for line in ["ChatGPT just", "opened business", "profiles"]:
        d.text((64, y), line, font=hf, fill=WHITE)
        y += 112
    sf = font(INTER, 42, 550)
    d.text((64, y + 20), "What Aussie tradies need to know", font=sf, fill=(185, 184, 200, 255))
    d.text((64, y + 90), "thataibloke.com", font=font(TIGHT, 56, 800), fill=ACCENT)
    return img


def crop_full(y_css, height_css=932, pad_top=40):
    full = Image.open(ASSETS / "blog-full.png")
    scale = 3  # deviceScaleFactor
    top = max(0, int((y_css - pad_top) * scale))
    h = int(height_css * scale)
    return full.crop((0, top, full.width, min(full.height, top + h)))


def ass_time(t):
    if t < 0:
        t = 0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_captions():
    """Phrase-level captions from STT word timings, matching the spoken script."""
    # (start, end, text with optional \\N)
    cues = [
        (0.00, 3.60, "ChatGPT just let businesses\\Nclaim a profile"),
        (3.68, 5.56, "like Google has for years"),
        (5.84, 7.68, "It launched on the tenth of November"),
        (8.16, 10.72, "You can claim your business,\\Nfix your details"),
        (10.76, 13.44, "and see how often ChatGPT mentions you"),
        (14.00, 18.68, "OpenAI says 1.2 billion\\Npeople use it every week"),
        (19.12, 20.96, "Here's the honest bit for Aussies"),
        (21.12, 25.04, "If you run an online business,\\Nyou might be able to claim it now"),
        (25.36, 29.76, "Local shops and restaurants can only\\Nclaim existing US listings for now"),
        (29.84, 33.36, "And claiming does not guarantee\\Nyou'll get recommended more"),
        (33.44, 34.88, "So don't wait around"),
        (35.20, 38.64, "Ask ChatGPT what it already\\Nsays about your business"),
        (38.88, 41.20, "Fix your website and your Google profile"),
        (41.28, 43.76, "Get your services and suburbs clear"),
        (43.92, 46.24, "That's the useful work\\Nyou can do this week"),
        (46.32, 48.80, "even if you can't claim\\Na local listing yet"),
        (48.84, 50.88, "I've already claimed my own profile"),
        (50.96, 53.40, "The guide's at that AI bloke dot com"),
        (53.52, 56.32, "and there's a free fifteen-minute\\Ncheck if you want a hand"),
    ]
    # small pad for readability, no overlap
    padded = []
    for i, (s, e, t) in enumerate(cues):
        s2 = max(0, s - 0.04)
        e2 = e + 0.18
        if i + 1 < len(cues):
            e2 = min(e2, cues[i + 1][0] - 0.04)
        if e2 <= s2:
            e2 = e
        padded.append((s2, e2, t))
    return padded


def write_ass(cues, path):
    # Alignment 8 = top-center of the box, but we use 2 (bottom-center)
    # MarginV from bottom: 680 places the caption just above the lower third (640).
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Inter,64,&H00FFFFFF,&H000000FF,&H00140D0D,&H90000000,-1,0,0,0,100,100,0,0,1,5,3,2,70,70,680,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for s, e, t in cues:
        lines.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Default,,0,0,0,,{t}\n")
    path.write_text("".join(lines))


def main():
    PLATES.mkdir(parents=True, exist_ok=True)

    # Source images
    blog_hero = Image.open(ASSETS / "blog-hero.png")
    # Skip the sticky nav so the full post title fits in the shorter phone frame.
    blog_hero = blog_hero.crop((0, 720, blog_hero.width, blog_hero.height))
    blog_aus = crop_full(1590, pad_top=20)  # What's available in Australia
    blog_todo = crop_full(5932, pad_top=16)
    blog_claimed = crop_full(2597, pad_top=10)  # How I claimed (no sticky overlap)
    verify = Image.open(IMGS / "chatgpt-verify-domain.png")
    created = Image.open(IMGS / "chatgpt-created-that-ai-bloke.png")
    # Crop created shot to emphasise the success, not the $500 ad upsell
    cw, ch = created.size
    created_top = created.crop((0, 0, cw, int(ch * 0.62)))

    plates = {}
    plates["hook"] = title_card(
        "That AI Bloke",
        ["ChatGPT just opened", "business profiles"],
        sub="Like Google has for years — but it is not a magic ranking boost.",
        dark=True,
    )
    plates["hero"] = phone_plate(blog_hero, "New guide on the site", None, dark=False)
    plates["billion"] = title_card(
        "OpenAI says",
        ["1.2 billion", "people use it", "every week"],
        sub="That's a lot of people asking who's a good tradie near me.",
        dark=True,
        accent_last=False,
    )
    plates["australia"] = phone_plate(blog_aus, "The honest bit for Aussies", None, dark=False)
    plates["verify"] = phone_plate(verify, "I claimed That AI Bloke", None, dark=False)
    plates["ranking"] = title_card(
        "Keep this in mind",
        ["Claiming ≠", "automatic", "ranking"],
        sub="It does not guarantee you'll get recommended more.",
        dark=True,
    )
    plates["todo"] = phone_plate(blog_todo, "Useful work you can do this week", None, dark=False)
    plates["claimed"] = phone_plate(blog_claimed, "How I claimed it on my phone", None, dark=False)
    plates["created"] = phone_plate(created_top, "I've already claimed mine", None, dark=False)
    plates["end"] = end_card()

    for name, im in plates.items():
        p = PLATES / f"{name}.png"
        im.convert("RGB").save(p, "PNG", optimize=True)
        print("wrote", p, im.size)

    thumb = thumbnail()
    thumb_path = VID / "thumbnail.png"
    thumb.convert("RGB").save(thumb_path, "PNG", optimize=True)
    print("wrote", thumb_path)

    cues = build_captions()
    ass_path = VID / "captions.ass"
    write_ass(cues, ass_path)
    print("wrote", ass_path, "cues", len(cues))

    # Scene timeline (start, end, plate). Last holds to 60s.
    scenes = [
        (0.00, 5.80, "hook"),
        (5.80, 13.80, "hero"),
        (13.80, 19.00, "billion"),
        (19.00, 25.20, "australia"),
        (25.20, 29.80, "verify"),
        (29.80, 33.40, "ranking"),
        (33.40, 43.80, "todo"),
        (43.80, 48.84, "claimed"),
        (48.84, 53.40, "created"),
        (53.40, 60.00, "end"),
    ]

    concat = VID / "concat.txt"
    with concat.open("w") as f:
        for i, (s, e, name) in enumerate(scenes):
            f.write(f"file '{PLATES / (name + '.png')}'\n")
            f.write(f"duration {e - s:.3f}\n")
        # concat demuxer requires the last file repeated
        f.write(f"file '{PLATES / (scenes[-1][2] + '.png')}'\n")

    vo = VID / "vo-pj.mp3"
    vo_pad = VID / "vo-pad.wav"
    # pad / trim audio to exactly 60s, mild loudness normalise
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(vo),
            "-af", "apad=pad_dur=8,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:60,asetpts=PTS-STARTPTS",
            "-ar", "44100", "-ac", "2",
            str(vo_pad),
        ]
    )

    raw = VID / "video-raw.mp4"
    out = VID / "business-hub-draft.mp4"
    # stills -> 1080x1920 30fps, burn captions, mux audio
    fontsdir = "/usr/share/fonts/truetype/sand-box/google/Inter"
    vf = f"fps={FPS},format=yuv420p,ass={ass_path}:fontsdir={fontsdir},fade=t=in:st=0:d=0.3,fade=t=out:st=59.5:d=0.5"
    subprocess.check_call(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat),
            "-i", str(vo_pad),
            "-vf", vf,
            "-t", "60",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            str(out),
        ]
    )
    print("wrote", out)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build That AI Bloke AI-agent series Part 3 v2 (1080x1920). Do not post."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
VIDEO_DUR = 57.00
NFRAMES = int(round(VIDEO_DUR * FPS))
END = 48.04

ROOT = Path("/workspace/social-butterfly/series/ai-agents/part3")
BUILD = Path("/tmp/p3v2/build")
QA = BUILD / "qa"
FONTS = Path("/tmp/p3v2/fonts")
VOICE = ROOT / "part3-v1-voice.mp3"
WORDS = ROOT / "part3-v1-words.json"
FRAMES = Path("/tmp/p3v2/capture/frames")
HERO = Path("/tmp/p3v2/capture/still_hero_empty.jpg")
FORM = Path("/tmp/p3v2/capture/still_form.jpg")
COUNTS_ONLY = Path("/tmp/p3v2/capture/still_counts_only.png")

BG = (11, 13, 18)
ACCENT = (245, 193, 92)
WHITE = (255, 255, 255)
CREAM = (251, 250, 246)
PILL_BG = (11, 13, 18, 236)  # ~92.5% opaque

FONT_XB = str(FONTS / "MontserratAlternates-ExtraBold.ttf")
FONT_B = str(FONTS / "MontserratAlternates-Bold.ttf")

# Badge on the dark canvas. Device card. Captions only below the card.
BADGE_CY = 92
CARD = (60, 155, 960, 1260)  # x, y, w, h  -> bottom 1415
CAP_CY = 1620

# X card in still_counts_only.png (1000x768), with a little padding
X_BOX = (6, 2, 492, 248)


def font(path, size):
    return ImageFont.truetype(path, size)


def ff(*args, check=True):
    cmd = ["ffmpeg", "-hide_banner", "-y", *args]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({r.returncode}): {r.stderr[-2000:]}")
    return r


def probe_dur(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def fade(t, t0, t1, attack=0.18, release=0.18):
    if t < t0 or t >= t1:
        return 0.0
    a = 1.0
    if attack and t < t0 + attack:
        a = ease_out((t - t0) / attack)
    if release and t > t1 - release:
        a = min(a, ease_out((t1 - t) / release))
    return a


def pop_scale(t, t0, dur=0.32):
    if t < t0:
        return 0.7
    p = clamp((t - t0) / dur)
    c1, c3 = 1.70158, 2.70158
    back = 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2
    return 0.72 + 0.28 * back


def load_words():
    data = json.loads(WORDS.read_text())
    words = data.get("words") if isinstance(data, dict) else data
    out = []
    for w in words:
        text, start, end = w.get("text") or w.get("word"), w.get("start"), w.get("end")
        if text is None or start is None or end is None:
            continue
        out.append({"text": str(text), "start": float(start), "end": float(end)})
    return out


PHRASES = [
    (0.00, 1.74, ["I'm", "seeing", "if", "AI", "agents"]),
    (1.74, 3.22, ["can", "build", "me", "a", "side", "income."]),
    (3.60, 5.54, ["So", "I", "gave", "one", "a", "real", "job."]),
    (5.90, 7.96, ["Build", "something", "people", "actually", "want."]),
    (8.52, 9.84, ["I", "asked", "it", "what", "we", "could", "build"]),
    (9.84, 11.34, ["to", "bring", "people", "to", "my", "website."]),
    (11.90, 13.88, ["It", "came", "back", "with", "a", "free", "tool."]),
    (14.04, 16.04, ["Paste", "in", "your", "caption", "and", "it", "shows", "if"]),
    (16.04, 16.92, ["it'll", "get", "cut", "off", "on"]),
    (16.92, 18.36, ["X,", "Instagram,"]),
    (18.36, 20.02, ["TikTok,", "Facebook", "or", "LinkedIn."]),
    (20.64, 22.30, ["I", "didn't", "write", "a", "line", "of", "code."]),
    (22.60, 25.32, ["It", "built", "it,", "tested", "it,", "and", "put", "it", "on", "my", "site."]),
    (25.70, 27.16, ["It's", "called", "Caption", "Kitchen."]),
    (27.16, 29.34, ["It's", "free,", "and", "that's", "the", "point."]),
    (29.74, 31.62, ["Free", "tools", "bring", "people", "to", "the", "site,"]),
    (31.94, 34.88, ["and", "people", "on", "the", "site", "are", "how", "this", "turns", "into", "money", "later."]),
    (35.40, 36.50, ["Made", "a", "cent", "yet", "?"]),  # on-screen spacing: rendered specially
    (37.00, 40.80, ["Nope."]),
    (37.66, 40.56, ["But", "it's", "one", "more", "thing", "working", "for", "me", "while", "I'm", "not."]),
    (41.06, 42.08, ["Here's", "the", "catch", "though."]),
    (42.46, 45.26, ["To", "do", "all", "that,", "it", "needed", "access", "to", "my", "site."]),
    (45.74, 47.46, ["And", "that's", "where", "it", "gets", "a", "bit", "scary."]),
]


def text_size(f, text):
    b = f.getbbox(text)
    return b[2] - b[0], b[3] - b[1]


# ---- source frames (15 fps jpeg sequence) ----
_frame_cache: dict[int, Image.Image] = {}


def src_frame(t: float) -> Image.Image:
    idx = int(round(max(0.0, t) * 15))
    idx = min(idx, 369)
    if idx in _frame_cache:
        return _frame_cache[idx]
    path = FRAMES / f"f{idx:05d}.jpg"
    im = Image.open(path).convert("RGB")
    # Keep a small LRU
    if len(_frame_cache) > 80:
        _frame_cache.pop(next(iter(_frame_cache)))
    _frame_cache[idx] = im
    return im


def fit_width_crop_y(page: Image.Image, inner_w: int, inner_h: int, y0: float) -> Image.Image:
    """Scale page to inner_w (never crop left/right), then crop vertically from y0 (page pixels)."""
    scale = inner_w / page.width
    nw, nh = inner_w, max(inner_h, int(round(page.height * scale)))
    resized = page.resize((nw, nh), Image.Resampling.LANCZOS)
    top = int(round(y0 * scale))
    top = max(0, min(max(0, nh - inner_h), top))
    return resized.crop((0, top, inner_w, top + inner_h))


def hero_banner(page: Image.Image, inner_w: int, inner_h: int, y_shift: float = 0) -> Image.Image:
    """Crop only the Caption Kitchen hero band (no form chrome) and centre it on dark."""
    banner = page.crop((0, 0, page.width, 704))
    scale = inner_w / banner.width
    nw = inner_w
    nh = int(round(banner.height * scale))
    banner = banner.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (inner_w, inner_h), BG)
    y = int((inner_h - nh) / 2 + y_shift)
    y = max(0, min(inner_h - nh, y))
    canvas.paste(banner, (0, y))
    return canvas


def fit_contain(page: Image.Image, inner_w: int, inner_h: int, crop=None, bg=CREAM) -> Image.Image:
    """Fit a page region inside the card with no side or bottom clipping."""
    if crop is not None:
        page = page.crop(crop)
    scale = min(inner_w / page.width, inner_h / page.height)
    nw, nh = int(round(page.width * scale)), int(round(page.height * scale))
    page = page.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (inner_w, inner_h), bg)
    canvas.paste(page, ((inner_w - nw) // 2, (inner_h - nh) // 2))
    return canvas


def counts_hero(inner_w: int, inner_h: int, t: float, t0: float, highlight: bool = True) -> Image.Image:
    src = Image.open(COUNTS_ONLY).convert("RGB")
    pad = 40
    avail_w, avail_h = inner_w - pad * 2, inner_h - pad * 2
    z = 1.0 + 0.08 * clamp((t - t0) / 8.0)
    scale = min(avail_w / src.width, avail_h / src.height) * z
    # never crop the five cards; if zoom would overflow, cap it
    scale = min(scale, avail_w / src.width, avail_h / src.height)
    nw, nh = int(round(src.width * scale)), int(round(src.height * scale))
    src_z = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (inner_w, inner_h), CREAM)
    x = (inner_w - nw) // 2
    y = (inner_h - nh) // 2
    canvas.paste(src_z, (x, y))
    if highlight:
        # map X_BOX into placed coordinates
        sx1, sy1, sx2, sy2 = X_BOX
        rr = (
            int(x + sx1 * scale) - 6,
            int(y + sy1 * scale) - 6,
            int(x + sx2 * scale) + 6,
            int(y + sy2 * scale) + 6,
        )
        overlay = Image.new("RGBA", (inner_w, inner_h), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)
        # soft gold glow
        for i, a in ((18, 40), (10, 70), (4, 140)):
            d.rounded_rectangle(
                (rr[0] - i, rr[1] - i, rr[2] + i, rr[3] + i),
                radius=36 + i,
                outline=ACCENT + (a,),
                width=4,
            )
        d.rounded_rectangle(rr, radius=32, outline=ACCENT + (230,), width=6)
        canvas = canvas.convert("RGBA")
        canvas.alpha_composite(overlay)
        canvas = canvas.convert("RGB")
    return canvas


def rounded_paste(base: Image.Image, content: Image.Image, box, radius=36):
    x, y, w, h = box
    content = content.convert("RGBA")
    if content.size != (w, h):
        content = content.resize((w, h), Image.Resampling.LANCZOS)
    # drop shadow
    shadow = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((12, 16, w + 12, h + 18), radius=radius, fill=(0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(8))
    base.alpha_composite(shadow, (x - 12, y - 10))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    card = Image.new("RGBA", (w, h), (16, 18, 24, 255))
    card.paste(content, (0, 0))
    card.putalpha(mask)
    base.alpha_composite(card, (x, y))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius=radius, outline=ACCENT + (90,), width=3)
    # thin inner line
    d.rounded_rectangle((x + 3, y + 3, x + w - 4, y + h - 4), radius=max(8, radius - 3), outline=(255, 255, 255, 28), width=1)


def make_badge(text="PART 3 OF 5", pad_x=22, pad_y=10, size=28):
    f = font(FONT_XB, size)
    tw, th = text_size(f, text)
    img = Image.new("RGBA", (tw + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=20, fill=(11, 13, 18, 230), outline=ACCENT + (230,), width=3)
    d.text((img.width // 2, img.height // 2 - 1), text, font=f, fill=ACCENT, anchor="mm")
    return img


def paste_center(base, overlay, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        nw, nh = max(1, int(overlay.width * scale)), max(1, int(overlay.height * scale))
        overlay = overlay.resize((nw, nh), Image.Resampling.LANCZOS)
    if alpha < 1.0:
        o = overlay.copy()
        a = o.split()[-1].point(lambda p: int(p * alpha))
        o.putalpha(a)
        overlay = o
    x, y = int(cx - overlay.width / 2), int(cy - overlay.height / 2)
    base.alpha_composite(overlay, (x, y))


def caption_pill(tokens, size=54, pad_x=34, pad_y=20, max_w=960, gold_border=False):
    """One opaque rounded pill with wrapped, word-highlighted caption text."""
    f = font(FONT_XB, size)
    gap = 14
    # wrap
    lines, cur, cur_w = [], [], 0
    for tok, ishi in tokens:
        tw = text_size(f, tok)[0]
        add = tw + (gap if cur else 0)
        if cur and cur_w + add > max_w - pad_x * 2:
            lines.append(cur)
            cur = [(tok, ishi, tw)]
            cur_w = tw
        else:
            cur.append((tok, ishi, tw))
            cur_w += add
    if cur:
        lines.append(cur)
    if not lines:
        return None
    line_h = size + 16
    content_w = max(sum(tw for _, _, tw in ln) + gap * (len(ln) - 1) for ln in lines)
    content_h = line_h * len(lines)
    pw, ph = content_w + pad_x * 2, content_h + pad_y * 2
    img = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = PILL_BG
    outline = ACCENT + (220,) if gold_border else (255, 255, 255, 35)
    width = 3 if gold_border else 2
    d.rounded_rectangle((1, 1, pw - 2, ph - 2), radius=28, fill=fill, outline=outline, width=width)
    y = pad_y + line_h // 2
    for line in lines:
        total_w = sum(tw for _, _, tw in line) + gap * (len(line) - 1)
        x = (pw - total_w) // 2
        for tok, ishi, tw in line:
            col = ACCENT if ishi else WHITE
            d.text((x + tw // 2, y), tok, font=f, fill=col, anchor="mm")
            x += tw + gap
        y += line_h
    return img


def active_phrase(t, words_index):
    # Special: from 37.00 show only "Nope." (punch), not the following sentence
    if 37.00 <= t < 41.06:
        return (37.00, 40.80, ["Nope."], True)
    if 35.40 <= t < 37.00:
        return (35.40, 36.50, ["Made", "a", "cent", "yet", "?"], False)
    active = None
    for s, e, toks in PHRASES:
        if s >= 35.40:  # handled above
            continue
        if s - 0.02 <= t <= e + 0.12:
            active = (s, e, toks, False)
            break
    return active


def caption_tokens(t, phrase, words_index):
    s, e, toks, punch = phrase
    if toks == ["Made", "a", "cent", "yet", "?"]:
        # On-screen approved wording with space before ?
        display = ["Made", "a", "cent", "yet", "?"]
        # highlight last word once spoken
        hi = 0
        # map to spoken "Has it made a cent yet?"
        if t >= 36.18:
            hi = 4
        elif t >= 36.06:
            hi = 3
        elif t >= 35.86:
            hi = 2
        elif t >= 35.68:
            hi = 1
        return [(tok, i == hi) for i, tok in enumerate(display)], punch
    chunk = []
    for j, w in enumerate(words_index):
        if w["text"] == toks[0] and abs(w["start"] - s) <= 0.35:
            cand = words_index[j:j + len(toks)]
            if len(cand) == len(toks) and [c["text"] for c in cand] == list(toks):
                chunk = cand
                break
    if not chunk:
        starts = [j for j, w in enumerate(words_index) if w["start"] >= s - 0.08]
        if starts:
            chunk = words_index[starts[0]:starts[0] + len(toks)]
    hi = 0
    for j, w in enumerate(chunk):
        if t >= w["start"] - 0.02:
            hi = j
    tokens = []
    for j, w in enumerate(chunk or [{"text": t_} for t_ in toks]):
        txt = w["text"] if isinstance(w, dict) and "text" in w else toks[j]
        tokens.append((txt, j == hi))
    if not tokens:
        tokens = [(tok, False) for tok in toks]
    return tokens, punch


BADGE = None


def init_assets():
    global BADGE
    BADGE = make_badge()


def scene_page(t: float) -> tuple[Image.Image | None, bool]:
    """Return (page content for the card, highlight_x). None means no card (end card / punch dark)."""
    cx, cy, cw, ch = CARD
    inner = (cw, ch)
    # End card: no page
    if t >= END - 0.08:
        return None, False
    # Punchline: keep a dim counts card so "Nope" sits on dark canvas below, not on UI
    if 35.40 <= t < END:
        img = counts_hero(*inner, t, 35.40, highlight=True)
        return img, True
    if 29.74 <= t < 35.40:
        img = counts_hero(*inner, t, 29.74, highlight=True)
        return img, True
    if 25.70 <= t < 29.74:
        page = Image.open(HERO).convert("RGB")
        shift = 16 * (clamp((t - 25.70) / 4.04) - 0.5)
        return hero_banner(page, *inner, y_shift=shift), False
    if 16.90 <= t < 25.70:
        img = counts_hero(*inner, t, 16.90, highlight=True)
        return img, True
    if 8.52 <= t < 16.90:
        # Live typing: include hook through all five count cards, no clipping
        if t < 14.04:
            src_t = 1.70 + (t - 8.52) * (7.20 - 1.70) / (14.04 - 8.52)
        else:
            src_t = 12.40 + (t - 14.04) * (20.55 - 12.40) / (16.90 - 14.04)
        page = src_frame(src_t)
        return fit_contain(page, *inner, crop=(0, 0, page.width, 1640), bg=CREAM), False
    # 0-8.52 opening: hero title only, no clipped form fields
    page = Image.open(HERO).convert("RGB")
    shift = 24 * (ease_out(t / 8.52) - 0.5)
    return hero_banner(page, *inner, y_shift=shift), False


def compose_frame(t: float, words) -> Image.Image:
    canvas = Image.new("RGBA", (W, H), BG + (255,))
    page, _ = scene_page(t)
    if page is not None:
        # Dim the card during the catch / punch so typography never fights the UI
        if t >= 35.40:
            dim = 0.35 if t < 41.06 else 0.22
            if t >= END - 0.5:
                dim *= fade(t, END - 0.5, END, 0.01, 0.5)  # fade out
                dim = max(0.0, dim)
            page = Image.blend(Image.new("RGB", page.size, BG), page.convert("RGB"), dim if t < END else 0.0)
        rounded_paste(canvas, page, CARD, radius=40)

    # Badge stays on the dark canvas (except we keep it on the end card too)
    if t >= 0.16:
        a = 1.0 if t < END else fade(t, END, VIDEO_DUR + 0.05, 0.12, 0.01)
        if t < END:
            a = fade(t, 0.16, END, 0.2, 0.01) or 1.0
            a = 1.0 if 0.36 <= t < END else a
        paste_center(canvas, BADGE, W // 2, BADGE_CY, 1.0, a if t < END else 1.0)

    # ONE caption layer, always in the reserved dark band under the card
    if t < END:
        phrase = active_phrase(t, words)
        if phrase:
            s, e, toks, punch = phrase
            tokens, punch = caption_tokens(t, phrase, words)
            if punch:
                pill = caption_pill(tokens, size=110, pad_x=48, pad_y=22, max_w=900, gold_border=True)
                a = fade(t, 37.00, 41.06, 0.10, 0.16)
                sc = pop_scale(t, 37.00, 0.34)
                if pill is not None:
                    paste_center(canvas, pill, W // 2, CAP_CY, sc, a)
            else:
                # Don't also show the "working for me" line under Nope — already excluded
                pill = caption_pill(tokens, size=54, pad_x=34, pad_y=18, max_w=960)
                a = fade(t, s - 0.02, e + 0.12, 0.08, 0.10)
                if pill is not None:
                    paste_center(canvas, pill, W // 2, CAP_CY, 1.0, a)

    # End card: fully clean dark, no page
    if t >= END - 0.04:
        a = fade(t, END - 0.04, VIDEO_DUR + 0.05, 0.18, 0.01)
        veil = Image.new("RGBA", (W, H), BG + (int(255 * a),))
        canvas.alpha_composite(veil)
        badge = make_badge("PART 3 OF 5", pad_x=28, pad_y=12, size=30)
        paste_center(canvas, badge, W // 2, 520, pop_scale(t, END - 0.04, 0.32), a)
        if t >= 50.06:
            a2 = fade(t, 50.06, VIDEO_DUR + 0.05, 0.12, 0.01)
            f = font(FONT_XB, 72)
            tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
            d = ImageDraw.Draw(tmp)
            d.text((W // 2, 100), "Follow for", font=f, fill=WHITE, anchor="mm")
            d.text((W // 2, 190), "Part 4", font=f, fill=WHITE, anchor="mm")
            paste_center(canvas, tmp, W // 2, 820, pop_scale(t, 50.06, 0.32), a2)
            handle = font(FONT_B, 44)
            d2 = ImageDraw.Draw(canvas)
            d2.text((W // 2, 1120), "@thataibloke", font=handle, fill=ACCENT, anchor="mm")
        else:
            handle = font(FONT_B, 40)
            d2 = ImageDraw.Draw(canvas)
            d2.text((W // 2, 900), "@thataibloke", font=handle, fill=ACCENT, anchor="mm")
    return canvas.convert("RGB")


def render_picture(words):
    out = BUILD / "picture.mp4"
    cmd_out = [
        "ffmpeg", "-hide_banner", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(out),
    ]
    pout = subprocess.Popen(cmd_out, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for i in range(NFRAMES):
            t = i / FPS
            im = compose_frame(t, words)
            pout.stdin.write(im.tobytes())
            if i % 150 == 0:
                print(f"  frame {i}/{NFRAMES} t={t:.2f}", flush=True)
        pout.stdin.close()
        pout.wait(timeout=180)
    except Exception:
        pout.kill()
        raise
    if pout.returncode != 0:
        err = pout.stderr.read().decode()[-2000:]
        raise RuntimeError("encode failed: " + err)
    print("  picture dur", probe_dur(out), flush=True)
    return out


def build_audio():
    whoosh = BUILD / "whoosh.wav"
    ff(
        "-f", "lavfi",
        "-i", "anoisesrc=d=0.16:c=pink:r=48000,highpass=f=180,lowpass=f=1400,afade=t=in:st=0:d=0.03,afade=t=out:st=0.07:d=0.09,volume=0.09",
        "-c:a", "pcm_s16le", str(whoosh),
    )
    cuts = [8.52, 14.04, 16.90, 25.70, 35.40, 41.06, 48.04]
    inputs = ["-i", str(VOICE)]
    filters = [
        f"[0:a]asetpts=PTS-STARTPTS,apad=whole_dur={VIDEO_DUR:.3f},aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[vce]"
    ]
    mix = ["[vce]"]
    for i, c in enumerate(cuts, start=1):
        inputs += ["-i", str(whoosh)]
        ms = int(round(c * 1000))
        filters.append(f"[{i}:a]adelay={ms}|{ms},volume=0.85,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[w{i}]")
        mix.append(f"[w{i}]")
    n = 1 + len(cuts)
    filters.append(f"{''.join(mix)}amix=inputs={n}:normalize=0:duration=longest,alimiter=limit=0.95,aformat=sample_fmts=fltp[aout]")
    audio = BUILD / "mix.wav"
    ff(*inputs, "-filter_complex", ";".join(filters), "-map", "[aout]", "-t", f"{VIDEO_DUR:.3f}", "-c:a", "pcm_s16le", str(audio))
    return audio


def mux(picture, audio):
    final = ROOT / "part3-v2.mp4"
    ff(
        "-i", str(picture), "-i", str(audio),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
        "-t", f"{VIDEO_DUR:.3f}", "-movflags", "+faststart",
        str(final),
    )
    return final


def encode_x(final):
    out = ROOT / "part3-v2-x.mp4"
    dur = probe_dur(final)
    target_bytes = 7.4 * 1024 * 1024
    audio_bps = 96_000
    video_bps = max(400_000, int((target_bytes * 8) / max(dur, 1) - audio_bps))
    logfile = BUILD / "ffmpeg2pass"
    common = [
        "-i", str(final),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow",
        "-b:v", str(video_bps),
        "-maxrate", str(int(video_bps * 1.15)),
        "-bufsize", str(int(video_bps * 2)),
        "-r", str(FPS),
        "-c:a", "aac", "-b:a", "96k", "-ar", "48000", "-ac", "2",
        "-t", f"{VIDEO_DUR:.3f}",
        "-movflags", "+faststart",
    ]
    print(f"  X 2-pass video_bps={video_bps}", flush=True)
    ff(*common, "-pass", "1", "-passlogfile", str(logfile), "-an", "-f", "mp4", "/dev/null")
    ff(*common, "-pass", "2", "-passlogfile", str(logfile), str(out))
    for p in list(BUILD.glob("ffmpeg2pass*")) + list(Path.cwd().glob("ffmpeg2pass*")) + list(ROOT.glob("ffmpeg2pass*")):
        try:
            p.unlink()
        except OSError:
            pass
    print("  X size", out.stat().st_size, "dur", probe_dur(out), flush=True)
    return out


def contact_sheet(final, n=12):
    out = ROOT / "part3-v2-contact.jpg"
    dur = probe_dur(final)
    times = [dur * (i + 0.5) / n for i in range(n)]
    thumbs = []
    QA.mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(times):
        p = QA / f"cs_{i:02d}.jpg"
        ff("-ss", f"{t:.3f}", "-i", str(final), "-frames:v", "1", "-q:v", "2", str(p))
        thumbs.append(Image.open(p).convert("RGB"))
    cols = 4
    rows = math.ceil(n / 4)
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw + 8, rows * th + 8), (8, 8, 10))
    for i, im in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((tw - 4, th - 4), Image.Resampling.LANCZOS), (4 + c * tw, 4 + r * th))
    sheet.save(out, quality=90)
    return out, times


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    init_assets()
    words = load_words()
    print("words", len(words), "first", words[0], "last", words[-1], flush=True)
    print("== picture ==", flush=True)
    picture = render_picture(words)
    print("== audio ==", flush=True)
    audio = build_audio()
    print("== mux ==", flush=True)
    final = mux(picture, audio)
    print("== contact ==", flush=True)
    sheet, times = contact_sheet(final)
    print("== x encode ==", flush=True)
    encode_x(final)
    d = probe_dur(final)
    print("DONE", final, "dur", d, "sheet", sheet, "times", [round(t, 2) for t in times], flush=True)


if __name__ == "__main__":
    main()

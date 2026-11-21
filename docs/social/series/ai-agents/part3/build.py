#!/usr/bin/env python3
"""Build That AI Bloke AI-agent series Part 3 v1 (1080x1920). Do not post."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
VIDEO_DUR = 57.00
NFRAMES = int(round(VIDEO_DUR * FPS))  # 1710
END = 48.04

ROOT = Path("/workspace/social-butterfly/series/ai-agents/part3")
BUILD = Path("/tmp/p3v1/build")
CLIPS = BUILD / "clips"
QA = BUILD / "qa"
FONTS = Path("/tmp/p3v1/fonts")
VOICE = ROOT / "part3-v1-voice.mp3"
WORDS = ROOT / "part3-v1-words.json"
SCREEN = Path("/tmp/p3v1/capture/kitchen-src.mp4")
STILL_HERO = Path("/tmp/p3v1/capture/still_hero_empty.jpg")
STILL_COUNTS = Path("/tmp/p3v1/capture/still_counts.jpg")
STILL_FORM = Path("/tmp/p3v1/capture/still_form.jpg")

BG = (11, 13, 18)
ACCENT = (245, 193, 92)
WHITE = (255, 255, 255)
MUTED = (200, 204, 212)
DIM = (90, 96, 110)

FONT_XB = str(FONTS / "MontserratAlternates-ExtraBold.ttf")
FONT_B = str(FONTS / "MontserratAlternates-Bold.ttf")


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


def ease_out_back(t):
    t = clamp(t)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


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
    return 0.72 + 0.28 * ease_out_back(p)


def _eq_zoom_vf(dur, zoom0, zoom1, dark, contrast, sat, y_mode="center"):
    z0 = float(zoom0)
    z1 = float(zoom1)
    inc = (z1 - z0) / max(dur * FPS, 1.0)
    if y_mode == "top":
        yexpr = "'min(ih-ih/zoom, max(0, (ih-ih/zoom)*0.08))'"
    else:
        yexpr = "'ih/2-(ih/zoom/2)'"
    return (
        f"scale=1350:2400:flags=lanczos,"
        f"zoompan=z='min({z1:.4f},{z0:.4f}+{inc:.8f}*on)':x='iw/2-(iw/zoom/2)':y={yexpr}:d=1:s={W}x{H}:fps={FPS},"
        f"eq=brightness={dark}:contrast={contrast}:saturation={sat},"
        f"fps={FPS},setsar=1,format=yuv420p"
    )


def render_screen(src, ss, dur, out, zoom0=1.02, zoom1=1.10, dark=-0.04, contrast=1.05, sat=1.0, y_mode="center"):
    out = Path(out)
    if out.exists() and out.stat().st_size > 1000:
        return
    vf = _eq_zoom_vf(dur, zoom0, zoom1, dark, contrast, sat, y_mode)
    nframes = int(round(dur * FPS))
    ff(
        "-ss", f"{ss:.3f}",
        "-t", f"{dur + 0.25:.3f}",
        "-i", str(src),
        "-an", "-vf", vf,
        "-r", str(FPS),
        "-frames:v", str(nframes),
        "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
        "-pix_fmt", "yuv420p",
        str(out),
    )


def render_still(src, dur, out, zoom0=1.00, zoom1=1.08, dark=-0.04, contrast=1.05, sat=1.0, y_mode="center"):
    out = Path(out)
    if out.exists() and out.stat().st_size > 1000:
        return
    vf = _eq_zoom_vf(dur, zoom0, zoom1, dark, contrast, sat, y_mode)
    ff(
        "-loop", "1",
        "-framerate", str(FPS),
        "-t", f"{dur:.3f}",
        "-i", str(src),
        "-an", "-vf", vf,
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
        "-pix_fmt", "yuv420p",
        str(out),
    )


def render_mix_end(src, dur, out):
    out = Path(out)
    if out.exists() and out.stat().st_size > 1000:
        return
    vf = _eq_zoom_vf(dur, 1.04, 1.12, dark=-0.28, contrast=1.05, sat=0.35, y_mode="center")
    ff(
        "-loop", "1",
        "-framerate", str(FPS),
        "-t", f"{dur:.3f}",
        "-i", str(src),
        "-an", "-vf", vf,
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
        "-pix_fmt", "yuv420p",
        str(out),
    )


# (name, start, dur, kind, src, kwargs)
# kind: screen (video), still, end
SEGMENTS = [
    ("s00", 0.00, 8.52, "still", STILL_HERO, dict(zoom0=1.04, zoom1=1.14, dark=-0.12, contrast=1.06, sat=0.95, y_mode="top")),
    ("s01", 8.52, 5.52, "screen", SCREEN, dict(ss=0.70, zoom0=1.08, zoom1=1.16, dark=-0.04, contrast=1.05, sat=1.0, y_mode="top")),
    ("s02", 14.04, 2.86, "screen", SCREEN, dict(ss=4.00, zoom0=1.06, zoom1=1.14, dark=-0.02, contrast=1.06, sat=1.02, y_mode="top")),
    ("s02b", 16.90, 3.74, "still", STILL_COUNTS, dict(zoom0=1.04, zoom1=1.12, dark=-0.06, contrast=1.05, sat=1.0, y_mode="top")),
    ("s03", 20.64, 5.06, "still", STILL_COUNTS, dict(zoom0=1.02, zoom1=1.10, dark=-0.08, contrast=1.05, sat=0.98, y_mode="top")),
    ("s04", 25.70, 4.04, "still", STILL_HERO, dict(zoom0=1.06, zoom1=1.16, dark=-0.14, contrast=1.06, sat=0.95, y_mode="top")),
    ("s05", 29.74, 5.66, "still", STILL_COUNTS, dict(zoom0=1.04, zoom1=1.12, dark=-0.08, contrast=1.05, sat=1.0, y_mode="top")),
    ("s06", 35.40, 5.66, "still", STILL_COUNTS, dict(zoom0=1.08, zoom1=1.18, dark=-0.26, contrast=1.04, sat=0.65, y_mode="top")),
    ("s07", 41.06, 6.98, "still", STILL_COUNTS, dict(zoom0=1.12, zoom1=1.24, dark=-0.34, contrast=1.05, sat=0.40, y_mode="top")),
    ("s08", 48.04, 8.96, "end", STILL_HERO, dict()),
]


def build_broll_timeline():
    CLIPS.mkdir(parents=True, exist_ok=True)
    paths = []
    for item in SEGMENTS:
        name, start, dur, kind, src, kw = item
        out = CLIPS / f"{name}.mp4"
        print(f"  clip {name} {start:.2f}-{start+dur:.2f} {kind}", flush=True)
        if kind == "screen":
            ss = kw.pop("ss") if "ss" in kw else 0
            # kw is reused later if we re-run; copy
            render_screen(src, ss, dur, out, **kw)
            if "ss" not in kw:
                kw["ss"] = ss
        elif kind == "still":
            render_still(src, dur, out, **kw)
        elif kind == "end":
            render_mix_end(src, dur, out)
        else:
            raise ValueError(kind)
        d = probe_dur(out)
        if abs(d - dur) > 0.08:
            print(f"    WARN duration {d:.3f} vs {dur:.3f}", flush=True)
        paths.append((out, dur))
    lst = BUILD / "concat.txt"
    lines = ["ffconcat version 1.0\n"]
    for pth, dur in paths:
        lines.append(f"file '{pth}'\n")
        lines.append(f"duration {dur:.3f}\n")
    # concat demuxer needs a trailing file line
    lines.append(f"file '{paths[-1][0]}'\n")
    lst.write_text("".join(lines))
    timeline = BUILD / "timeline.mp4"
    print("  concat timeline", flush=True)
    ff(
        "-f", "concat", "-safe", "0", "-i", str(lst),
        "-an",
        "-vf", f"tpad=stop_mode=clone:stop_duration=0.1,trim=0:{VIDEO_DUR:.3f},fps={FPS},setsar=1,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
        "-r", str(FPS), "-pix_fmt", "yuv420p",
        "-t", f"{VIDEO_DUR:.3f}",
        str(timeline),
    )
    print("  timeline dur", probe_dur(timeline), flush=True)
    return timeline


def load_words():
    data = json.loads(WORDS.read_text())
    words = data.get("words") if isinstance(data, dict) else data
    out = []
    for w in words:
        text = w.get("text") or w.get("word")
        start, end = w.get("start"), w.get("end")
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
    (35.40, 36.50, ["Has", "it", "made", "a", "cent", "yet?"]),
    (37.00, 37.26, ["Nope."]),
    (37.66, 40.56, ["But", "it's", "one", "more", "thing", "working", "for", "me", "while", "I'm", "not."]),
    (41.06, 42.08, ["Here's", "the", "catch", "though."]),
    (42.46, 45.26, ["To", "do", "all", "that,", "it", "needed", "access", "to", "my", "site."]),
    (45.74, 47.46, ["And", "that's", "where", "it", "gets", "a", "bit", "scary."]),
    (48.04, 49.74, ["This", "is", "part", "3", "of", "5."]),
    (50.06, 51.12, ["Follow", "for", "part", "4,"]),
]


def text_size(f, text):
    bbox = f.getbbox(text)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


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


def make_badge(text="PART 3 OF 5", pad_x=22, pad_y=10, size=28):
    f = font(FONT_XB, size)
    tw, th = text_size(f, text)
    img = Image.new("RGBA", (tw + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=20, fill=(11, 13, 18, 210), outline=ACCENT + (230,), width=3)
    d.text((img.width // 2, img.height // 2 - 1), text, font=f, fill=ACCENT, anchor="mm")
    return img


def make_pill(label, lit=True, width=300, height=86):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if lit:
        fill, outline, tc, w = ACCENT + (235,), (255, 255, 255, 40), (20, 16, 8), 3
    else:
        fill, outline, tc, w = (24, 26, 32, 210), MUTED + (80,), MUTED, 2
    d.rounded_rectangle((1, 1, width - 2, height - 2), radius=18, fill=fill, outline=outline, width=w)
    f = font(FONT_XB, 28)
    d.text((width // 2, height // 2 - 1), label, font=f, fill=tc, anchor="mm")
    return img


def wrapped_lines(text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for tok in words:
        trial = (cur + " " + tok).strip()
        if text_size(f, trial)[0] <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = tok
    if cur:
        lines.append(cur)
    return lines


def draw_multiline(layer, lines, cx, y, f, fill, stroke=7, gap=8, anchor_y="top"):
    d = ImageDraw.Draw(layer)
    heights = [text_size(f, ln)[1] for ln in lines]
    total = sum(heights) + gap * (len(lines) - 1)
    y0 = y - total // 2 if anchor_y == "center" else y
    for ln, hh in zip(lines, heights):
        d.text((cx, y0 + hh // 2), ln, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0, 220))
        y0 += hh + gap
    return total


def caption_layer(t, words_index):
    active = None
    for i, (s, e, toks) in enumerate(PHRASES):
        hold = 0.12
        if s - 0.02 <= t <= e + hold:
            active = (s, e, toks, i)
            break
    if not active:
        return None
    s, e, toks, idx = active
    if s >= END:
        return None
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
    f = font(FONT_XB, 62)
    gap = 16
    tokens = []
    for j, w in enumerate(chunk or [{"text": t_} for t_ in toks]):
        txt = w["text"] if isinstance(w, dict) and "text" in w else toks[j]
        tokens.append((txt, j == hi))
    if not tokens:
        tokens = [(tok, False) for tok in toks]
        if tokens:
            tokens[min(hi, len(tokens) - 1)] = (tokens[min(hi, len(tokens) - 1)][0], True)

    lines, cur, cur_w = [], [], 0
    for tok, ishi in tokens:
        tw = text_size(f, tok)[0]
        add = tw + (gap if cur else 0)
        if cur and cur_w + add > 920:
            lines.append(cur)
            cur = [(tok, ishi, tw)]
            cur_w = tw
        else:
            cur.append((tok, ishi, tw))
            cur_w += add
    if cur:
        lines.append(cur)

    line_h = 86
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bar = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    for i in range(420):
        a = int(200 * (i / 419) ** 1.15)
        bd.line((0, i, W, i), fill=(0, 0, 0, a))
    img.alpha_composite(bar, (0, H - 420))

    total_h = line_h * len(lines)
    y = H - 360 - total_h // 2
    for line in lines:
        total_w = sum(tw for _, _, tw in line) + gap * (len(line) - 1)
        x = (W - total_w) // 2
        for tok, ishi, tw in line:
            col = ACCENT if ishi else WHITE
            d.text((x + tw // 2, y), tok, font=f, fill=col, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, 230))
            x += tw + gap
        y += line_h
    a = fade(t, s - 0.02, e + 0.12, 0.08, 0.10)
    if a < 1:
        img.putalpha(img.split()[-1].point(lambda p: int(p * a)))
    return img


BADGE = None
PILLS = {}


def init_assets():
    global BADGE, PILLS
    BADGE = make_badge()
    names = ["X", "INSTAGRAM", "TIKTOK", "FACEBOOK", "LINKEDIN"]
    PILLS = {n: (make_pill(n, lit=True, width=280, height=78), make_pill(n, lit=False, width=280, height=78)) for n in names}


def typography_layer(t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    if t >= 0.20 and t < END:
        a = fade(t, 0.20, END, 0.25, 0.20)
        paste_center(layer, BADGE, W // 2, 118, 1.0, a)

    # 0-3.60 hook: side income
    if 0.00 <= t < 3.64:
        a = fade(t, 0.00, 3.64, 0.10, 0.16)
        f = font(FONT_XB, 78)
        tmp = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
        draw_multiline(tmp, ["a side", "income"], W // 2, 210, f, WHITE, stroke=8, gap=6, anchor_y="center")
        paste_center(layer, tmp, W // 2, 980, pop_scale(t, 0.00, 0.36), a)

    # 3.60-8.52 a real job
    if 3.56 <= t < 8.56:
        a = fade(t, 3.56, 8.56, 0.10, 0.16)
        f0 = font(FONT_XB, 72)
        tmp = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
        draw_multiline(tmp, ["A REAL JOB"], W // 2, 120, f0, ACCENT, stroke=6, gap=4, anchor_y="center")
        if t >= 5.90:
            f1 = font(FONT_XB, 50)
            a2 = fade(t, 5.90, 8.56, 0.10, 0.16)
            tmp2 = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
            draw_multiline(tmp2, ["Build something", "people actually want"], W // 2, 150, f1, WHITE, stroke=6, gap=8, anchor_y="center")
            paste_center(tmp, tmp2, W // 2, 340, 1.0, a2 / max(a, 0.001) if a else 0)
        paste_center(layer, tmp, W // 2, 980, pop_scale(t, 3.56, 0.32), a)

    # 8.52-16.90: no mid typography; let the live typing and captions carry it
    if False and 8.48 <= t < 14.08:
        a = fade(t, 8.48, 14.08, 0.12, 0.16)
        if t < 11.90:
            f = font(FONT_XB, 56)
            tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            draw_multiline(tmp, ["bring people", "to my website"], W // 2, 180, f, WHITE, stroke=7, gap=8, anchor_y="center")
            paste_center(layer, tmp, W // 2, 620, pop_scale(t, 8.48, 0.30), a)
        else:
            f = font(FONT_XB, 76)
            tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
            draw_multiline(tmp, ["a free tool"], W // 2, 140, f, ACCENT, stroke=8, gap=4, anchor_y="center")
            paste_center(layer, tmp, W // 2, 620, pop_scale(t, 11.90, 0.32), a)

    # 16.92-20.64 platform pills
    if False and 16.88 <= t < 20.68:
        a = fade(t, 16.88, 20.68, 0.10, 0.14)
        times = {
            "X": 16.92,
            "INSTAGRAM": 17.64,
            "TIKTOK": 18.36,
            "FACEBOOK": 18.98,
            "LINKEDIN": 19.60,
        }
        # 3 on first row, 2 on second
        order = ["X", "INSTAGRAM", "TIKTOK", "FACEBOOK", "LINKEDIN"]
        coords = [
            (W // 2 - 300, 560),
            (W // 2, 560),
            (W // 2 + 300, 560),
            (W // 2 - 160, 670),
            (W // 2 + 160, 670),
        ]
        for name, (cx, cy) in zip(order, coords):
            lit = t >= times[name] - 0.02
            pill = PILLS[name][0] if lit else PILLS[name][1]
            sc = pop_scale(t, times[name], 0.28) if lit else 1.0
            paste_center(layer, pill, cx, cy, sc, a)

    # 20.64-25.70 no code / built tested
    if 20.60 <= t < 25.74:
        a = fade(t, 20.60, 25.74, 0.10, 0.16)
        if t < 22.60:
            f = font(FONT_XB, 58)
            tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            draw_multiline(tmp, ["I didn't write", "a line of code"], W // 2, 180, f, WHITE, stroke=8, gap=8, anchor_y="center")
            paste_center(layer, tmp, W // 2, 620, pop_scale(t, 20.60, 0.30), a)
        else:
            steps = [("BUILT", 22.60), ("TESTED", 23.58), ("ON MY SITE", 24.38)]
            xs = [W // 2 - 320, W // 2, W // 2 + 320]
            for (label, t0), cx in zip(steps, xs):
                lit = t >= t0 - 0.02
                width = 340 if label == "ON MY SITE" else 280
                pill = make_pill(label, lit=lit, width=width, height=90)
                sc = pop_scale(t, t0, 0.28) if lit else 0.95
                paste_center(layer, pill, cx, 640, sc, a)

    # 27.16-29.74 It's free (the live page already shows the Caption Kitchen title)
    if 27.16 <= t < 29.78:
        a = fade(t, 27.16, 29.78, 0.10, 0.16)
        f2 = font(FONT_XB, 72)
        tmp = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
        draw_multiline(tmp, ["It's free"], W // 2, 120, f2, ACCENT, stroke=8, gap=4, anchor_y="center")
        paste_center(layer, tmp, W // 2, 980, pop_scale(t, 27.16, 0.32), a)

    # 29.74-35.40 free tools / money later
    if 29.70 <= t < 35.44:
        a = fade(t, 29.70, 35.44, 0.10, 0.16)
        f = font(FONT_XB, 54)
        tmp = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
        if t < 31.94:
            draw_multiline(tmp, ["Free tools", "bring people in"], W // 2, 210, f, WHITE, stroke=7, gap=8, anchor_y="center")
        else:
            draw_multiline(tmp, ["That's how this", "turns into money", "later"], W // 2, 210, f, WHITE, stroke=7, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 620, pop_scale(t, 29.70, 0.30), a)

    # 35.40-41.06 Made a cent yet ? Nope.
    if 35.36 <= t < 41.10:
        a = fade(t, 35.36, 41.10, 0.10, 0.16)
        tmp = Image.new("RGBA", (W, 560), (0, 0, 0, 0))
        f = font(FONT_XB, 64)
        draw_multiline(tmp, ["Made a cent yet ?"], W // 2, 140, f, WHITE, stroke=8, gap=6, anchor_y="center")
        if t >= 37.00:
            f2 = font(FONT_XB, 120)
            a2 = fade(t, 37.00, 41.10, 0.08, 0.16)
            tmp2 = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
            draw_multiline(tmp2, ["Nope."], W // 2, 120, f2, ACCENT, stroke=8, gap=4, anchor_y="center")
            paste_center(tmp, tmp2, W // 2, 360, pop_scale(t, 37.00, 0.34), a2 / max(a, 0.001) if a else 0)
        paste_center(layer, tmp, W // 2, 700, pop_scale(t, 35.36, 0.32), a)

    # 41.06-48.04 the catch
    if 41.02 <= t < END:
        a = fade(t, 41.02, END, 0.12, 0.18)
        f = font(FONT_XB, 60)
        tmp = Image.new("RGBA", (W, 480), (0, 0, 0, 0))
        if t < 42.46:
            draw_multiline(tmp, ["Here's the catch"], W // 2, 240, f, WHITE, stroke=8, gap=8, anchor_y="center")
        elif t < 45.74:
            draw_multiline(tmp, ["It needed access", "to my site"], W // 2, 240, f, WHITE, stroke=8, gap=8, anchor_y="center")
        else:
            draw_multiline(tmp, ["And that's where", "it gets a bit scary"], W // 2, 240, f, ACCENT, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 680, pop_scale(t, 41.02, 0.32), a)

    # end card
    if t >= END - 0.04:
        a = fade(t, END - 0.04, VIDEO_DUR + 0.05, 0.16, 0.01)
        veil = Image.new("RGBA", (W, H), (11, 13, 18, int(235 * a)))
        layer.alpha_composite(veil)
        badge = make_badge("PART 3 OF 5", pad_x=28, pad_y=12, size=30)
        paste_center(layer, badge, W // 2, 430, pop_scale(t, END - 0.04, 0.32), a)
        if t >= 50.06:
            a2 = fade(t, 50.06, VIDEO_DUR + 0.05, 0.12, 0.01)
            sc = pop_scale(t, 50.06, 0.32)
            f = font(FONT_XB, 72)
            tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
            draw_multiline(tmp, ["Follow for", "Part 4"], W // 2, 140, f, WHITE, stroke=6, gap=4, anchor_y="center")
            paste_center(layer, tmp, W // 2, 820, sc, a2)
            handle = font(FONT_B, 44)
            d = ImageDraw.Draw(layer)
            d.text((W // 2, 1180), "@thataibloke", font=handle, fill=ACCENT, anchor="mm")
        else:
            handle = font(FONT_B, 40)
            d = ImageDraw.Draw(layer)
            d.text((W // 2, 980), "@thataibloke", font=handle, fill=ACCENT, anchor="mm")
    return layer


def composite_overlays(timeline, words):
    out = BUILD / "picture.mp4"
    cmd_in = [
        "ffmpeg", "-hide_banner", "-i", str(timeline),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-v", "error", "-",
    ]
    cmd_out = [
        "ffmpeg", "-hide_banner", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(out),
    ]
    pin = subprocess.Popen(cmd_in, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    pout = subprocess.Popen(cmd_out, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    frame_bytes = W * H * 3
    try:
        for i in range(NFRAMES):
            raw = pin.stdout.read(frame_bytes)
            if len(raw) < frame_bytes:
                print(f"  short read at frame {i}, got {len(raw)}", flush=True)
                break
            t = i / FPS
            im = Image.frombytes("RGB", (W, H), raw).convert("RGBA")
            typ = typography_layer(t)
            im.alpha_composite(typ)
            cap = caption_layer(t, words)
            if cap is not None:
                im.alpha_composite(cap)
            pout.stdin.write(im.convert("RGB").tobytes())
            if i % 150 == 0:
                print(f"  overlay frame {i}/{NFRAMES} t={t:.2f}", flush=True)
        pout.stdin.close()
        pout.wait(timeout=180)
        pin.stdout.close()
        pin.wait(timeout=30)
    except Exception:
        pin.kill()
        pout.kill()
        raise
    if pout.returncode != 0:
        err = pout.stderr.read().decode()[-2000:]
        raise RuntimeError("overlay encode failed: " + err)
    print("  picture dur", probe_dur(out), flush=True)
    return out


def build_audio():
    whoosh = BUILD / "whoosh.wav"
    ff(
        "-f", "lavfi",
        "-i", "anoisesrc=d=0.16:c=pink:r=48000,highpass=f=180,lowpass=f=1400,afade=t=in:st=0:d=0.03,afade=t=out:st=0.07:d=0.09,volume=0.09",
        "-c:a", "pcm_s16le", str(whoosh),
    )
    cuts = [3.60, 8.52, 14.04, 20.64, 25.70, 35.40, 41.06, 48.04]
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
    final = ROOT / "part3-v1.mp4"
    ff(
        "-i", str(picture), "-i", str(audio),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
        "-t", f"{VIDEO_DUR:.3f}",
        "-movflags", "+faststart",
        str(final),
    )
    return final


def encode_x(final):
    """2-pass X-sized copy, target under 8MB, same approach as Part 2."""
    out = ROOT / "part3-v1-x.mp4"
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
    for p in BUILD.glob("ffmpeg2pass*"):
        p.unlink()
    # also clean any logs that landed in CWD
    cwd = Path.cwd()
    for p in list(cwd.glob("ffmpeg2pass*")) + list(ROOT.glob("ffmpeg2pass*")) + list(ROOT.parent.glob("ffmpeg2pass*")):
        try:
            p.unlink()
        except OSError:
            pass
    print("  X size", out.stat().st_size, "dur", probe_dur(out), flush=True)
    return out


def contact_sheet(final, n=12):
    out = ROOT / "part3-v1-contact.jpg"
    dur = probe_dur(final)
    times = [dur * (i + 0.5) / n for i in range(n)]
    thumbs = []
    QA.mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(times):
        p = QA / f"cs_{i:02d}.jpg"
        ff("-ss", f"{t:.3f}", "-i", str(final), "-frames:v", "1", "-q:v", "2", str(p))
        thumbs.append(Image.open(p).convert("RGB"))
    cols, rows = 4, math.ceil(n / 4)
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw + 8, rows * th + 8), (8, 8, 10))
    for i, im in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((tw - 4, th - 4), Image.Resampling.LANCZOS), (4 + c * tw, 4 + r * th))
    sheet.save(out, quality=90)
    return out, times


def write_captions():
    post = ROOT / "post"
    post.mkdir(parents=True, exist_ok=True)
    x = (
        "I asked an AI agent what we could build to bring people to my website. It came back with a free tool.\n\n"
        "Caption Kitchen shows if your post will get cut off on X, Instagram, TikTok, Facebook or LinkedIn.\n\n"
        "Part 3 of 5. Follow for part 4."
    )
    ig = (
        "I'm seeing if AI agents can build me a side income. So I gave one a real job: build something people actually want.\n\n"
        "I asked it what we could build to bring people to my website. It came back with a free tool. "
        "Paste in your caption and it shows if it'll get cut off on X, Instagram, TikTok, Facebook or LinkedIn.\n\n"
        "I didn't write a line of code. Has it made a cent yet ? Nope. But it's one more thing working for me while I'm not.\n\n"
        "This is part 3 of 5. Follow for part 4."
    )
    pin = (
        "Try Caption Kitchen free here: thataibloke.com/caption-kitchen\n"
        "Runs in your browser, nothing gets uploaded."
    )
    (post / "x.txt").write_text(x + "\n", encoding="utf-8")
    (post / "instagram.txt").write_text(ig + "\n", encoding="utf-8")
    (post / "tiktok.txt").write_text(ig + "\n", encoding="utf-8")
    (post / "facebook.txt").write_text(ig + "\n", encoding="utf-8")
    (post / "youtube-description.txt").write_text(ig + "\n\n" + pin + "\n", encoding="utf-8")
    (post / "youtube-title.txt").write_text(
        "I asked an AI agent to bring people to my website. Part 3 of 5\n", encoding="utf-8"
    )
    (post / "pinned-comment.txt").write_text(pin + "\n", encoding="utf-8")
    drafts = ROOT / "caption-drafts.md"
    drafts.write_text(
        "# Platform captions (DRAFT for PJ approval, not approved yet)\n\n"
        "Written in PJ's voice. No em dashes, no hashtags, no cheers/oi/arvo. "
        "On-screen / caption text keeps his space-before-? pattern. Nothing has been posted.\n\n"
        f"## X ({len(x)} characters, limit 280)\n\n{x}\n\n"
        "## Instagram / TikTok / Facebook / YouTube (short platform caption)\n\n"
        f"{ig}\n\n"
        "## Approved pinned comment (already signed off 17 Nov 2026, 7:42 am AEST)\n\n"
        f"{pin}\n",
        encoding="utf-8",
    )
    print("  X chars", len(x), flush=True)
    return post


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    init_assets()
    words = load_words()
    print("words", len(words), "first", words[0], "last", words[-1], flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "captions-only":
        write_captions()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "overlays-only":
        picture = composite_overlays(BUILD / "timeline.mp4", words)
        audio = build_audio()
        final = mux(picture, audio)
        sheet, times = contact_sheet(final)
        encode_x(final)
        write_captions()
        print("DONE", final, "dur", probe_dur(final), "sheet", sheet, flush=True)
        return
    print("== footage ==", flush=True)
    timeline = build_broll_timeline()
    print("== overlays ==", flush=True)
    picture = composite_overlays(timeline, words)
    print("== audio ==", flush=True)
    audio = build_audio()
    print("== mux ==", flush=True)
    final = mux(picture, audio)
    print("== contact ==", flush=True)
    sheet, times = contact_sheet(final)
    print("== x encode ==", flush=True)
    encode_x(final)
    write_captions()
    d = probe_dur(final)
    print("DONE", final, "dur", d, "sheet", sheet, "times", [round(t, 2) for t in times], flush=True)


if __name__ == "__main__":
    main()

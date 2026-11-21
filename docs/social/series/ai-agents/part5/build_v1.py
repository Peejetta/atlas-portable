#!/usr/bin/env python3
"""Build That AI Bloke AI-agent series Part 5 v1 (1080x1920), matching Parts 1-4."""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
VIDEO_DUR = 61.00
NFRAMES = int(round(VIDEO_DUR * FPS))  # 1830

ROOT = Path("/workspace/social-butterfly/series/ai-agents/part5")
P1STOCK = Path("/tmp/p1v2/stock")
P2STOCK = Path("/tmp/p2v1/stock")
STILL = Path("/tmp/p5v1/stock")
BUILD = Path("/tmp/p5v1/build")
CLIPS = BUILD / "clips"
QA = BUILD / "qa"
FONTS = Path("/tmp/p5v1/fonts")
VOICE = ROOT / "part5-v1-voice.mp3"
WORDS = ROOT / "part5-v1-words.json"

BG = (11, 13, 18)
ACCENT = (245, 193, 92)
WHITE = (255, 255, 255)
MUTED = (200, 204, 212)
DIM = (90, 96, 110)
CARD = (18, 20, 26)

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
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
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


def render_broll(
    src,
    ss,
    dur,
    out,
    focus_x=0.5,
    y_bias=0.5,
    zoom0=1.12,
    zoom1=1.24,
    dark=-0.10,
    contrast=1.08,
    sat=0.90,
):
    out = Path(out)
    if out.exists() and out.stat().st_size > 1000:
        return
    z_end = max(1.001, float(zoom1) / float(zoom0))
    inc = (z_end - 1.0) / max(dur * FPS, 1.0)
    vf = (
        f"crop=w='floor((ih/{zoom0})*9/16/2)*2':h='floor((ih/{zoom0})/2)*2':"
        f"x='(iw-ow)*{focus_x}':y='max(0,min(ih-oh,(ih-oh)*{y_bias}))',"
        f"scale=1350:2400:flags=lanczos,"
        f"zoompan=z='min({z_end:.4f},1+{inc:.8f}*on)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
        f"eq=brightness={dark}:contrast={contrast}:saturation={sat},"
        f"fps={FPS},setsar=1,format=yuv420p"
    )
    ff(
        "-stream_loop",
        "-1",
        "-i",
        str(src),
        "-ss",
        f"{ss:.3f}",
        "-t",
        f"{dur:.3f}",
        "-an",
        "-vf",
        vf,
        "-r",
        str(FPS),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        str(out),
    )


def render_mix_end(src, ss, dur, out):
    out = Path(out)
    if out.exists() and out.stat().st_size > 1000:
        return
    inc = 0.10 / max(dur * FPS, 1.0)
    vf = (
        f"crop=w='floor((ih/1.15)*9/16/2)*2':h='floor((ih/1.15)/2)*2':"
        f"x='(iw-ow)*0.5':y='max(0,min(ih-oh,(ih-oh)*0.5))',"
        f"scale=1350:2400:flags=lanczos,"
        f"zoompan=z='min(1.10,1+{inc:.8f}*on)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
        f"eq=brightness=-0.28:contrast=1.05:saturation=0.35,"
        f"fps={FPS},setsar=1,format=yuv420p"
    )
    ff(
        "-stream_loop",
        "-1",
        "-i",
        str(src),
        "-ss",
        f"{ss:.3f}",
        "-t",
        f"{dur:.3f}",
        "-an",
        "-vf",
        vf,
        "-r",
        str(FPS),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        str(out),
    )



def render_still(
    src,
    dur,
    out,
    focus_x=0.5,
    y_bias=0.5,
    zoom0=1.04,
    zoom1=1.10,
    dark=-0.04,
    contrast=1.06,
    sat=0.95,
):
    """Ken Burns 9:16 from a still, same grade language as the b-roll inserts."""
    out = Path(out)
    if out.exists() and out.stat().st_size > 1000:
        return
    z_end = max(1.001, float(zoom1) / float(zoom0))
    inc = (z_end - 1.0) / max(dur * FPS, 1.0)
    # Scale so a 1350x2400 crop always fits, then slow push and a light grade.
    vf = (
        f"scale=w='if(lt(iw/ih,9/16),1350,-2)':h='if(lt(iw/ih,9/16),-2,2400)':flags=lanczos,"
        f"crop=1350:2400:x='(iw-1350)*{focus_x}':y='max(0,min(ih-2400,(ih-2400)*{y_bias}))',"
        f"zoompan=z='min({z_end:.4f},1+{inc:.8f}*on)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
        f"eq=brightness={dark}:contrast={contrast}:saturation={sat},"
        f"fps={FPS},setsar=1,format=yuv420p"
    )
    ff(
        "-loop",
        "1",
        "-framerate",
        str(FPS),
        "-i",
        str(src),
        "-t",
        f"{dur:.3f}",
        "-an",
        "-vf",
        vf,
        "-r",
        str(FPS),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        str(out),
    )
S = {
    "hands": P1STOCK / "typing-hands-1046.mp4",
    "laptop": P1STOCK / "typing-laptop-10822.mp4",
    "codescr": P1STOCK / "code-screen-14214.mp4",
    "research": P1STOCK / "research-laptop-47158.mp4",
    "phoneclose": P1STOCK / "phone-close-202987.mp4",
    "ainet": P1STOCK / "ai-network-203987.mp4",
    "writing": P2STOCK / "writing-journal-34258.mp4",
    "ck_top": STILL / "ck-desktop-tool.png",
    "ck_counts": STILL / "ck-mobile-counts.png",
}


# Visual change every ~1.5-2.5s. Longer beds only when typography needs to sit still.
# No ChatGPT phone UI. No client name, face, messages, invoice, industry or amount.
# No bank, balance or account screens.
SEGMENTS = [
    # 0.00-2.20 hook, same opening shot as Parts 1-4
    ("s00", 0.00, 2.20, "broll", S["research"], dict(ss=1.0, focus_x=0.38, y_bias=0.78, zoom0=1.38, zoom1=1.52, dark=-0.16)),
    # 2.20-4.48 a side income
    ("s01", 2.20, 2.28, "broll", S["hands"], dict(ss=1.2, focus_x=0.42, y_bias=0.50, zoom0=1.10, zoom1=1.22, dark=-0.12)),
    # 4.48-6.40 sitting on this one
    ("s02", 4.48, 1.92, "broll", S["laptop"], dict(ss=1.0, focus_x=0.50, y_bias=0.55, zoom0=1.15, zoom1=1.26, dark=-0.12)),
    # 6.40-11.04 $1,400 reveal bed
    ("s03", 6.40, 4.64, "broll", S["ainet"], dict(ss=1.5, focus_x=0.50, y_bias=0.50, zoom0=1.08, zoom1=1.18, dark=-0.30, sat=0.45)),
    # 11.04-12.72 Not in these 5 days
    ("s04", 11.04, 1.68, "broll", S["codescr"], dict(ss=2.0, focus_x=0.28, y_bias=0.05, zoom0=1.05, zoom1=1.12, dark=-0.22, sat=0.50, contrast=1.12)),
    # 12.72-17.44 money landed / 2 ghostwriting jobs
    ("s05", 12.72, 4.72, "broll", S["writing"], dict(ss=1.0, focus_x=0.50, y_bias=0.55, zoom0=1.12, zoom1=1.24, dark=-0.14, sat=0.80)),
    # 17.44-21.60 held it back
    ("s06", 17.44, 4.16, "broll", S["hands"], dict(ss=6.0, focus_x=0.55, y_bias=0.45, zoom0=1.18, zoom1=1.30, dark=-0.14)),
    # 21.60-24.24 the build
    ("s07", 21.60, 2.64, "broll", S["codescr"], dict(ss=8.0, focus_x=0.30, y_bias=0.08, zoom0=1.06, zoom1=1.14, dark=-0.18, sat=0.55, contrast=1.12)),
    # 24.24-25.80 Blog recap
    ("s08", 24.24, 1.56, "broll", S["laptop"], dict(ss=4.5, focus_x=0.50, y_bias=0.50, zoom0=1.16, zoom1=1.24, dark=-0.14)),
    # 25.80-27.80 Caption Kitchen, mobile counts crop
    ("s09", 25.80, 2.00, "still", S["ck_counts"], dict(focus_x=0.50, y_bias=0.55, zoom0=1.00, zoom1=1.06, dark=-0.02, sat=0.95, contrast=1.05)),
    # 27.80-29.44 Agent rules
    ("s10", 27.80, 1.64, "broll", S["ainet"], dict(ss=3.5, focus_x=0.50, y_bias=0.50, zoom0=1.10, zoom1=1.18, dark=-0.26, sat=0.50)),
    # 29.44-33.28 a full business
    ("s11", 29.44, 3.84, "broll", S["research"], dict(ss=8.0, focus_x=0.40, y_bias=0.78, zoom0=1.36, zoom1=1.48, dark=-0.18, sat=0.70)),
    # 33.28-36.00 First client typography
    ("s12", 33.28, 2.72, "broll", S["ainet"], dict(ss=0.8, focus_x=0.50, y_bias=0.50, zoom0=1.08, zoom1=1.16, dark=-0.28, sat=0.45)),
    # 36.00-37.52 Not passive
    ("s13", 36.00, 1.52, "broll", S["codescr"], dict(ss=14.0, focus_x=0.28, y_bias=0.05, zoom0=1.05, zoom1=1.10, dark=-0.22, sat=0.45, contrast=1.12)),
    # 37.52-41.04 every bid / every send (phone, no chat UI)
    ("s14", 37.52, 3.52, "broll", S["phoneclose"], dict(ss=2.0, focus_x=0.50, y_bias=0.45, zoom0=1.15, zoom1=1.26, dark=-0.12, sat=0.80)),
    # 41.04-43.60 Not without my OK
    ("s15", 41.04, 2.56, "broll", S["ainet"], dict(ss=5.0, focus_x=0.50, y_bias=0.50, zoom0=1.10, zoom1=1.18, dark=-0.28, sat=0.50)),
    # 43.60-46.80 can AI agents build a side income
    ("s16", 43.60, 3.20, "broll", S["codescr"], dict(ss=18.0, focus_x=0.28, y_bias=0.05, zoom0=1.05, zoom1=1.12, dark=-0.22, sat=0.45, contrast=1.12)),
    # 46.80-50.32 Yeah / you stay in charge
    ("s17", 46.80, 3.52, "broll", S["ainet"], dict(ss=7.0, focus_x=0.50, y_bias=0.50, zoom0=1.08, zoom1=1.18, dark=-0.26, sat=0.50)),
    # 50.32-61.00 end card
    ("s18", 50.32, 10.68, "end", S["ainet"], dict(ss=0.4)),
]


def build_broll_timeline():
    CLIPS.mkdir(parents=True, exist_ok=True)
    paths = []
    for item in SEGMENTS:
        name, start, dur, kind, src, kw = item
        out = CLIPS / f"{name}.mp4"
        print(f"  clip {name} {start:.2f}-{start+dur:.2f} {kind}", flush=True)
        if kind == "broll":
            render_broll(src, kw.get("ss", 0), dur, out, **{k: v for k, v in kw.items() if k != "ss"})
        elif kind == "still":
            render_still(src, dur, out, **kw)
        elif kind == "end":
            render_mix_end(src, kw.get("ss", 0), dur, out)
        else:
            raise ValueError(kind)
        d = probe_dur(out)
        if abs(d - dur) > 0.08:
            print(f"    WARN duration {d:.3f} vs {dur:.3f}")
        paths.append((out, dur))
    lst = BUILD / "concat.txt"
    lst.write_text("".join(f"file '{p}'\n" for p, _ in paths))
    timeline = BUILD / "timeline.mp4"
    print("  concat timeline", flush=True)
    ff(
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(lst),
        "-an",
        "-vf",
        f"tpad=stop_mode=clone:stop_duration=0.1,trim=0:{VIDEO_DUR:.3f},fps={FPS},setsar=1,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-r",
        str(FPS),
        "-pix_fmt",
        "yuv420p",
        "-t",
        f"{VIDEO_DUR:.3f}",
        str(timeline),
    )
    print("  timeline dur", probe_dur(timeline), flush=True)
    return timeline


def load_words():
    data = json.loads(WORDS.read_text())
    if isinstance(data, dict):
        words = data.get("words") or data.get("alignment") or data
        if isinstance(words, dict):
            words = words.get("words", [])
    else:
        words = data
    voice_dur = probe_dur(VOICE)
    out = []
    for w in words:
        if isinstance(w, dict):
            text = w.get("text") or w.get("word") or w.get("token")
            start = w.get("start")
            end = w.get("end")
            if start is None:
                start = w.get("start_time")
            if end is None:
                end = w.get("end_time")
            if text is None or start is None or end is None:
                continue
            start = float(start)
            end = min(float(end), voice_dur)
            out.append({"text": str(text), "start": start, "end": end})
    return out


PHRASES = [
    (0.00, 2.48, ["Day", "5", "of", "seeing", "if", "my", "AI", "agent"]),
    (2.56, 4.20, ["can", "make", "me", "a", "side", "income."]),
    (4.48, 5.84, ["I've", "been", "sitting", "on", "this", "one."]),
    (6.40, 10.56, ["My", "freelancer", "AI", "agent", "made", "$1,400."]),
    (11.04, 12.52, ["Not", "in", "these", "5", "days."]),
    (12.72, 15.36, ["The", "money", "landed", "in", "my", "account", "about", "a", "week", "ago,"]),
    (15.44, 17.24, ["from", "2", "ghostwriting", "jobs."]),
    (17.44, 19.08, ["I", "held", "it", "back", "on", "purpose."]),
    (19.28, 21.40, ["I", "didn't", "want", "to", "pretend", "it", "happened", "this", "week."]),
    (21.60, 23.84, ["What", "you", "saw", "this", "week", "was", "the", "build."]),
    (24.24, 27.28, ["A", "blog,", "a", "free", "tool", "called", "Caption", "Kitchen,"]),
    (27.36, 29.24, ["and", "the", "rules", "I", "set", "my", "agents."]),
    (29.44, 33.08, ["Then", "my", "That", "AI", "Bloke", "agent", "built", "a", "full", "business."]),
    (33.28, 35.60, ["And", "that", "just", "landed", "my", "first", "client."]),
    (36.00, 37.36, ["It's", "not", "passive", "money."]),
    (37.52, 40.84, ["I", "still", "approved", "every", "bid", "and", "every", "send", "myself."]),
    (41.04, 43.36, ["Nothing", "goes", "out", "unless", "I", "say", "so."]),
    (43.60, 46.52, ["So", "can", "AI", "agents", "build", "a", "side", "income ?"]),
    (46.80, 48.16, ["Yeah,", "they", "can", "help."]),
    (48.32, 50.08, ["But", "you", "stay", "in", "charge."]),
    (50.32, 52.20, ["This", "is", "part", "5", "of", "5."]),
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


def make_badge(text="PART 5 OF 5", pad_x=22, pad_y=10, size=28):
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
    f = font(FONT_XB, 30)
    d.text((width // 2, height // 2 - 1), label, font=f, fill=tc, anchor="mm")
    return img


def make_day5(size=200):
    f = font(FONT_XB, size)
    tw, th = text_size(f, "DAY 5")
    img = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((img.width // 2, img.height // 2), "DAY 5", font=f, fill=ACCENT, anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 180))
    return img


def make_zero_lockup():
    img = Image.new("RGBA", (1000, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f0 = font(FONT_XB, 44)
    f1 = font(FONT_XB, 180)
    d.text((500, 90), "Earned so far:", font=f0, fill=MUTED, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, 200))
    d.text((500, 300), "$0", font=f1, fill=WHITE, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 220))
    return img


def make_reveal_1400():
    img = Image.new("RGBA", (1000, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f1 = font(FONT_XB, 160)
    f2 = font(FONT_XB, 56)
    d.text((500, 230), "$1,400", font=f1, fill=ACCENT, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 220))
    d.text((500, 400), "AUD", font=f2, fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 200))
    return img


BADGE = None
DAY5_210 = None
ZERO_LOCKUP = None
REVEAL_1400 = None
PILL_BLOG = None
PILL_CK = None
PILL_RULES = None
PILL_BID = None
PILL_SEND = None


def init_assets():
    global BADGE, DAY5_210, ZERO_LOCKUP, REVEAL_1400
    global PILL_BLOG, PILL_CK, PILL_RULES, PILL_BID, PILL_SEND
    BADGE = make_badge()
    DAY5_210 = make_day5(210)
    ZERO_LOCKUP = make_zero_lockup()
    REVEAL_1400 = make_reveal_1400()
    PILL_BLOG = {
        False: make_pill("Blog", lit=False, width=280, height=90),
        True: make_pill("Blog", lit=True, width=280, height=90),
    }
    PILL_CK = {
        False: make_pill("Caption Kitchen", lit=False, width=480, height=90),
        True: make_pill("Caption Kitchen", lit=True, width=480, height=90),
    }
    PILL_RULES = {
        False: make_pill("Agent rules", lit=False, width=360, height=90),
        True: make_pill("Agent rules", lit=True, width=360, height=90),
    }
    PILL_BID = {
        False: make_pill("Every bid", lit=False, width=360, height=90),
        True: make_pill("Every bid", lit=True, width=360, height=90),
    }
    PILL_SEND = {
        False: make_pill("Every send", lit=False, width=380, height=90),
        True: make_pill("Every send", lit=True, width=380, height=90),
    }


def wrapped_lines(text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_size(f, trial)[0] <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_multiline(layer, lines, cx, y, f, fill, stroke=7, gap=8, anchor_y="top"):
    d = ImageDraw.Draw(layer)
    heights = [text_size(f, ln)[1] for ln in lines]
    total = sum(heights) + gap * (len(lines) - 1)
    if anchor_y == "center":
        y0 = y - total // 2
    else:
        y0 = y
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

    lines = []
    cur = []
    cur_w = 0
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


def typography_layer(t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    END = 50.32

    # persistent badge until end card
    if t >= 0.20 and t < END:
        a = fade(t, 0.20, END, 0.25, 0.20)
        paste_center(layer, BADGE, W // 2, 118, 1.0, a)

    # 0-2.20 hook: huge DAY 5 + locked hook line
    if 0.00 <= t < 2.24:
        a = fade(t, 0.00, 2.24, 0.10, 0.16)
        sc = 1.18 - 0.18 * ease_out(t / 0.40) if t < 0.40 else 1.0
        paste_center(layer, DAY5_210, W // 2, 560, sc, a)
        f = font(FONT_XB, 52)
        lines = ["Seeing if my AI agent", "can make me a side income."]
        yoff = int(20 * (1 - ease_out(min(t / 0.45, 1))))
        tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        draw_multiline(tmp, lines, W // 2, 150, f, WHITE, stroke=6, gap=10, anchor_y="center")
        paste_center(layer, tmp, W // 2, 800 + yoff, 1.0, a)

    # 2.20-4.48 a side income
    if 2.16 <= t < 4.52:
        a = fade(t, 2.16, 4.52, 0.12, 0.14)
        sc = pop_scale(t, 2.16, 0.28)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["a side", "income"], W // 2, 200, f, ACCENT, stroke=8, gap=6, anchor_y="center")
        paste_center(layer, tmp, W // 2, 560, sc, a)

    # 4.48-6.40 sitting on this one
    if 4.44 <= t < 6.44:
        a = fade(t, 4.44, 6.44, 0.12, 0.16)
        sc = pop_scale(t, 4.44, 0.30)
        f = font(FONT_XB, 64)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["I've been sitting", "on this one."], W // 2, 200, f, WHITE, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 6.40-11.04 $0 flash then wipe to $1,400 AUD
    if 6.36 <= t < 11.08:
        a = fade(t, 6.36, 11.08, 0.12, 0.16)
        wipe0, wipe1 = 8.40, 8.72
        if t < wipe0:
            paste_center(layer, ZERO_LOCKUP, W // 2, 620, pop_scale(t, 6.36, 0.34), a)
        elif t < wipe1:
            p = clamp((t - wipe0) / (wipe1 - wipe0))
            comb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            paste_center(comb, ZERO_LOCKUP, W // 2, 620, 1.0, a)
            right = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            paste_center(right, REVEAL_1400, W // 2, 620, pop_scale(t, wipe0, 0.28), a)
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).rectangle((0, 0, max(1, int(p * W)), H), fill=255)
            comb = Image.composite(right, comb, mask)
            layer.alpha_composite(comb)
            if t < wipe0 + 0.14:
                flash_a = int(70 * (1 - (t - wipe0) / 0.14) * a)
                flash = Image.new("RGBA", (W, H), ACCENT + (flash_a,))
                layer.alpha_composite(flash)
        else:
            paste_center(layer, REVEAL_1400, W // 2, 620, 1.0, a)

    # 11.04-12.72 Not in these 5 days
    if 11.00 <= t < 12.76:
        a = fade(t, 11.00, 12.76, 0.10, 0.14)
        sc = pop_scale(t, 11.00, 0.30)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["Not in these", "5 days."], W // 2, 200, f, WHITE, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 12.72-17.44 landed / 2 ghostwriting jobs
    if 12.68 <= t < 17.48:
        a = fade(t, 12.68, 17.48, 0.10, 0.14)
        if t < 15.44:
            f = font(FONT_XB, 58)
            tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            draw_multiline(tmp, ["Landed about", "a week ago."], W // 2, 180, f, WHITE, stroke=8, gap=8, anchor_y="center")
            paste_center(layer, tmp, W // 2, 600, pop_scale(t, 12.68, 0.28), a)
        else:
            f = font(FONT_XB, 64)
            tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            draw_multiline(tmp, ["2 ghostwriting", "jobs."], W // 2, 180, f, ACCENT, stroke=8, gap=8, anchor_y="center")
            paste_center(layer, tmp, W // 2, 600, pop_scale(t, 15.44, 0.28), a)

    # 17.44-21.60 held it back on purpose
    if 17.40 <= t < 21.64:
        a = fade(t, 17.40, 21.64, 0.10, 0.16)
        sc = pop_scale(t, 17.40, 0.30)
        f = font(FONT_XB, 64)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["I held it back", "on purpose."], W // 2, 200, f, WHITE, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 24.24-25.80 Blog punch (keep the Caption Kitchen still clear of pills)
    if 24.20 <= t < 25.84:
        a = fade(t, 24.20, 25.84, 0.10, 0.14)
        sc = pop_scale(t, 24.20, 0.28)
        f = font(FONT_XB, 80)
        tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
        draw_multiline(tmp, ["Blog"], W // 2, 140, f, ACCENT, stroke=8, gap=0, anchor_y="center")
        paste_center(layer, tmp, W // 2, 520, sc, a)

    # 25.80-27.80 Caption Kitchen typography over the still, then let the UI read
    if 25.76 <= t < 27.84:
        a = fade(t, 25.76, 27.84, 0.10, 0.16)
        if t < 27.10:
            sc = pop_scale(t, 25.76, 0.30)
            f = font(FONT_XB, 64)
            tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
            draw_multiline(tmp, ["Caption", "Kitchen"], W // 2, 200, f, ACCENT, stroke=8, gap=6, anchor_y="center")
            paste_center(layer, tmp, W // 2, 520, sc, a)

    # 27.80-29.48 recap pills together on the darkened bed
    if 27.76 <= t < 29.48:
        a = fade(t, 27.76, 29.48, 0.10, 0.16)
        pills = [
            (PILL_BLOG, 27.76, 540),
            (PILL_CK, 27.76, 660),
            (PILL_RULES, 27.76, 780),
        ]
        for asset, t_on, y in pills:
            lit = t >= t_on
            sc = pop_scale(t, 27.76, 0.26)
            if lit:
                sc *= pop_scale(t, t_on, 0.24)
            paste_center(layer, asset[lit], W // 2, y, sc, a)

    # 29.44-33.28 a full business
    if 29.40 <= t < 33.32:
        a = fade(t, 29.40, 33.32, 0.12, 0.16)
        sc = pop_scale(t, 29.40, 0.32)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
        draw_multiline(tmp, ["A full", "business."], W // 2, 180, f, WHITE, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 33.28-36.00 First client typography only
    if 33.24 <= t < 36.04:
        a = fade(t, 33.24, 36.04, 0.12, 0.16)
        sc = pop_scale(t, 33.24, 0.34)
        f = font(FONT_XB, 90)
        tmp = Image.new("RGBA", (W, 320), (0, 0, 0, 0))
        draw_multiline(tmp, ["First client"], W // 2, 160, f, ACCENT, stroke=10, gap=0, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 36.00-37.52 Not passive
    if 35.96 <= t < 37.56:
        a = fade(t, 35.96, 37.56, 0.10, 0.14)
        sc = pop_scale(t, 35.96, 0.28)
        f = font(FONT_XB, 80)
        tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
        draw_multiline(tmp, ["Not passive"], W // 2, 140, f, WHITE, stroke=8, gap=0, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 37.52-41.04 Every bid / Every send
    if 37.48 <= t < 41.08:
        a = fade(t, 37.48, 41.08, 0.10, 0.14)
        pills = [
            (PILL_BID, 38.72, 300, 600),
            (PILL_SEND, 39.68, 780, 600),
        ]
        for asset, t_on, x, y in pills:
            lit = t >= t_on
            sc = pop_scale(t, 37.48, 0.26)
            if lit:
                sc *= pop_scale(t, t_on, 0.24)
            paste_center(layer, asset[lit], x, y, sc, a)

    # 41.04-43.60 Not without my OK
    if 41.00 <= t < 43.64:
        a = fade(t, 41.00, 43.64, 0.10, 0.16)
        sc = pop_scale(t, 41.00, 0.32)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["Not without", "my OK"], W // 2, 200, f, ACCENT, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 46.80-48.32 Yeah, they can help (light; captions carry the question)
    if 46.76 <= t < 48.36:
        a = fade(t, 46.76, 48.36, 0.10, 0.14)
        sc = pop_scale(t, 46.76, 0.28)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
        draw_multiline(tmp, ["Yeah, they", "can help."], W // 2, 140, f, WHITE, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 48.32-50.32 You stay in charge
    if 48.28 <= t < END:
        a = fade(t, 48.28, END, 0.10, 0.16)
        sc = pop_scale(t, 48.28, 0.30)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["You stay", "in charge."], W // 2, 200, f, ACCENT, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 50.32-61.00 end card
    if t >= 50.28:
        a = fade(t, 50.28, VIDEO_DUR + 0.05, 0.16, 0.01)
        veil = Image.new("RGBA", (W, H), (11, 13, 18, int(150 * a)))
        layer.alpha_composite(veil)
        badge = make_badge("PART 5 OF 5", pad_x=28, pad_y=12, size=30)
        paste_center(layer, badge, W // 2, 430, pop_scale(t, 50.28, 0.32), a)
        # Season 2, then the grow question, then the Follow lockup
        if t >= 55.36:
            a2 = fade(t, 55.36, VIDEO_DUR + 0.05, 0.12, 0.01)
            sc = pop_scale(t, 55.36, 0.32)
            f = font(FONT_XB, 72)
            tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
            draw_multiline(tmp, ["Follow to see", "what happens next"], W // 2, 140, f, WHITE, stroke=6, gap=4, anchor_y="center")
            paste_center(layer, tmp, W // 2, 820, sc, a2)
            handle = font(FONT_B, 44)
            d = ImageDraw.Draw(layer)
            d.text((W // 2, 1180), "@thataibloke", font=handle, fill=ACCENT, anchor="mm")
        elif t >= 53.92:
            a2 = fade(t, 53.92, 55.40, 0.10, 0.12)
            sc = pop_scale(t, 53.92, 0.30)
            f = font(FONT_XB, 64)
            tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            draw_multiline(tmp, ["Can I grow it", "from here ?"], W // 2, 180, f, WHITE, stroke=8, gap=8, anchor_y="center")
            paste_center(layer, tmp, W // 2, 820, sc, a2)
            handle = font(FONT_B, 40)
            d = ImageDraw.Draw(layer)
            d.text((W // 2, 1180), "@thataibloke", font=handle, fill=ACCENT, anchor="mm")
        elif t >= 52.40:
            a2 = fade(t, 52.40, 53.96, 0.10, 0.12)
            sc = pop_scale(t, 52.40, 0.30)
            f = font(FONT_XB, 90)
            tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
            draw_multiline(tmp, ["Season 2"], W // 2, 140, f, ACCENT, stroke=10, gap=0, anchor_y="center")
            paste_center(layer, tmp, W // 2, 820, sc, a2)
            handle = font(FONT_B, 40)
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
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(timeline),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-v",
        "error",
        "-",
    ]
    cmd_out = [
        "ffmpeg",
        "-hide_banner",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out),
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
        "-f",
        "lavfi",
        "-i",
        "anoisesrc=d=0.16:c=pink:r=48000,highpass=f=180,lowpass=f=1400,afade=t=in:st=0:d=0.03,afade=t=out:st=0.07:d=0.09,volume=0.09",
        "-c:a",
        "pcm_s16le",
        str(whoosh),
    )
    cuts = [2.20, 4.48, 6.40, 11.04, 17.44, 24.24, 29.44, 33.28, 37.52, 43.60, 48.32, 50.32]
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
    ff(
        *inputs,
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[aout]",
        "-t",
        f"{VIDEO_DUR:.3f}",
        "-c:a",
        "pcm_s16le",
        str(audio),
    )
    return audio


def mux(picture, audio):
    final = ROOT / "part5-v1.mp4"
    ff(
        "-i",
        str(picture),
        "-i",
        str(audio),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(FPS),
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-t",
        f"{VIDEO_DUR:.3f}",
        "-movflags",
        "+faststart",
        str(final),
    )
    return final


def encode_x(final):
    out = ROOT / "part5-v1-x.mp4"
    dur = probe_dur(final)
    target_bytes = 14.0 * 1024 * 1024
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
    for pth in list(BUILD.glob("ffmpeg2pass*")) + list(Path.cwd().glob("ffmpeg2pass*")) + list(ROOT.glob("ffmpeg2pass*")):
        try:
            pth.unlink()
        except OSError:
            pass
    print("  X size", out.stat().st_size, "dur", probe_dur(out), flush=True)
    return out


def contact_sheet(final, times=None):
    out = ROOT / "part5-v1-contact.jpg"
    if times is None:
        times = [
            1.00, 5.20, 7.20, 9.40,
            11.60, 16.20, 18.40, 26.80,
            28.40, 34.80, 39.40, 42.20,
            49.20, 52.80, 54.40, 57.60,
        ]
    thumbs = []
    for i, t in enumerate(times):
        pth = QA / f"cs_{i:02d}.jpg"
        ff("-ss", f"{t:.3f}", "-i", str(final), "-frames:v", "1", "-q:v", "2", str(pth))
        thumbs.append(Image.open(pth).convert("RGB"))
    cols = 4
    n = len(times)
    rows = math.ceil(n / cols)
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw + 8, rows * th + 8), (8, 8, 10))
    for i, im in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((tw - 4, th - 4), Image.Resampling.LANCZOS), (4 + c * tw, 4 + r * th))
    sheet.save(out, quality=90)
    return out, times


def style_compare(final):
    """Side-by-side grid: Part 3, Part 4, Part 5 at matching beats."""
    out = ROOT / "style-compare.jpg"
    p3 = ROOT.parent / "part3" / "part3-v3.mp4"
    p4 = ROOT.parent / "part4" / "part4-v3.mp4"
    beats = [
        ("Hook", 1.00, 1.00, 1.00),
        ("Punch type", 4.50, 5.80, 9.40),
        ("Graphic card", 27.20, 16.20, 28.40),
        ("End card", 52.40, 56.20, 57.60),
    ]
    tw, th = 200, 356
    pad, header, label_h = 8, 48, 36
    cols, rows = 3, len(beats)
    sheet = Image.new("RGB", (cols * tw + pad * 2, header + rows * (th + label_h) + pad), (8, 8, 10))
    d = ImageDraw.Draw(sheet)
    f_h = font(FONT_XB, 18)
    f_l = font(FONT_B, 16)
    titles = ["Part 3 v3", "Part 4 v3", "Part 5 v1"]
    for i, title in enumerate(titles):
        d.text((pad + i * tw + tw // 2, 24), title, font=f_h, fill=ACCENT, anchor="mm")
    for r, (label, t3, t4, t5) in enumerate(beats):
        y = header + r * (th + label_h)
        d.text((pad + (cols * tw) // 2, y + 16), label, font=f_l, fill=MUTED, anchor="mm")
        for c, (src, tt) in enumerate(((p3, t3), (p4, t4), (final, t5))):
            tmp = QA / f"cmp_{r}_{c}.jpg"
            ff("-ss", f"{tt:.3f}", "-i", str(src), "-frames:v", "1", "-q:v", "2", str(tmp))
            im = Image.open(tmp).convert("RGB").resize((tw - 4, th - 4), Image.Resampling.LANCZOS)
            sheet.paste(im, (pad + c * tw + 2, y + label_h))
    sheet.save(out, quality=90)
    print("  style-compare", out, flush=True)
    return out


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    CLIPS.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    init_assets()
    words = load_words()
    print("words", len(words), "first", words[0], "last", words[-1], flush=True)
    # sanity: phrases match tokens
    for s, e, toks in PHRASES:
        ok = False
        for j, w in enumerate(words):
            if w["text"] == toks[0] and abs(w["start"] - s) <= 0.35:
                cand = words[j:j + len(toks)]
                if [c["text"] for c in cand] == list(toks):
                    ok = True
                    break
        if not ok:
            print("  WARN phrase mismatch", s, toks, flush=True)
    if len(sys.argv) > 1 and sys.argv[1] == "overlays-only":
        picture = composite_overlays(BUILD / "timeline.mp4", words)
        audio = build_audio()
        final = mux(picture, audio)
        sheet, times = contact_sheet(final)
        encode_x(final)
        style_compare(final)
        print("DONE", final, "dur", probe_dur(final), "sheet", sheet, flush=True)
        return
    print("== b-roll ==", flush=True)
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
    print("== style compare ==", flush=True)
    style_compare(final)
    d = probe_dur(final)
    print("DONE", final, "dur", d, "sheet", sheet, "times", [round(tt, 2) for tt in times], flush=True)


if __name__ == "__main__":
    main()

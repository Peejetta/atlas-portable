#!/usr/bin/env python3
"""Build That AI Bloke AI-agent series Part 4 v3 (1080x1920), matching Parts 1-3."""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
VIDEO_DUR = 60.00
NFRAMES = int(round(VIDEO_DUR * FPS))  # 1800

ROOT = Path("/workspace/social-butterfly/series/ai-agents/part4")
P1STOCK = Path("/tmp/p1v2/stock")
P2STOCK = Path("/tmp/p2v1/stock")
STILL = Path("/tmp/p4v3/stock")
BUILD = Path("/tmp/p4v3/build")
CLIPS = BUILD / "clips"
QA = BUILD / "qa"
FONTS = Path("/tmp/p4v3/fonts")
VOICE = ROOT / "part4-v3-voice.mp3"
WORDS = ROOT / "part4-v3-words.json"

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


# Visual change every ~1.5-2.5s. Longer beds only when a typography card needs to sit still.
# No ChatGPT phone UI. No client, money, or freelance-platform names on screen.
SEGMENTS = [
    # 0.00-2.20 hook, same opening shot as Parts 1-3
    ("s00", 0.00, 2.20, "broll", S["research"], dict(ss=1.0, focus_x=0.38, y_bias=0.78, zoom0=1.38, zoom1=1.52, dark=-0.16)),
    # 2.20-4.56 can make me a side income
    ("s01", 2.20, 2.36, "broll", S["hands"], dict(ss=1.2, focus_x=0.42, y_bias=0.50, zoom0=1.10, zoom1=1.20, dark=-0.12)),
    # 4.56-7.52 yesterday / a real job
    ("s02", 4.56, 2.96, "broll", S["hands"], dict(ss=6.0, focus_x=0.55, y_bias=0.45, zoom0=1.18, zoom1=1.30, dark=-0.14)),
    # 7.52-10.00 Caption Kitchen recap (desktop tool, Part 3 asset)
    ("s03", 7.52, 2.48, "still", S["ck_top"], dict(focus_x=0.38, y_bias=0.42, zoom0=1.00, zoom1=1.06, dark=-0.04, sat=0.95, contrast=1.05)),
    # 10.00-13.04 Caption Kitchen counts (mobile, Part 3 asset)
    ("s04", 10.00, 3.04, "still", S["ck_counts"], dict(focus_x=0.50, y_bias=0.55, zoom0=1.00, zoom1=1.06, dark=-0.02, sat=0.95, contrast=1.05)),
    # 13.04-15.50 set up a freelancer agent
    ("s05", 13.04, 2.46, "broll", S["laptop"], dict(ss=1.0, focus_x=0.50, y_bias=0.55, zoom0=1.15, zoom1=1.26, dark=-0.10)),
    # 15.50-19.68 one job title / clear goal (card bed)
    ("s06", 15.50, 4.18, "broll", S["codescr"], dict(ss=2.0, focus_x=0.28, y_bias=0.05, zoom0=1.05, zoom1=1.14, dark=-0.18, sat=0.55, contrast=1.15)),
    # 19.68-23.12 guided me / I made the accounts
    ("s07", 19.68, 3.44, "broll", S["laptop"], dict(ss=4.0, focus_x=0.50, y_bias=0.50, zoom0=1.18, zoom1=1.28, dark=-0.14)),
    # 23.12-25.52 found jobs / drafted bids
    ("s08", 23.12, 2.40, "broll", S["writing"], dict(ss=1.0, focus_x=0.50, y_bias=0.55, zoom0=1.12, zoom1=1.22, dark=-0.14, sat=0.8)),
    # 25.52-28.24 I approved every one (phone, no chat UI)
    ("s09", 25.52, 2.72, "broll", S["phoneclose"], dict(ss=2.0, focus_x=0.50, y_bias=0.45, zoom0=1.15, zoom1=1.26, dark=-0.12, sat=0.8)),
    # 28.24-32.72 That AI Bloke agent card
    ("s10", 28.24, 4.48, "broll", S["ainet"], dict(ss=1.5, focus_x=0.50, y_bias=0.50, zoom0=1.08, zoom1=1.18, dark=-0.26, sat=0.5)),
    # 32.72-36.16 building the business / thataibloke.com
    ("s11", 32.72, 3.44, "broll", S["research"], dict(ss=8.0, focus_x=0.40, y_bias=0.78, zoom0=1.36, zoom1=1.48, dark=-0.18, sat=0.7)),
    # 36.16-40.64 The basics checklist
    ("s12", 36.16, 4.48, "broll", S["ainet"], dict(ss=2.0, focus_x=0.50, y_bias=0.50, zoom0=1.10, zoom1=1.18, dark=-0.28, sat=0.5)),
    # 40.64-45.60 It drafts / you approve
    ("s13", 40.64, 4.96, "broll", S["codescr"], dict(ss=14.0, focus_x=0.28, y_bias=0.05, zoom0=1.05, zoom1=1.12, dark=-0.22, sat=0.45, contrast=1.12)),
    # 45.60-48.88 Leave a comment
    ("s14", 45.60, 3.28, "broll", S["phoneclose"], dict(ss=6.0, focus_x=0.55, y_bias=0.50, zoom0=1.18, zoom1=1.28, dark=-0.16, sat=0.75)),
    # 48.88-52.56 Did it pay off / Part 5
    ("s15", 48.88, 3.68, "broll", S["ainet"], dict(ss=0.8, focus_x=0.50, y_bias=0.50, zoom0=1.08, zoom1=1.18, dark=-0.26, sat=0.55)),
    # 52.56-60.00 end card
    ("s16", 52.56, 7.44, "end", S["ainet"], dict(ss=0.4)),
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
            out.append({"text": str(text), "start": float(start), "end": float(end)})
    return out


PHRASES = [
    (0.00, 2.48, ["Day", "4", "of", "seeing", "if", "my", "AI", "agent"]),
    (2.56, 4.28, ["can", "make", "me", "a", "side", "income."]),
    (4.56, 7.12, ["Yesterday", "I", "gave", "an", "agent", "a", "real", "job."]),
    (7.52, 9.12, ["It", "built", "Caption", "Kitchen,"]),
    (9.20, 10.48, ["a", "free", "tool", "on", "my", "site"]),
    (10.56, 12.76, ["that", "shows", "if", "your", "caption", "gets", "cut", "off."]),
    (13.04, 15.04, ["Then", "I", "set", "up", "a", "freelancer", "agent"]),
    (15.20, 17.84, ["with", "one", "job", "title", "and", "a", "clear", "goal:"]),
    (17.92, 19.28, ["find", "freelance", "work."]),
    (19.68, 22.72, ["It", "guided", "me,", "and", "I", "made", "the", "freelance", "accounts", "myself."]),
    (23.12, 25.32, ["It", "found", "jobs", "and", "drafted", "the", "bids."]),
    (25.52, 27.68, ["I", "approved", "every", "one", "before", "it", "went", "out."]),
    (28.24, 31.12, ["My", "That", "AI", "Bloke", "agent", "has", "its", "own", "job:"]),
    (31.20, 32.52, ["my", "AI", "brand."]),
    (32.72, 35.88, ["It's", "been", "building", "the", "business", "around", "thataibloke.com."]),
    (36.16, 37.12, ["The", "basics."]),
    (37.36, 40.24, ["One", "agent,", "one", "job", "title,", "a", "clear", "goal."]),
    (40.64, 41.44, ["It", "drafts."]),
    (41.84, 45.36, ["You", "approve", "anything", "that", "sends,", "spends", "or", "posts."]),
    (45.60, 47.36, ["Want", "to", "know", "more", "about", "how", "I", "set", "them", "up ?"]),
    (47.68, 48.60, ["Leave", "a", "comment."]),
    (48.88, 50.88, ["Did", "any", "of", "it", "actually", "pay", "off ?"]),
    (51.12, 52.36, ["That's", "part", "5."]),
    (52.56, 54.24, ["This", "is", "part", "4", "of", "5."]),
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


def make_badge(text="PART 4 OF 5", pad_x=22, pad_y=10, size=28):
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


def icon_search(sz=44, color=WHITE):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 30, 30), outline=color, width=3)
    d.line((24, 24, 40, 40), fill=color, width=4)
    return im


def icon_content(sz=44, color=WHITE):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 4, 38, 40), radius=5, outline=color, width=3)
    d.line((14, 14, 30, 14), fill=color, width=3)
    d.line((14, 22, 30, 22), fill=color, width=3)
    d.line((14, 30, 24, 30), fill=color, width=3)
    return im


def icon_work(sz=44, color=WHITE):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 14, 40, 40), radius=4, outline=color, width=3)
    d.rectangle((16, 8, 28, 16), outline=color, width=3)
    d.line((4, 22, 40, 22), fill=color, width=3)
    return im


def make_agent_card(title, subtitle, icon, lit=False, w=300, h=210):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fill = (28, 24, 14, 230) if lit else (20, 22, 28, 220)
    outline = ACCENT + (240,) if lit else (120, 124, 134, 160)
    d.rounded_rectangle((1, 1, w - 2, h - 2), radius=22, fill=fill, outline=outline, width=3 if lit else 2)
    ic = icon.resize((52, 52), Image.Resampling.LANCZOS)
    if lit:
        tint = Image.new("RGBA", ic.size, ACCENT + (255,))
        ic = Image.composite(tint, ic, ic.split()[-1])
    img.alpha_composite(ic, ((w - ic.width) // 2, 28))
    f1 = font(FONT_XB, 28)
    f2 = font(FONT_B, 18)
    d.text((w // 2, 108), title, font=f1, fill=ACCENT if lit else WHITE, anchor="mm")
    d.text((w // 2, 148), subtitle, font=f2, fill=MUTED, anchor="mm")
    return img


def make_day4(size=200):
    f = font(FONT_XB, size)
    tw, th = text_size(f, "DAY 4")
    img = Image.new("RGBA", (tw + 40, th + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((img.width // 2, img.height // 2), "DAY 4", font=f, fill=ACCENT, anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 180))
    return img


def make_freelancer_card():
    w, h = 960, 480
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, w - 8, h - 8), radius=36, fill=(16, 18, 24, 230), outline=ACCENT + (255,), width=5)
    f0 = font(FONT_XB, 28)
    f1 = font(FONT_XB, 56)
    d.text((w // 2, 90), "FREELANCER AGENT", font=f0, fill=ACCENT, anchor="mm")
    d.line((w // 2 - 90, 118, w // 2 + 90, 118), fill=ACCENT, width=3)
    d.text((w // 2, 230), "One job title", font=f1, fill=WHITE, anchor="mm")
    d.text((w // 2, 340), "Goal: find work", font=f1, fill=ACCENT, anchor="mm")
    return img


def make_brand_card():
    w, h = 960, 520
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, w - 8, h - 8), radius=36, fill=(16, 18, 24, 230), outline=ACCENT + (255,), width=5)
    f0 = font(FONT_XB, 28)
    f1 = font(FONT_XB, 52)
    f2 = font(FONT_XB, 36)
    d.text((w // 2, 80), "THAT AI BLOKE AGENT", font=f0, fill=ACCENT, anchor="mm")
    d.line((w // 2 - 90, 108, w // 2 + 90, 108), fill=ACCENT, width=3)
    d.text((w // 2, 210), "Own job:", font=f1, fill=WHITE, anchor="mm")
    d.text((w // 2, 290), "my AI brand", font=f1, fill=WHITE, anchor="mm")
    d.text((w // 2, 410), "thataibloke.com", font=f2, fill=ACCENT, anchor="mm")
    return img


def make_basics_card(lit=4):
    """Checklist card. lit = how many of the first four rows are gold."""
    w, h = 960, 700
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, w - 8, h - 8), radius=36, fill=(16, 18, 24, 235), outline=ACCENT + (255,), width=5)
    f0 = font(FONT_XB, 28)
    f1 = font(FONT_XB, 42)
    d.text((w // 2, 70), "THE BASICS", font=f0, fill=ACCENT, anchor="mm")
    d.line((w // 2 - 80, 98, w // 2 + 80, 98), fill=ACCENT, width=3)
    rows = ["One agent", "One job title", "A clear goal", "It drafts"]
    y = 170
    for i, label in enumerate(rows):
        on = i < lit
        col = ACCENT if on else MUTED
        box = (70, y - 28, 130, y + 28)
        d.rounded_rectangle(box, radius=10, outline=col, width=4)
        if on:
            d.line((82, y, 100, y + 16), fill=col, width=5)
            d.line((100, y + 16, 118, y - 16), fill=col, width=5)
        d.text((170, y), label, font=f1, fill=col, anchor="lm")
        y += 90
    d.text((w // 2, 600), "You approve the rest", font=font(FONT_XB, 32), fill=WHITE, anchor="mm")
    return img


def make_approve_card():
    w, h = 960, 360
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, w - 8, h - 8), radius=36, fill=(16, 18, 24, 230), outline=ACCENT + (255,), width=5)
    f0 = font(FONT_XB, 28)
    f1 = font(FONT_XB, 56)
    d.text((w // 2, 80), "I APPROVE EVERY ONE", font=f0, fill=ACCENT, anchor="mm")
    d.line((w // 2 - 90, 108, w // 2 + 90, 108), fill=ACCENT, width=3)
    d.text((w // 2, 230), "before it goes out", font=f1, fill=WHITE, anchor="mm")
    return img


BADGE = None
DAY4_210 = None
FREELANCER_CARD = None
BRAND_CARD = None
APPROVE_CARD = None
BASICS_CARDS = None


def init_assets():
    global BADGE, DAY4_210, FREELANCER_CARD, BRAND_CARD, APPROVE_CARD, BASICS_CARDS
    BADGE = make_badge()
    DAY4_210 = make_day4(210)
    FREELANCER_CARD = make_freelancer_card()
    BRAND_CARD = make_brand_card()
    APPROVE_CARD = make_approve_card()
    BASICS_CARDS = [make_basics_card(i) for i in range(5)]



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
    # Exact token slice from the aligned word list (avoid swallowing neighbour words).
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
    END = 52.56

    # persistent badge until end card
    if t >= 0.20 and t < END:
        a = fade(t, 0.20, END, 0.25, 0.20)
        paste_center(layer, BADGE, W // 2, 118, 1.0, a)

    # 0-2.20 hook: huge DAY 4 + locked hook line
    if 0.00 <= t < 2.24:
        a = fade(t, 0.00, 2.24, 0.10, 0.16)
        sc = 1.18 - 0.18 * ease_out(t / 0.40) if t < 0.40 else 1.0
        paste_center(layer, DAY4_210, W // 2, 560, sc, a)
        f = font(FONT_XB, 52)
        lines = ["Seeing if my AI agent", "can make me a side income."]
        yoff = int(20 * (1 - ease_out(min(t / 0.45, 1))))
        tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        draw_multiline(tmp, lines, W // 2, 150, f, WHITE, stroke=6, gap=10, anchor_y="center")
        paste_center(layer, tmp, W // 2, 800 + yoff, 1.0, a)

    # 2.20-4.56 a side income
    if 2.16 <= t < 4.60:
        a = fade(t, 2.16, 4.60, 0.12, 0.14)
        sc = pop_scale(t, 2.16, 0.28)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["a side", "income"], W // 2, 200, f, ACCENT, stroke=8, gap=6, anchor_y="center")
        paste_center(layer, tmp, W // 2, 560, sc, a)

    # 4.56-7.52 a real job
    if 4.52 <= t < 7.56:
        a = fade(t, 4.52, 7.56, 0.12, 0.16)
        sc = pop_scale(t, 4.52, 0.30)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        draw_multiline(tmp, ["a real job"], W // 2, 150, f, WHITE, stroke=8, gap=6, anchor_y="center")
        paste_center(layer, tmp, W // 2, 560, sc, a)

    # 7.52-10.00 Caption Kitchen punch over the recap still, then UI stays clean
    if 7.48 <= t < 10.04:
        a = fade(t, 7.48, 10.04, 0.12, 0.16)
        sc = pop_scale(t, 7.48, 0.30)
        f = font(FONT_XB, 64)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["Caption", "Kitchen"], W // 2, 200, f, ACCENT, stroke=8, gap=6, anchor_y="center")
        paste_center(layer, tmp, W // 2, 520, sc, a)
        if t >= 9.20:
            a2 = fade(t, 9.20, 10.04, 0.10, 0.14)
            f2 = font(FONT_XB, 44)
            tmp2 = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
            draw_multiline(tmp2, ["Free tool on my site"], W // 2, 80, f2, WHITE, stroke=6, gap=0, anchor_y="center")
            paste_center(layer, tmp2, W // 2, 780, 1.0, a2)

    # 13.04-19.68 freelancer agent card, then job-title / goal pills
    if 13.00 <= t < 17.00:
        a = fade(t, 13.00, 17.00, 0.12, 0.16)
        sc = pop_scale(t, 13.00, 0.34)
        paste_center(layer, FREELANCER_CARD, W // 2, 700, sc, a)
    if 16.90 <= t < 19.72:
        a = fade(t, 16.90, 19.72, 0.10, 0.14)
        pills = [
            ("ONE JOB TITLE", 15.52, 300, 600, 420),
            ("GOAL: FIND WORK", 17.92, 780, 600, 440),
        ]
        for label, t_on, x, y, width in pills:
            lit = t >= t_on
            sc = pop_scale(t, 16.90, 0.26)
            if lit:
                sc *= pop_scale(t, max(t_on, 16.90), 0.24)
            paste_center(layer, make_pill(label, lit=lit, width=width, height=90), x, y, sc, a)

    # 19.64-23.16 It guided me / I made the accounts
    if 19.64 <= t < 23.16:
        a = fade(t, 19.64, 23.16, 0.10, 0.14)
        if t < 20.96:
            f = font(FONT_XB, 64)
            tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
            draw_multiline(tmp, ["It guided me."], W // 2, 150, f, WHITE, stroke=8, gap=6, anchor_y="center")
            paste_center(layer, tmp, W // 2, 600, pop_scale(t, 19.64, 0.28), a)
        else:
            f = font(FONT_XB, 64)
            tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            draw_multiline(tmp, ["I made the", "accounts"], W // 2, 180, f, WHITE, stroke=8, gap=8, anchor_y="center")
            paste_center(layer, tmp, W // 2, 600, pop_scale(t, 20.96, 0.28), a)

    # 23.08-25.56 finds / drafts pills
    if 23.08 <= t < 25.56:
        a = fade(t, 23.08, 25.56, 0.10, 0.14)
        pills = [
            ("FINDS THE JOBS", 23.28, 300, 600, 420),
            ("DRAFTS THE BIDS", 24.32, 780, 600, 420),
        ]
        for label, t_on, x, y, width in pills:
            lit = t >= t_on
            sc = pop_scale(t, 23.08, 0.26)
            if lit:
                sc *= pop_scale(t, t_on, 0.24)
            paste_center(layer, make_pill(label, lit=lit, width=width, height=90), x, y, sc, a)

    # 25.48-28.28 I approve every one
    if 25.48 <= t < 28.28:
        a = fade(t, 25.48, 28.28, 0.10, 0.16)
        sc = pop_scale(t, 25.48, 0.34)
        paste_center(layer, APPROVE_CARD, W // 2, 700, sc, a)

    # 28.20-36.20 That AI Bloke agent card
    if 28.20 <= t < 36.20:
        a = fade(t, 28.20, 36.20, 0.12, 0.16)
        sc = pop_scale(t, 28.20, 0.34)
        paste_center(layer, BRAND_CARD, W // 2, 700, sc, a)

    # 36.16-41.84 The basics checklist
    if 36.12 <= t < 41.88:
        a = fade(t, 36.12, 41.88, 0.12, 0.16)
        lit = 0
        if t >= 37.36:
            lit = 1
        if t >= 38.32:
            lit = 2
        if t >= 39.52:
            lit = 3
        if t >= 40.64:
            lit = 4
        sc = pop_scale(t, 36.12, 0.34)
        paste_center(layer, BASICS_CARDS[lit], W // 2, 700, sc, a)

    # 41.80-45.64 You approve + sends/spends/posts pills
    if 41.80 <= t < 45.64:
        a = fade(t, 41.80, 45.64, 0.10, 0.14)
        sc = pop_scale(t, 41.80, 0.28)
        f = font(FONT_XB, 58)
        tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        draw_multiline(tmp, ["You approve", "anything"], W // 2, 150, f, WHITE, stroke=8, gap=6, anchor_y="center")
        paste_center(layer, tmp, W // 2, 520, sc, a)
        pills = [
            ("SENDS", 43.20, 250, 780, 280),
            ("SPENDS", 43.84, 540, 780, 300),
            ("POSTS", 44.64, 830, 780, 280),
        ]
        for label, t_on, x, y, width in pills:
            lit = t >= t_on
            psc = pop_scale(t, 41.80, 0.26)
            if lit:
                psc *= pop_scale(t, t_on, 0.24)
            paste_center(layer, make_pill(label, lit=lit, width=width, height=90), x, y, psc, a)

    # 45.56-48.88 Want to know more / Leave a comment
    if 45.56 <= t < 48.92:
        a = fade(t, 45.56, 48.92, 0.10, 0.16)
        if t < 47.68:
            f = font(FONT_XB, 64)
            tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            draw_multiline(tmp, ["Want to know", "more ?"], W // 2, 180, f, WHITE, stroke=8, gap=8, anchor_y="center")
            paste_center(layer, tmp, W // 2, 600, pop_scale(t, 45.56, 0.30), a)
        else:
            f = font(FONT_XB, 70)
            tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
            draw_multiline(tmp, ["Leave a", "comment."], W // 2, 140, f, ACCENT, stroke=8, gap=6, anchor_y="center")
            paste_center(layer, tmp, W // 2, 600, pop_scale(t, 47.68, 0.30), a)

    # 48.84-52.56 Did it pay off / Part 5
    if 48.84 <= t < END:
        a = fade(t, 48.84, END, 0.10, 0.16)
        if t < 51.12:
            f = font(FONT_XB, 64)
            tmp = Image.new("RGBA", (W, 360), (0, 0, 0, 0))
            draw_multiline(tmp, ["Did it", "pay off ?"], W // 2, 180, f, WHITE, stroke=8, gap=8, anchor_y="center")
            paste_center(layer, tmp, W // 2, 600, pop_scale(t, 48.84, 0.30), a)
        else:
            f = font(FONT_XB, 90)
            tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
            draw_multiline(tmp, ["Part 5"], W // 2, 140, f, ACCENT, stroke=10, gap=0, anchor_y="center")
            paste_center(layer, tmp, W // 2, 600, pop_scale(t, 51.12, 0.32), a)

    # 52.56-60.00 end card — identical layout, next part is 5
    if t >= 52.52:
        a = fade(t, 52.52, VIDEO_DUR + 0.05, 0.16, 0.01)
        veil = Image.new("RGBA", (W, H), (11, 13, 18, int(150 * a)))
        layer.alpha_composite(veil)
        badge = make_badge("PART 4 OF 5", pad_x=28, pad_y=12, size=30)
        paste_center(layer, badge, W // 2, 430, pop_scale(t, 52.52, 0.32), a)
        if t >= 54.56:
            a2 = fade(t, 54.56, VIDEO_DUR + 0.05, 0.12, 0.01)
            sc = pop_scale(t, 54.56, 0.32)
            f = font(FONT_XB, 72)
            tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
            draw_multiline(tmp, ["Follow for", "Part 5"], W // 2, 140, f, WHITE, stroke=6, gap=4, anchor_y="center")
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
    cuts = [2.20, 4.56, 7.52, 13.04, 19.68, 25.52, 28.24, 36.16, 45.60, 48.88, 52.56]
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
    final = ROOT / "part4-v3.mp4"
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
    out = ROOT / "part4-v3-x.mp4"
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
    for pth in list(BUILD.glob("ffmpeg2pass*")) + list(Path.cwd().glob("ffmpeg2pass*")) + list(ROOT.glob("ffmpeg2pass*")):
        try:
            pth.unlink()
        except OSError:
            pass
    print("  X size", out.stat().st_size, "dur", probe_dur(out), flush=True)
    return out


def contact_sheet(final, n=12):
    out = ROOT / "part4-v3-contact.jpg"
    dur = probe_dur(final)
    times = [dur * (i + 0.5) / n for i in range(n)]
    thumbs = []
    for i, t in enumerate(times):
        pth = QA / f"cs_{i:02d}.jpg"
        ff("-ss", f"{t:.3f}", "-i", str(final), "-frames:v", "1", "-q:v", "2", str(pth))
        thumbs.append(Image.open(pth).convert("RGB"))
    cols = 4
    rows = math.ceil(n / cols)
    tw, th = 270, 480
    sheet = Image.new("RGB", (cols * tw + 8, rows * th + 8), (8, 8, 10))
    for i, im in enumerate(thumbs):
        r, c = divmod(i, cols)
        sheet.paste(im.resize((tw - 4, th - 4), Image.Resampling.LANCZOS), (4 + c * tw, 4 + r * th))
    sheet.save(out, quality=90)
    return out, times


def style_compare(final):
    """Side-by-side grid: Part 1, Part 2, Part 3, Part 4 at matching beats."""
    out = ROOT / "style-compare.jpg"
    p1 = ROOT.parent / "part1" / "part1-v2.mp4"
    p2 = ROOT.parent / "part2" / "part2-v1.mp4"
    p3 = ROOT.parent / "part3" / "part3-v3.mp4"
    beats = [
        ("Hook", 1.00, 1.00, 1.00, 1.00),
        ("Punch type", 4.40, 4.40, 4.50, 5.80),
        ("Graphic card", 25.40, 16.40, 27.20, 16.20),
        ("End card", 40.20, 60.20, 52.40, 56.20),
    ]
    tw, th = 200, 356
    pad, header, label_h = 8, 48, 36
    cols, rows = 4, len(beats)
    sheet = Image.new("RGB", (cols * tw + pad * 2, header + rows * (th + label_h) + pad), (8, 8, 10))
    d = ImageDraw.Draw(sheet)
    f_h = font(FONT_XB, 18)
    f_l = font(FONT_B, 16)
    titles = ["Part 1 v2", "Part 2 v1", "Part 3 v3", "Part 4 v3"]
    for i, title in enumerate(titles):
        d.text((pad + i * tw + tw // 2, 24), title, font=f_h, fill=ACCENT, anchor="mm")
    for r, (label, t1, t2, t3, t4) in enumerate(beats):
        y = header + r * (th + label_h)
        d.text((pad + (cols * tw) // 2, y + 16), label, font=f_l, fill=MUTED, anchor="mm")
        for c, (src, tt) in enumerate(((p1, t1), (p2, t2), (p3, t3), (final, t4))):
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

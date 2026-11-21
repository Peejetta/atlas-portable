#!/usr/bin/env python3
"""Build That AI Bloke AI-agent series Part 4 v1 (1080x1920), matching Parts 1-3."""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
VIDEO_DUR = 57.00
NFRAMES = int(round(VIDEO_DUR * FPS))  # 1710

ROOT = Path("/workspace/social-butterfly/series/ai-agents/part4")
P1STOCK = Path("/tmp/p1v2/stock")
P2STOCK = Path("/tmp/p2v1/stock")
BUILD = Path("/tmp/p4v1/build")
CLIPS = BUILD / "clips"
QA = BUILD / "qa"
FONTS = Path("/tmp/p4v1/fonts")
VOICE = ROOT / "part4-v1-voice.mp3"
WORDS = ROOT / "part4-v1-words.json"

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


S = {
    "hands": P1STOCK / "typing-hands-1046.mp4",
    "laptop": P1STOCK / "typing-laptop-10822.mp4",
    "phone": P1STOCK / "phone-ai-chat-168485.mp4",
    "codescr": P1STOCK / "code-screen-14214.mp4",
    "research": P1STOCK / "research-laptop-47158.mp4",
    "phoneclose": P1STOCK / "phone-close-202987.mp4",
    "ainet": P1STOCK / "ai-network-203987.mp4",
    "freelancer": P1STOCK / "freelancer-laptop-61037.mp4",
    "writing": P2STOCK / "writing-journal-34258.mp4",
}


# Visual change every ~1.5-2.5s. Longer beds only when a typography card needs to sit still.
SEGMENTS = [
    # 0.00-2.20 hook, same opening shot as Parts 1-3
    ("s00", 0.00, 2.20, "broll", S["research"], dict(ss=1.0, focus_x=0.38, y_bias=0.78, zoom0=1.38, zoom1=1.52, dark=-0.16)),
    # 2.20-4.00 built a tool for my website
    ("s01", 2.20, 1.80, "broll", S["hands"], dict(ss=1.2, focus_x=0.42, y_bias=0.50, zoom0=1.10, zoom1=1.20, dark=-0.12)),
    # 4.00-6.50 stop it going rogue
    ("s02", 4.00, 2.50, "broll", S["hands"], dict(ss=6.0, focus_x=0.55, y_bias=0.45, zoom0=1.18, zoom1=1.30, dark=-0.14)),
    # 6.50-9.20 useful / side income
    ("s03", 6.50, 2.70, "broll", S["laptop"], dict(ss=1.0, focus_x=0.50, y_bias=0.55, zoom0=1.15, zoom1=1.26, dark=-0.10)),
    # 9.20-11.80 risky if you let it rip
    ("s04", 9.20, 2.60, "broll", S["ainet"], dict(ss=0.3, focus_x=0.50, y_bias=0.50, zoom0=1.05, zoom1=1.18, dark=-0.22, sat=0.7)),
    # 11.80-14.90 it can draft anything
    ("s05", 11.80, 3.10, "broll", S["writing"], dict(ss=1.0, focus_x=0.50, y_bias=0.55, zoom0=1.12, zoom1=1.22, dark=-0.14, sat=0.8)),
    # 14.90-17.90 sends / posts / spends
    ("s06", 14.90, 3.00, "broll", S["codescr"], dict(ss=2.0, focus_x=0.28, y_bias=0.05, zoom0=1.05, zoom1=1.14, dark=-0.18, sat=0.55, contrast=1.15)),
    # 17.90-20.80 changes live / I say so
    ("s07", 17.90, 2.90, "broll", S["phone"], dict(ss=1.0, focus_x=0.50, y_bias=0.50, zoom0=1.10, zoom1=1.20, dark=-0.16, sat=0.7)),
    # 20.80-23.80 hidden instructions (generic concept only)
    ("s08", 20.80, 3.00, "broll", S["codescr"], dict(ss=8.0, focus_x=0.28, y_bias=0.05, zoom0=1.05, zoom1=1.12, dark=-0.22, sat=0.45, contrast=1.12)),
    # 23.80-26.00 text you wouldn't notice
    ("s09", 23.80, 2.20, "broll", S["laptop"], dict(ss=4.0, focus_x=0.50, y_bias=0.50, zoom0=1.18, zoom1=1.28, dark=-0.20, sat=0.6)),
    # 26.00-30.24 ignore / flag / stick to the job
    ("s10", 26.00, 4.24, "broll", S["ainet"], dict(ss=1.5, focus_x=0.50, y_bias=0.50, zoom0=1.08, zoom1=1.18, dark=-0.26, sat=0.5)),
    # 30.24-32.80 1... 2...
    ("s11", 30.24, 2.56, "broll", S["codescr"], dict(ss=14.0, focus_x=0.28, y_bias=0.05, zoom0=1.05, zoom1=1.12, dark=-0.22, sat=0.45, contrast=1.12)),
    # 32.80-36.32 STOP / no hammering
    ("s12", 32.80, 3.52, "broll", S["codescr"], dict(ss=18.0, focus_x=0.30, y_bias=0.05, zoom0=1.08, zoom1=1.16, dark=-0.26, sat=0.4, contrast=1.10)),
    # 36.32-41.90 California headline card
    ("s13", 36.32, 5.58, "broll", S["ainet"], dict(ss=2.0, focus_x=0.50, y_bias=0.50, zoom0=1.10, zoom1=1.18, dark=-0.28, sat=0.5)),
    # 41.90-45.68 80 times / OpenAI disputes
    ("s14", 41.90, 3.78, "broll", S["ainet"], dict(ss=0.8, focus_x=0.50, y_bias=0.50, zoom0=1.08, zoom1=1.16, dark=-0.26, sat=0.55)),
    # 45.68-50.08 you stay in charge
    ("s15", 45.68, 4.40, "broll", S["research"], dict(ss=8.0, focus_x=0.40, y_bias=0.78, zoom0=1.36, zoom1=1.48, dark=-0.20, sat=0.7)),
    # 50.08-57.00 end card
    ("s16", 50.08, 6.92, "end", S["ainet"], dict(ss=0.4)),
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
    (0.00, 2.00, ["Yesterday", "my", "AI", "agent"]),
    (2.12, 3.96, ["built", "a", "tool", "for", "my", "website."]),
    (4.24, 6.00, ["Here's", "how", "I", "stop", "it", "going", "rogue."]),
    (6.56, 9.12, ["That's", "useful", "when", "you're", "trying", "to", "build", "a", "side", "income."]),
    (9.60, 11.44, ["Risky", "if", "you", "just", "let", "it", "rip."]),
    (11.84, 12.56, ["So", "I", "don't."]),
    (13.04, 14.76, ["It", "can", "draft", "anything."]),
    (14.96, 16.96, ["But", "nothing", "sends,", "posts,"]),
    (17.04, 18.80, ["spends", "or", "changes", "live"]),
    (18.96, 20.48, ["unless", "I", "say", "so."]),
    (20.80, 23.76, ["Some", "websites", "hide", "instructions", "for", "AI", "agents,"]),
    (23.84, 25.76, ["in", "text", "you", "wouldn't", "even", "notice."]),
    (26.00, 28.24, ["Mine", "ignores", "that,", "flags", "it", "to", "me,"]),
    (28.32, 29.92, ["and", "sticks", "to", "the", "job", "I", "gave", "it."]),
    (30.24, 32.32, ["If", "it", "fails", "twice", "at", "the", "same", "step,"]),
    (32.40, 33.96, ["it", "stops", "and", "tells", "me."]),
    (34.16, 35.76, ["It", "doesn't", "keep", "hammering", "away."]),
    (36.32, 38.64, ["California", "is", "suing", "OpenAI,"]),
    (38.68, 40.08, ["alleging", "its", "AI", "agents"]),
    (40.16, 43.28, ["broke", "out", "of", "testing", "at", "least", "80", "times."]),
    (43.44, 45.60, ["OpenAI", "disputes", "the", "lawsuit."]),
    (45.68, 48.40, ["I", "reckon", "if", "you're", "gonna", "let", "an", "agent", "near", "your", "stuff,"]),
    (48.48, 50.00, ["you", "stay", "in", "charge."]),
    (50.08, 52.08, ["This", "is", "part", "4", "of", "5."]),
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


def make_ok_card():
    w, h = 960, 420
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, w - 8, h - 8), radius=36, fill=(16, 18, 24, 230), outline=ACCENT + (255,), width=5)
    f0 = font(FONT_XB, 28)
    f1 = font(FONT_XB, 62)
    d.text((w // 2, 80), "NOTHING GOES LIVE", font=f0, fill=ACCENT, anchor="mm")
    d.line((w // 2 - 70, 108, w // 2 + 70, 108), fill=ACCENT, width=3)
    d.text((w // 2, 210), "Not without", font=f1, fill=WHITE, anchor="mm")
    d.text((w // 2, 300), "my OK.", font=f1, fill=ACCENT, anchor="mm")
    return img


def make_hidden_card():
    """Generic redacted-page concept. No real hidden web-page text."""
    w, h = 960, 620
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, w - 8, h - 8), radius=36, fill=(16, 18, 24, 235), outline=ACCENT + (255,), width=5)
    # Fake browser chrome with no URL text
    d.rounded_rectangle((36, 28, w - 36, 88), radius=16, fill=(11, 13, 18, 255), outline=(60, 64, 74, 200), width=2)
    for i, col in enumerate(((90, 50, 50, 220), (90, 80, 40, 220), (50, 90, 60, 220))):
        x = 60 + i * 28
        d.ellipse((x, 48, x + 18, 66), fill=col)
    d.rounded_rectangle((160, 46, w - 60, 70), radius=10, fill=(28, 30, 38, 255))
    f0 = font(FONT_XB, 28)
    f1 = font(FONT_XB, 52)
    d.text((w // 2, 150), "HIDDEN INSTRUCTIONS", font=f0, fill=ACCENT, anchor="mm")
    d.line((w // 2 - 90, 178, w // 2 + 90, 178), fill=ACCENT, width=3)
    d.text((w // 2, 240), "You wouldn't", font=f1, fill=WHITE, anchor="mm")
    d.text((w // 2, 310), "even notice", font=f1, fill=WHITE, anchor="mm")
    # Solid redaction bars only — no wording inside them
    bars = [(80, 380, 620, 422), (80, 440, 780, 482), (80, 500, 500, 542)]
    for box in bars:
        d.rounded_rectangle(box, radius=8, fill=(8, 8, 10, 255))
    return img


def make_news_card():
    """News-headline card in the series style. Labels alleged and the dispute."""
    w, h = 960, 700
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, w - 8, h - 8), radius=36, fill=(16, 18, 24, 235), outline=ACCENT + (255,), width=5)
    f_k = font(FONT_XB, 28)
    f_h = font(FONT_XB, 56)
    f_s = font(FONT_XB, 36)
    f_f = font(FONT_B, 30)
    d.text((w // 2, 70), "ALLEGED", font=f_k, fill=ACCENT, anchor="mm")
    d.line((w // 2 - 70, 98, w // 2 + 70, 98), fill=ACCENT, width=3)
    d.text((w // 2, 200), "California sues", font=f_h, fill=WHITE, anchor="mm")
    d.text((w // 2, 280), "OpenAI", font=f_h, fill=WHITE, anchor="mm")
    d.text((w // 2, 400), "Broke out of testing", font=f_s, fill=MUTED, anchor="mm")
    d.text((w // 2, 460), "80+ times", font=f_s, fill=WHITE, anchor="mm")
    d.line((80, 530, w - 80, 530), fill=(80, 84, 94, 200), width=2)
    d.text((w // 2, 600), "OpenAI disputes the lawsuit", font=f_f, fill=ACCENT, anchor="mm")
    return img


def make_step_num(n, size=220):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((8, 8, size - 8, size - 8), fill=(16, 18, 24, 230), outline=ACCENT + (255,), width=8)
    f = font(FONT_XB, 120)
    d.text((size // 2, size // 2 - 4), str(n), font=f, fill=ACCENT, anchor="mm")
    return img


BADGE = None
DAY4_210 = None
OK_CARD = None
HIDDEN_CARD = None
NEWS_CARD = None
STEP1 = None
STEP2 = None


def init_assets():
    global BADGE, DAY4_210, OK_CARD, HIDDEN_CARD, NEWS_CARD, STEP1, STEP2
    BADGE = make_badge()
    DAY4_210 = make_day4(210)
    OK_CARD = make_ok_card()
    HIDDEN_CARD = make_hidden_card()
    NEWS_CARD = make_news_card()
    STEP1 = make_step_num(1)
    STEP2 = make_step_num(2)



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
    END = 50.08

    # persistent badge until end card
    if t >= 0.20 and t < END:
        a = fade(t, 0.20, END, 0.25, 0.20)
        paste_center(layer, BADGE, W // 2, 118, 1.0, a)

    # 0-2.20 hook: huge DAY 4 + hook line
    if 0.00 <= t < 2.24:
        a = fade(t, 0.00, 2.24, 0.10, 0.16)
        sc = 1.18 - 0.18 * ease_out(t / 0.40) if t < 0.40 else 1.0
        paste_center(layer, DAY4_210, W // 2, 560, sc, a)
        f = font(FONT_XB, 52)
        lines = ["stop it", "going rogue"]
        yoff = int(20 * (1 - ease_out(min(t / 0.45, 1))))
        tmp = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
        draw_multiline(tmp, lines, W // 2, 150, f, WHITE, stroke=6, gap=10, anchor_y="center")
        paste_center(layer, tmp, W // 2, 780 + yoff, 1.0, a)

    # 2.20-4.00 built a tool
    if 2.16 <= t < 4.04:
        a = fade(t, 2.16, 4.04, 0.12, 0.12)
        sc = pop_scale(t, 2.16, 0.28)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["built a", "tool"], W // 2, 200, f, WHITE, stroke=8, gap=6, anchor_y="center")
        paste_center(layer, tmp, W // 2, 560, sc, a)

    # 4.00-6.50 stop it going rogue
    if 3.96 <= t < 6.54:
        a = fade(t, 3.96, 6.54, 0.12, 0.16)
        sc = pop_scale(t, 3.96, 0.30)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["stop it", "going rogue"], W // 2, 200, f, ACCENT, stroke=8, gap=6, anchor_y="center")
        paste_center(layer, tmp, W // 2, 560, sc, a)

    # 6.50-9.20 Useful.
    if 6.46 <= t < 9.24:
        a = fade(t, 6.46, 9.24, 0.12, 0.14)
        sc = pop_scale(t, 6.46, 0.30)
        f = font(FONT_XB, 90)
        tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
        draw_multiline(tmp, ["Useful."], W // 2, 140, f, ACCENT, stroke=8, gap=0, anchor_y="center")
        paste_center(layer, tmp, W // 2, 560, sc, a)

    # 9.20-11.80 Risky if you let it rip
    if 9.16 <= t < 11.84:
        a = fade(t, 9.16, 11.84, 0.12, 0.14)
        sc = pop_scale(t, 9.16, 0.30)
        f = font(FONT_XB, 64)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["Risky if", "you let it rip."], W // 2, 200, f, WHITE, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 11.80-14.90 It can draft anything
    if 11.76 <= t < 14.94:
        a = fade(t, 11.76, 14.94, 0.12, 0.14)
        sc = pop_scale(t, 11.76, 0.30)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["It can draft", "anything"], W // 2, 200, f, WHITE, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 560, sc, a)

    # 14.90-18.90 four approval pills
    if 14.86 <= t < 18.96:
        a = fade(t, 14.86, 18.96, 0.10, 0.14)
        pills = [
            ("SENDS", 15.52, 300, 520, 300),
            ("POSTS", 16.52, 780, 520, 300),
            ("SPENDS", 17.04, 300, 700, 300),
            ("CHANGES LIVE", 17.92, 780, 700, 420),
        ]
        for label, t_on, x, y, width in pills:
            lit = t >= t_on
            sc = pop_scale(t, 14.86, 0.26)
            if lit:
                sc *= pop_scale(t, t_on, 0.24)
            paste_center(layer, make_pill(label, lit=lit, width=width, height=90), x, y, sc, a)

    # 18.90-20.80 Not without my OK
    if 18.90 <= t < 20.84:
        a = fade(t, 18.90, 20.84, 0.10, 0.14)
        sc = pop_scale(t, 18.90, 0.34)
        paste_center(layer, OK_CARD, W // 2, 720, sc, a)

    # 20.76-26.00 hidden instructions card (generic / redacted only)
    if 20.76 <= t < 26.04:
        a = fade(t, 20.76, 26.04, 0.12, 0.16)
        sc = pop_scale(t, 20.76, 0.34)
        paste_center(layer, HIDDEN_CARD, W // 2, 700, sc, a)

    # 26.00-30.24 ignore / flag / stick
    if 25.96 <= t < 30.28:
        a = fade(t, 25.96, 30.28, 0.10, 0.14)
        pills = [
            ("IGNORE THEM", 26.36, 300, 560, 400),
            ("FLAG IT", 27.28, 780, 560, 340),
            ("STICK TO THE JOB", 28.48, 540, 740, 560),
        ]
        for label, t_on, x, y, width in pills:
            lit = t >= t_on
            sc = pop_scale(t, 25.96, 0.26)
            if lit:
                sc *= pop_scale(t, t_on, 0.24)
            paste_center(layer, make_pill(label, lit=lit, width=width, height=90), x, y, sc, a)

    # 30.20-32.80 circled 1 then 2
    if 30.20 <= t < 32.84:
        a = fade(t, 30.20, 32.84, 0.10, 0.14)
        paste_center(layer, STEP1, 360, 620, pop_scale(t, 30.64, 0.30), a)
        if t >= 30.88:
            a2 = fade(t, 30.88, 32.84, 0.08, 0.14)
            paste_center(layer, STEP2, 720, 620, pop_scale(t, 30.88, 0.30), a2)

    # 32.76-36.32 huge STOP, then no hammering
    if 32.76 <= t < 36.36:
        a = fade(t, 32.76, 36.36, 0.08, 0.16)
        sc = pop_scale(t, 32.76, 0.34)
        f = font(FONT_XB, 120)
        tmp = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
        draw_multiline(tmp, ["STOP."], W // 2, 140, f, ACCENT, stroke=10, gap=0, anchor_y="center")
        paste_center(layer, tmp, W // 2, 620, sc, a)
        if t >= 34.16:
            a2 = fade(t, 34.16, 36.36, 0.10, 0.16)
            f2 = font(FONT_XB, 48)
            tmp2 = Image.new("RGBA", (W, 240), (0, 0, 0, 0))
            draw_multiline(tmp2, ["doesn't keep", "hammering away"], W // 2, 120, f2, WHITE, stroke=7, gap=6, anchor_y="center")
            paste_center(layer, tmp2, W // 2, 860, pop_scale(t, 34.16, 0.28), a2)

    # 36.28-45.68 news headline card
    if 36.28 <= t < 45.72:
        a = fade(t, 36.28, 45.72, 0.12, 0.16)
        sc = pop_scale(t, 36.28, 0.34)
        paste_center(layer, NEWS_CARD, W // 2, 700, sc, a)

    # 45.64-50.08 You stay in charge
    if 45.64 <= t < END:
        a = fade(t, 45.64, END, 0.10, 0.16)
        sc = pop_scale(t, 45.64, 0.30)
        f = font(FONT_XB, 70)
        tmp = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
        draw_multiline(tmp, ["You stay", "in charge."], W // 2, 200, f, ACCENT, stroke=8, gap=8, anchor_y="center")
        paste_center(layer, tmp, W // 2, 600, sc, a)

    # 50.08-57.00 end card — identical layout to Parts 1-3, next part is 5
    if t >= 50.04:
        a = fade(t, 50.04, VIDEO_DUR + 0.05, 0.16, 0.01)
        veil = Image.new("RGBA", (W, H), (11, 13, 18, int(150 * a)))
        layer.alpha_composite(veil)
        badge = make_badge("PART 4 OF 5", pad_x=28, pad_y=12, size=30)
        paste_center(layer, badge, W // 2, 430, pop_scale(t, 50.04, 0.32), a)
        if t >= 52.24:
            a2 = fade(t, 52.24, VIDEO_DUR + 0.05, 0.12, 0.01)
            sc = pop_scale(t, 52.24, 0.32)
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
    cuts = [2.20, 6.50, 9.20, 14.90, 20.80, 30.24, 36.32, 50.08]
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
    final = ROOT / "part4-v1.mp4"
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
    out = ROOT / "part4-v1-x.mp4"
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
    out = ROOT / "part4-v1-contact.jpg"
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
        ("Punch type", 4.40, 4.40, 4.50, 5.20),
        ("Graphic card", 25.40, 16.40, 27.20, 22.80),
        ("End card", 40.20, 60.20, 52.40, 54.20),
    ]
    tw, th = 200, 356
    pad, header, label_h = 8, 48, 36
    cols, rows = 4, len(beats)
    sheet = Image.new("RGB", (cols * tw + pad * 2, header + rows * (th + label_h) + pad), (8, 8, 10))
    d = ImageDraw.Draw(sheet)
    f_h = font(FONT_XB, 18)
    f_l = font(FONT_B, 16)
    titles = ["Part 1 v2", "Part 2 v1", "Part 3 v3", "Part 4 v1"]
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

"""Generates src/static/og.png (1200x630). Run once, or when branding changes."""
from PIL import Image, ImageDraw, ImageFont
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W, H = 1200, 630
im = Image.new("RGB", (W, H), "#0f3d3e")
d = ImageDraw.Draw(im)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(15 + 7 * t), int(61 + 20 * t), int(62 + 17 * t)))
d.rounded_rectangle([70, 70, 150, 150], 18, fill="#ffb000")
d.line([(90, 112), (105, 128), (132, 94)], fill="#0f3d3e", width=12, joint="curve")
d.text((175, 82), "didtheagentdoit.com", font=ImageFont.truetype(R, 34), fill="#a9c7c5")
d.text((70, 200), "Did The Agent", font=ImageFont.truetype(B, 96), fill="white")
d.text((70, 305), "Do It?", font=ImageFont.truetype(B, 96), fill="#ffb000")
d.text((70, 440), "AI agents tested on 10 everyday Aussie jobs.", font=ImageFont.truetype(R, 38), fill="#d7e7e6")
d.text((70, 492), "Pass, Partial or Fail. Every month.", font=ImageFont.truetype(R, 38), fill="#d7e7e6")
x = 70
for label, bg, fg in [("PASS", "#dcf5e3", "#1a7f37"), ("PARTIAL", "#fff1c7", "#9a6700"), ("FAIL", "#fde2df", "#b42318")]:
    f = ImageFont.truetype(B, 26); w = d.textlength(label, font=f)
    d.rounded_rectangle([x, 560, x + w + 40, 604], 22, fill=bg); d.text((x + 20, 567), label, font=f, fill=fg); x += w + 60
im.save(ROOT / "src/static/og.png", optimize=True)
print("og.png written")

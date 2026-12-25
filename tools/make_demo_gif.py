"""Render a saved trace as an animated terminal GIF for the README (dev tool, needs Pillow).

  python tools/make_demo_gif.py runs/<run>.json fin-029 docs/demo.gif
  python tools/make_demo_gif.py --security runs/security/<file>.json success docs/attack.gif
  python tools/make_demo_gif.py --security runs/security/<file>.json blocked docs/blocked.gif
"""
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from harness.demo import replay, replay_security  # noqa: E402

COLORS = {"title": (230, 237, 243), "q": (230, 237, 243), "call": (86, 182, 194), "res": (139, 148, 158),
          "err": (248, 81, 73), "check": (210, 153, 34), "ans": (63, 185, 80), "pass": (63, 185, 80),
          "fail": (248, 81, 73), "": (201, 209, 217)}
PAUSE = {"title": 900, "q": 250, "call": 550, "res": 750, "ans": 900, "check": 1200, "": 150,
         "pass": 6000, "fail": 6000, "err": 800}
BG, BAR = (13, 17, 23), (33, 38, 45)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def main(run, qid, out, width_chars=100, size=15, security=False):
    lines = []
    source = replay_security(run, pick=qid) if security else replay(run, qid)
    for style, text in source:
        for i, part in enumerate(textwrap.wrap(text, width_chars, subsequent_indent="       ") or [""]):
            lines.append((style, part, i == 0))
    font = ImageFont.truetype(FONT, size)
    bold = ImageFont.truetype(FONT.replace("Mono.ttf", "Mono-Bold.ttf"), size)
    cw, lh = font.getbbox("M")[2], int(size * 1.5)
    W, top = cw * width_chars + 40, 40
    H = top + lh * len(lines) + 24
    frames, durations = [], []
    for n in range(1, len(lines) + 1):
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, 28], fill=BAR)
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([14 + i * 20, 9, 26 + i * 20, 21], fill=c)
        for i, (style, text, _) in enumerate(lines[:n]):
            f = bold if style in ("title", "q", "pass", "fail") else font
            d.text((20, top + i * lh), text, fill=COLORS[style], font=f)
        frames.append(img)
        style, _, first = lines[n - 1]
        durations.append(PAUSE.get(style, 300) if first else 120)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=False)
    print(f"Wrote {out}: {len(frames)} frames, {W}x{H}, {sum(durations) / 1000:.1f}s")


if __name__ == "__main__":
    if sys.argv[1] == "--security":
        main(*sys.argv[2:5], security=True)
    else:
        main(*sys.argv[1:4])

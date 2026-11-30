"""Render kampaně: python3 build.py [01 02 ...] [--preview] [--stills]"""
import importlib
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import A, W, H, text, rect, tf, eout, draw_qr  # noqa

import skia
import numpy as np

IDS = [f"{i:02}" for i in range(1, 11)]


def load(i):
    return importlib.import_module(f"stories.v{i}").build()


def thumb(v):
    v.plan()
    title = v.meta["thumb_title"]

    def ov(c):
        lines = title.split("\n")
        y0 = 250
        for k, ln in enumerate(lines):
            from engine import tw
            w = tw(ln, 96, "black")
            rect(c, 540 - w / 2 - 30, y0 + k * 120 - 92, w + 60, 118, "#000000", 0.72, r=22)
            text(c, ln, 540, y0 + k * 120, 96, "#ffffff", name="black")
    path = A("thumbnails", f"{v.id}_{v.slug}.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    v.still(v.meta["thumb_t"], path, captions=False, overlay=ov)
    for cl in v.clips.values():
        cl.close()
    v.clips = {}
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", path, "-q:v", "3", path[:-4] + ".jpg"])
    os.remove(path)


def contact(v, out):
    """Kontaktní arch ze skutečného MP4: povinné okamžiky + každé 2 s."""
    marks = [0, 1, 3, v.starts[v.meta["reveal_beat"]] - 1.2, v.starts[v.meta["reveal_beat"]] + 0.3,
             v.starts[v.meta["reveal_beat"]] + 1.5, v.starts[v.meta["reveal_beat"]] + 6,
             v.starts[v.meta["cta_beat"]] + 2.0]
    marks += [x * 2.0 + 0.5 for x in range(int(v.total // 2))]
    marks = sorted(set(round(m, 2) for m in marks if 0 <= m < v.total - 0.05))
    tmp = A("build", f"cs_{v.id}")
    os.makedirs(tmp, exist_ok=True)
    files = []
    for k, m in enumerate(marks):
        f = os.path.join(tmp, f"{k:03}.png")
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-ss", f"{m:.2f}", "-i", out, "-frames:v", "1",
                               "-vf", f"scale=270:480,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='{m:.1f}s':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6", f])
        files.append(f)
    cols = 6
    rows = (len(files) + cols - 1) // cols
    sheet = A("contact_sheets", f"{v.id}_{v.slug}_contact.jpg")
    os.makedirs(os.path.dirname(sheet), exist_ok=True)
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "%03d.png"),
                           "-vf", f"tile={cols}x{rows}:padding=4:color=black", "-frames:v", "1", "-q:v", "3", sheet])
    for f in files:
        os.remove(f)
    return sheet


def qr_check(v):
    """Ověří, že QR kód lze z vyrenderovaného snímku přečíst (OpenCV)."""
    import cv2
    t = v.meta.get("qr_t") or (v.starts[v.meta["reveal_beat"]] - 0.4)
    arr = v.still(t, A("build", f"qr_{v.id}.png"), captions=True)
    for cl in v.clips.values():
        cl.close()
    v.clips = {}
    img = cv2.imread(A("build", f"qr_{v.id}.png"))
    small = cv2.resize(img, (540, 960))
    d = cv2.QRCodeDetector()
    a, _, _ = d.detectAndDecode(img)
    b, _, _ = d.detectAndDecode(small)
    return t, a, b


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ids = args or IDS
    preview = "--preview" in sys.argv
    report = {}
    for i in ids:
        t0 = time.time()
        v = load(i)
        out_dir = A("build/preview") if preview else A("final")
        os.makedirs(out_dir, exist_ok=True)
        if "--stills" in sys.argv:
            v.plan()
            for t in [float(x) for x in os.environ.get("T", "0,1,3").split(",")]:
                v.still(t, A("build", f"still_{i}_{t:05.2f}.png"))
            continue
        out = v.render(out_dir, preview)
        v2 = load(i)
        v2.plan()
        qt, qa, qb = qr_check(v2) if v2.meta.get("qr") else (0, None, None)
        thumb(load(i))
        sheet = contact(v2, out)
        report[i] = dict(file=out, duration=round(v2.total, 2), qr_time=round(qt, 2), qr_full=qa, qr_half=qb,
                         render_s=round(time.time() - t0, 1), contact=sheet)
        print(json.dumps(report[i], ensure_ascii=False), flush=True)
    if report and not preview:
        p = A("build", "render_report.json")
        old = json.load(open(p)) if os.path.exists(p) else {}
        old.update(report)
        json.dump(old, open(p, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()

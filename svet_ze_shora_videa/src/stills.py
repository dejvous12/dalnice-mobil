"""Rychlá kontrola: python3 stills.py 02 [počet] -> build/grid_02.jpg (snímky rovnoměrně + časy)."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from engine import A
i = sys.argv[1]
v = importlib.import_module(f"stories.v{i}").build()
v.plan()
print({k: round(x, 2) for k, x in v.starts.items()}, "total", round(v.total, 2))
n = int(sys.argv[2]) if len(sys.argv) > 2 else 18
ts = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [v.total * k / n for k in range(n)]
ims = []
for t in ts:
    p = A("build", "tmp_still.png")
    v.still(t, p)
    im = Image.open(p).convert("RGB").resize((240, 427))
    ImageDraw.Draw(im).text((6, 6), f"{t:.1f}", fill="yellow")
    ims.append(im)
cols = 6
g = Image.new("RGB", (240 * cols, 427 * ((len(ims) + cols - 1) // cols)))
for k, im in enumerate(ims):
    g.paste(im, (240 * (k % cols), 427 * (k // cols)))
g.save(A("build", f"grid_{i}.jpg"), quality=85)
for c in v.clips.values():
    c.close()

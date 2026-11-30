"""VIDEO 07 — Stavba, která roste jako ze stavebnice."""
import math

import skia

from engine import *
from props import *
from transitions import *

PAL = dict(bg="#e9eef2", plate="#7cb518", plate2="#6a9c14", red="#e63946", yellow="#ffb703", blue="#219ebc",
           white="#f1f1f1", gray="#8d99ae", dark="#2b2d42", tree="#2d6a4f", desk="#c9a27e")
U = 66.0          # velikost jedné kostky v px
C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))


def shade(hexcol, f):
    h = hexcol.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(clamp(v * f, 0, 255)) for v in (r, g, b))


def iso(x, y, z, cx, cy, u):
    return cx + (x - y) * C30 * u, cy + (x + y) * S30 * u - z * u


def box(c, x, y, z, w, d, h, col, cx, cy, u, studs=True, a=1.0):
    p = lambda X, Y, Z: iso(X, Y, Z, cx, cy, u)
    top = [p(x, y, z + h), p(x + w, y, z + h), p(x + w, y + d, z + h), p(x, y + d, z + h)]
    left = [p(x, y + d, z), p(x + w, y + d, z), p(x + w, y + d, z + h), p(x, y + d, z + h)]
    right = [p(x + w, y, z), p(x + w, y + d, z), p(x + w, y + d, z + h), p(x + w, y, z + h)]
    poly(c, left, shade(col, 0.78), a)
    poly(c, right, shade(col, 0.62), a)
    poly(c, top, col, a)
    if studs and u > 12:
        for i in range(int(w)):
            for j in range(int(d)):
                sx, sy = p(x + i + 0.5, y + j + 0.5, z + h)
                c.drawOval(skia.Rect.MakeXYWH(sx - u * 0.28, sy - u * 0.12 - u * 0.12, u * 0.56, u * 0.3), P(shade(col, 0.85), a))
                c.drawOval(skia.Rect.MakeXYWH(sx - u * 0.28, sy - u * 0.24 - u * 0.12, u * 0.56, u * 0.3), P(shade(col, 1.12), a))


# budova: seznam kostek (x, y, z, w, d, barva) v pořadí stavby
BRICKS = []
cols = [PAL["red"], PAL["white"], PAL["yellow"], PAL["blue"], PAL["white"], PAL["red"], PAL["yellow"]]
for fl in range(7):
    for (x, y, w, d) in [(3, 3, 2, 1), (5, 3, 2, 1), (3, 4, 1, 2), (6, 4, 1, 2), (4, 4, 2, 2)]:
        if fl >= 5 and (x, y) in ((5, 3), (6, 4)):
            continue
        BRICKS.append((x, y, fl * 1.2, w, d, cols[fl]))
FLAT = [(0, 8, 10, 2, PAL["gray"]), (8, 0, 2, 8, PAL["gray"]), (0, 0, 2, 7, PAL["dark"])]
TREES = [(1, 3), (2, 6), (8.5, 9), (9.2, 3), (6, 10), (3.5, 9.5)]


def model(c, s, cx, cy, u):
    t = s.t
    tg = s.since("grow")
    n_hook = 10
    nb = len(BRICKS)
    # kolik kostek už dopadlo
    if tg < 0:
        built = n_hook - 0.45 + clamp(t / 1.6) * 2.45
    else:
        built = n_hook + 2 + (nb - n_hook - 2) * clamp(tg / s.dur("grow"))
    # podložka
    box(c, -1, -1, -0.4, 12, 12, 0.4, PAL["plate"], cx, cy, u, studs=False)
    for i in range(-1, 11):
        for j in range(-1, 11):
            sx, sy = iso(i + 0.5, j + 0.5, 0, cx, cy, u)
            c.drawOval(skia.Rect.MakeXYWH(sx - u * 0.25, sy - u * 0.2, u * 0.5, u * 0.26), P(PAL["plate2"]))
    # cesty, parkoviště, zeleň
    tr = s.since("roads")
    for k, (x, y, w, d, col) in enumerate(FLAT):
        ph = clamp((tr - k * 0.35) / 0.5) if tr > 0 else 0
        if ph <= 0:
            continue
        box(c, x, y, 3 * (1 - eout(ph)), w, d, 0.2, col, cx, cy, u, studs=False)
        if col == PAL["dark"]:
            for m in range(1, 7):
                a_, b_ = iso(x, y + m, 0.21, cx, cy, u), iso(x + w, y + m, 0.21, cx, cy, u)
                line(c, a_[0], a_[1], b_[0], b_[1], "#ffffff", 3, ph)
    # QR dílek (poslední) – místo zatím prázdné
    for i in range(int(math.ceil(built)) if built < nb else nb):
        x, y, z, w, d, col = BRICKS[i]
        frac = built - i
        drop = 0 if frac >= 1 else (1 - eout(clamp(frac)))
        box(c, x, y, z + 9 * drop, w, d, 1.2, col, cx, cy, u)
        # okna
        if frac >= 1 and col == PAL["white"]:
            a_ = iso(x + w, y + 0.3, z + 0.35, cx, cy, u)
    for k, (x, y) in enumerate(TREES):
        ph = clamp((tr - 0.8 - k * 0.15) / 0.4) if tr > 0 else 0
        if ph > 0:
            sx, sy = iso(x, y, 0, cx, cy, u)
            with tf(c, sx, sy, s=eback(ph) * u / 46):
                rect(c, -6, -30, 12, 30, "#7f5539")
                poly(c, [(-40, -30), (0, -130), (40, -30)], PAL["tree"])
                poly(c, [(0, -130), (40, -30), (0, -30)], "#1b4332")


def build_scene(c, s):
    t = s.t
    tt = s.since("table")
    k = ease(clamp(tt / 1.6)) if tt > 0 else 0
    bg(c, PAL["bg"] if k < 0.01 else PAL["bg"])
    if k > 0:
        rect(c, 0, 0, W, H, PAL["desk"], k)
        for i in range(12):
            line(c, -100, i * 180, W + 100, i * 180 + 40, "#b08968", 20, 0.5 * k)
    u = lerp(U, 28, k) * (1 + 0.04 * math.sin(t * 0.5))
    cx, cy = 540 + 30 * math.sin(t * 0.4) * (1 - k), lerp(640, 760, k)
    if k > 0:
        # hrnek a tužka = měřítko
        with tf(c, 860, lerp(2000, 1350, k)):
            c.drawOval(skia.Rect.MakeXYWH(-130, -30, 260, 90), P("#000000", 0.2, blur=10))
            rect(c, -110, -230, 220, 230, "#ffffff", r=24)
            rect(c, 100, -180, 60, 110, "#ffffff", r=30, stroke=18)
            c.drawOval(skia.Rect.MakeXYWH(-110, -260, 220, 60), P("#6f4518"))
        with tf(c, 200, lerp(-200, 1500, k), rot=-20):
            rect(c, -300, -18, 520, 36, PAL["yellow"], r=8)
    model(c, s, cx, cy, u)
    # QR dílek přilétá (rovnou čelně kvůli čitelnosti)
    tq = s.since("qr")
    if tq > 0:
        z = ease(clamp((tq - 0.6) / 1.0))
        kk = eback(clamp(tq / 0.6))
        size = lerp(200, 620, z) * kk
        cxq, cyq = lerp(760, 540, z), lerp(1250, 820, z)
        rect(c, 0, 0, W, H, "#000000", 0.35 * z)
        with tf(c, cxq, cyq, rot=lerp(25, 0, z)):
            rect(c, -size / 2 - size * 0.09 + 10, -size / 2 - size * 0.09 + 16, size * 1.18, size * 1.18, "#000000", 0.3, r=size * 0.06)
            rect(c, -size / 2 - size * 0.09, -size / 2 - size * 0.09, size * 1.18, size * 1.18, "#ffffff", r=size * 0.06)
            draw_qr(c, 0, 0, size, quiet=False)
        qr_hud(c, 540, 820, 620, clamp((tq - 1.6) / 0.3), tq - 1.6)


def reveal(c, s):
    lt = s.since("reveal")
    img = s.v.clip("rv", "v18").frame(lt)
    t_shatter_up(c, img, lt, 540, 820, 620, PAL["desk"])


def cta(c, s):
    cta_card(c, s.since("cta"), "Ukažte svůj projekt\nv celku.", "Napište a domluvte si natáčení",
             bg_img=s.v.clip("v14").frame(4.6), extra="Video a fotografie z dronu")


def build():
    beats = [
        Beat("hook", "build", 1.6, "Na prázdném pozemku se začalo stavět samo.", hl={"samo."},
             sfx=[(0.3, "brick", 0.6), (0.9, "brick", 0.6), (1.5, "brick", 0.6)]),
        Beat("grow", "build", 2.6, "Každý díl přiletěl přesně na své místo.", hl={"přesně"},
             sfx=[(0.1 + k * 0.12, "brick", 0.45) for k in range(20)]),
        Beat("roads", "build", 2.4, "Pak přibyla cesta, parkoviště a zeleň.", hl={"zeleň."},
             sfx=[(0.0, "swish", 0.5), (0.35, "swish", 0.5), (0.7, "swish", 0.5), (1.0, "pop", 0.5), (1.3, "pop", 0.5)]),
        Beat("table", "build", 2.4, "A celý areál byl najednou model na stole.", hl={"stole."},
             sfx=[(0.0, "whoosh", 0.6)]),
        Beat("qr", "build", 2.6, "Chyběl jen poslední dílek.", hl={"poslední"},
             sfx=[(0.0, "brick", 0.8), (0.6, "whoosh", 0.5), (1.6, "scan", 0.6), (1.0, "riser", 0.5)]),
        Beat("reveal", "reveal", 2.4, "Takhle vypadá skutečný areál z výšky.", hl={"skutečný"},
             sfx=[(0.0, "brick", 0.7), (0.15, "brick", 0.6), (0.3, "impact", 0.7)]),
        Beat("solar", "solar", 2.6, "Přehled celého místa, poloha i okolí.", hl={"přehled"}),
        Beat("dam", "dam", 2.8, "Fotky a video z dronu pro budovy, pozemky a areály.", hl={"areály."},
             sfx=[(0.0, "whoosh", 0.4)]),
        Beat("cta", "cta", 3.6, "Ukažte svůj projekt v celku. Napište a domluvte si natáčení.", nocap=True,
             sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"build": build_scene, "reveal": reveal,
              "solar": footage("v18", 0.3, 0.7, key="rv", offset=2.4, flash=False, chip_txt="Solární park"),
              "dam": footage("v14", 0.45, 0.55, chip_txt="Přehrada v soutěsce"), "cta": cta}
    meta = dict(reveal_beat="reveal", cta_beat="cta", thumb_t=2.6, thumb_title="KDO TO\nSTAVÍ?",
                clips={"v18": "Solární park", "v14": "Přehrada v soutěsce"},
                alt_hook="Kostky přilétaly samy. Nikdo je nestavěl.",
                post="Areál, který se poskládal sám jako ze stavebnice. Ve skutečnosti ho nejlíp ukážete shora. 🧱🚁 svetzeshora.cz",
                tags=["#dron", "#stavba", "#areal", "#leteckefoto", "#svetzeshora"])
    style = dict(bpm=120, root=62, scale="maj", prog=[0, 4, 3, 4], inst="marimba", arp=[0, 4, 7, 4, 9, 7, 4, 2])
    return Video("07", "stavba_z_legaa", "Stavba, která roste jako ze stavebnice", beats, scenes, style, PAL["yellow"], meta)

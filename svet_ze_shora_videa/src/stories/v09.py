"""VIDEO 09 — Město jako obří desková hra."""
import math

import skia

from engine import *
from props import *
from transitions import *

PAL = dict(table="#3d348b", board="#f8edeb", red="#ef476f", yellow="#ffd166", green="#06d6a0", blue="#118ab2",
           ink="#073b4c", pawn="#7209b7", road="#adb5bd", park="#95d5b2")
BX, BY, T, NC, NR = 60, 390, 120, 8, 11
TILE_COLS = [PAL["red"], PAL["yellow"], PAL["green"], PAL["blue"]]


def track():
    pts = []
    for i in range(NC):
        pts.append((i, NR - 1))
    for j in range(NR - 2, -1, -1):
        pts.append((NC - 1, j))
    for i in range(NC - 2, -1, -1):
        pts.append((i, 0))
    for j in range(1, NR - 1):
        pts.append((0, j))
    return pts


TRACK = track()
NT = len(TRACK)
BACK_TILE = 6


def tile_xy(k, shift=0.0):
    k = (k + shift) % NT
    i0 = int(k)
    f = k - i0
    a, b = TRACK[i0], TRACK[(i0 + 1) % NT]
    x = lerp(a[0], b[0], f)
    y = lerp(a[1], b[1], f)
    return BX + x * T + T / 2, BY + y * T + T / 2


BUILDINGS = [(1.3, 1.3, 1.5, 1.2, "#e76f51"), (3.2, 1.2, 1.2, 1.6, "#457b9d"), (5.0, 1.4, 1.5, 1.0, "#2a9d8f"),
             (1.4, 3.8, 1.2, 1.4, "#f4a261"), (4.8, 3.6, 1.6, 1.6, "#e63946"), (1.3, 6.4, 1.6, 1.2, "#264653"),
             (3.4, 6.0, 1.1, 1.1, "#8338ec"), (5.0, 6.3, 1.4, 1.5, "#fb8500"), (1.5, 8.2, 1.2, 1.0, "#219ebc"),
             (4.6, 8.3, 1.8, 1.0, "#6a994e")]


def board(c, s, shift=0.0, bshift=0.0, a=1.0):
    t = s.t
    shadow(c, BX + 20, BY + 28, NC * T, NR * T, a=0.45, r=30, blur=22)
    rect(c, BX - 20, BY - 20, NC * T + 40, NR * T + 40, "#ffffff", r=34)
    rect(c, BX, BY, NC * T, NR * T, PAL["board"], r=20)
    # vnitřek = město
    ix, iy = BX + T, BY + T
    rect(c, ix, iy, (NC - 2) * T, (NR - 2) * T, PAL["park"], r=10)
    for k in range(1, 3):
        rect(c, ix, iy + k * 3 * T - 30, (NC - 2) * T, 60, PAL["road"])
    rect(c, ix + 3 * T - 30, iy, 60, (NR - 2) * T, PAL["road"])
    for k, (x, y, w, h, col) in enumerate(BUILDINGS):
        dx = math.sin(bshift * 3 + k) * 60 * clamp(bshift)
        dy = math.cos(bshift * 2 + k * 1.3) * 60 * clamp(bshift)
        bx, by = ix + x * T * 0.82 + dx, iy + y * T * 0.82 + dy
        shadow(c, bx + 14, by + 16, w * T * 0.8, h * T * 0.8, a=0.3, blur=8)
        rect(c, bx, by, w * T * 0.8, h * T * 0.8, col, r=8)
        rect(c, bx + 10, by + 10, w * T * 0.8 - 20, h * T * 0.8 - 20, "#ffffff", 0.18, r=6)
    # políčka trasy
    for k in range(NT):
        x, y = tile_xy(k, shift)
        col = TILE_COLS[k % 4]
        rect(c, x - T / 2 + 6, y - T / 2 + 6, T - 12, T - 12, col, r=14)
        if k == 0:
            text(c, "START", x, y + 12, 30, "#ffffff", name="black")
        elif k == BACK_TILE:
            text(c, "ZPĚT", x, y - 4, 28, "#ffffff", name="black")
            text(c, "NA START", x, y + 26, 20, "#ffffff", name="black")
        else:
            text(c, str(k), x, y + 16, 44, "#ffffff", 0.9, name="black")


def die(c, x, y, size, face, rot=0):
    with tf(c, x, y, rot=rot):
        shadow(c, -size / 2 + 10, -size / 2 + 14, size, size, a=0.35, r=size * 0.2, blur=10)
        rect(c, -size / 2, -size / 2, size, size, "#ffffff", r=size * 0.2)
        pips = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
                5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}[face]
        for (px, py) in pips:
            circle(c, px * size * 0.26, py * size * 0.26, size * 0.09, PAL["ink"])


def pawn(c, x, y, s=1.0, hop=0.0):
    with tf(c, x, y - hop, s=s):
        c.drawOval(skia.Rect.MakeXYWH(-40, 20 + hop / s, 80, 26), P("#000000", 0.3, blur=4))
        poly(c, [(-34, 30), (34, 30), (16, -30), (-16, -30)], PAL["pawn"])
        circle(c, 0, -52, 30, PAL["pawn"])
        circle(c, -10, -62, 9, "#ffffff", 0.4)


def pawn_index(s):
    td = s.since("dice")
    ts = s.since("shift")
    if td < 0:
        return 0.0, 0.0
    if ts < 0:
        hops = clamp((td - 0.6) / 1.8) * 6
        k = int(hops)
        f = hops - k
        return min(6.0, k + ease(f)), math.sin(f * math.pi) * 70 if hops < 6 else 0
    # ZPĚT NA START
    k = clamp((ts - 1.2) / 0.9)
    return lerp(6, 0, ease(k)), math.sin(k * math.pi) * 200


def game(c, s):
    t = s.t
    ts = s.since("shift")
    tf_ = s.since("fold")
    shift = 0.0
    if ts > 0:
        shift = 0.0  # políčka se posunou: přeskupí se jen budovy a cílové pole
    bshift = clamp(ts / 1.0) if ts > 0 else 0
    bg(c, PAL["table"])
    for i in range(20):
        circle(c, (i * 211) % W, (i * 389) % H, 3, "#ffffff", 0.15)
    rot = 0.0
    fold = 0.0
    if tf_ > 0:
        rot = 90 * ease(clamp(tf_ / 1.4))
        fold = clamp((tf_ - 0.8) / 1.2)
    sc = 1.0 - 0.25 * ease(clamp(tf_ / 1.4)) if tf_ > 0 else 1.0
    tq = s.since("qr")
    if tq > 0:
        back = ease(clamp(tq / 1.0))
        rot = 90 * (1 - back)
        fold = (1 - back)
        sc = lerp(0.75, 1.0, back)
        with tf(c, 540, BY + NR * T / 2, rot=rot, s=sc):
            c.translate(-540, -(BY + NR * T / 2))
            cxm, cym = 540, BY + NR * T / 2
            k = ease(fold)
            with tf(c, cxm, cym, s=1 - 0.5 * k):
                c.translate(-cxm, -cym)
                board(c, s, 0, 1.0)
        return
    with tf(c, 540, BY + NR * T / 2, rot=rot, s=sc):
        c.translate(-540, -(BY + NR * T / 2))
        # skládání: čtyři kvadranty se stáhnou ke středu
        if fold > 0:
            cxm, cym = 540, BY + NR * T / 2
            for qx in (0, 1):
                for qy in (0, 1):
                    c.save()
                    c.clipRect(skia.Rect.MakeXYWH(BX - 30 + qx * (NC * T / 2 + 30), BY - 30 + qy * (NR * T / 2 + 30),
                                                  NC * T / 2 + 30, NR * T / 2 + 30))
                    k = ease(fold)
                    with tf(c, cxm, cym, s=1 - 0.5 * k):
                        c.translate(-cxm + (qx - 0.5) * 120 * math.sin(k * math.pi), -cym + (qy - 0.5) * 120 * math.sin(k * math.pi))
                        board(c, s, shift, bshift)
                    c.restore()
        else:
            board(c, s, shift, bshift)
        if fold < 0.3:
            pi, hop = pawn_index(s)
            x, y = tile_xy(pi)
            pawn(c, x, y, 1.0, hop)
    # kostka
    td = s.since("dice")
    if fold <= 0:
        if td < 0:
            # na začátku kostka letí vzduchem
            die(c, 760 - t * 40, 760 + 40 * math.sin(t * 5), 170, 1 + int(t * 8) % 6, rot=t * 300)
        else:
            k = eout(clamp(td / 0.6))
            die(c, lerp(700, 640, k), lerp(760, 980, k), 170 - 30 * k, 6 if td > 0.55 else 1 + int(td * 10) % 6,
                rot=(1 - k) * 200)
    # pole ZPĚT NA START – ukáže se nápis
    if 1.0 < ts < 2.4:
        with tf(c, 540, 600, s=eback(clamp((ts - 1.0) / 0.3))):
            rect(c, -330, -80, 660, 120, PAL["red"], r=30)
            text(c, "ZPÁTKY NA START!", 0, 2, 56, "#ffffff", name="black")


def front(c, s):
    bg(c, PAL["table"])
    board(c, s, 0, 1.0)


def reveal(c, s):
    lt = s.since("reveal")
    img = s.v.clip("rv", "v21").frame(lt)
    t_card_flip(c, img, lt, lambda cc: front(cc, s))


def cta(c, s):
    cta_card(c, s.since("cta"), "Podívejte se na své místo\nz úplně jiné perspektivy.", "Napište a domluvte si natáčení",
             bg_img=s.v.clip("v10").frame(9.0))


def build():
    beats = [
        Beat("hook", "game", 1.6, "Celé město se proměnilo v deskovou hru.", hl={"deskovou", "hru."}, cap_y=275,
             sfx=[(0.0, "dice", 0.6), (0.8, "pop", 0.4)]),
        Beat("dice", "game", 2.6, "Figurka hodila šestkou.", hl={"šestkou."}, cap_y=275,
             sfx=[(0.0, "dice", 0.7)] + [(0.6 + k * 0.3, "pop", 0.5) for k in range(6)]),
        Beat("shift", "game", 2.6, "Jenže budovy se posunuly. A zpátky na start!", hl={"start!"}, cap_y=275,
             sfx=[(0.0, "swish", 0.6), (1.0, "boing", 0.7), (1.3, "whoosh", 0.5)]),
        Beat("fold", "game", 2.4, "Hrací plán se začal točit a skládat.", hl={"skládat."}, cap_y=275,
             sfx=[(0.0, "whoosh", 0.5), (0.8, "fold", 0.7), (1.3, "fold", 0.7)]),
        Beat("qr", "game", 2.0, "A pak se otočil jako karta.", hl={"karta."}, cap_y=275,
             sfx=[(0.0, "fold", 0.6), (0.9, "pop", 0.6), (0.6, "riser", 0.5)]),
        Beat("reveal", "reveal", 2.2, "Na druhé straně bylo skutečné město.", hl={"skutečné"},
             sfx=[(0.0, "swish", 0.8), (0.45, "impact", 0.7)]),
        Beat("city", "city", 2.6, "Bez pravidel. Jen z nového pohledu.", hl={"nového"}),
        Beat("island", "island", 2.6, "Celé místo jako na dlani. Video a fotky z dronu.", hl={"dlani."},
             sfx=[(0.0, "whoosh", 0.4)]),
        Beat("cta", "cta", 3.6, "Podívejte se na své místo z úplně jiné perspektivy. Napište Světu ze shora.",
             nocap=True, sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"game": game, "reveal": reveal,
              "city": footage("v21", 0.1, 0.9, key="rv", offset=2.2, flash=False, chip_txt="Soumrak nad městem"),
              "island": footage("v10", 0.35, 0.65, chip_txt="Ostrov z výšky"), "cta": cta}
    meta = dict(reveal_beat="reveal", cta_beat="cta", thumb_t=0.5, thumb_title="KDO HRAJE\nS CELÝM MĚSTEM?",
                clips={"v21": "Soumrak nad městem a dálnicí", "v10": "Ostrov z výšky"},
                alt_hook="Hodil šestkou. Město se pod ním posunulo.",
                post="Město jako desková hra: hodíš šestkou a jdeš zpátky na start. 🎲 Skutečné místo ukážeme shora – svetzeshora.cz",
                tags=["#dron", "#mestoshora", "#leteckevideo", "#ceskebudejovice", "#svetzeshora"])
    style = dict(bpm=126, root=60, scale="maj", prog=[0, 3, 4, 3], inst="marimba", arp=[0, 4, 2, 4, 7, 4, 9, 7])
    return Video("09", "mesto_jako_hra", "Město jako desková hra", beats, scenes, style, PAL["yellow"], meta)

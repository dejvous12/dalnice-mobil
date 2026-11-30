"""VIDEO 08 — Svatební hosté tvoří obří obrazec."""
import math

import numpy as np
import skia

from engine import *
from props import *
from transitions import *

PAL = dict(lawn="#a7c957", lawn_light="#dff0c4", sky="#ffe5ec", pink="#f497b6", navy="#1b263b", cream="#fff1e6",
           gold="#e9c46a", arch="#ffffff", flower="#ff8fab")
GUEST_COLS = ["#1b263b", "#f497b6", "#3a5a40", "#e9c46a", "#6d597a", "#1b263b", "#c1121f", "#457b9d"]


def qr_points():
    M = qr_matrix()
    n = M.shape[0]
    size = 640
    m = size / n
    pts = [(540 - size / 2 + (j + 0.5) * m, 820 - size / 2 + (i + 0.5) * m) for i in range(n) for j in range(n) if M[i, j]]
    return np.array(pts), m


QP, QM = qr_points()
N = len(QP)
rng = np.random.default_rng(7)


def sample(inside, n, scale=380, cx=540, cy=820):
    out = []
    while len(out) < n:
        x, y = rng.uniform(-1.3, 1.3, 2)
        if inside(x, y):
            out.append((cx + x * scale, cy - y * scale))
    return np.array(out)


def order(pts, ref):
    """Seřadí body podle úhlu kolem středu, aby se hosté přesouvali plynule."""
    a = np.arctan2(pts[:, 1] - 820, pts[:, 0] - 540) + np.hypot(pts[:, 1] - 820, pts[:, 0] - 540) * 0.0005
    b = np.arctan2(ref[:, 1] - 820, ref[:, 0] - 540) + np.hypot(ref[:, 1] - 820, ref[:, 0] - 540) * 0.0005
    out = np.zeros_like(pts)
    out[np.argsort(b)] = pts[np.argsort(a)]
    return out


HEART = sample(lambda x, y: (x * x + y * y - 1) ** 3 - x * x * y ** 3 <= 0, N, 330, cy=760)
POTATO = sample(lambda x, y: (x / 1.15) ** 2 + (y / 0.72) ** 2 + 0.12 * math.sin(5 * x) * math.cos(3 * y) <= 1, N, 360)
STAR = sample(lambda x, y: math.hypot(x, y) <= 0.55 + 0.45 * abs(math.cos(2.5 * math.atan2(y, x))), N, 400)
QR_T = QP
POTATO = order(POTATO, QR_T)
HEART = order(HEART, QR_T)
STAR = order(STAR, QR_T)
COLS = [GUEST_COLS[i % len(GUEST_COLS)] for i in range(N)]
ARRIVE = rng.permutation(N)


def ground(c, s):
    t = s.t
    up = ease(s.ph("above", 1.0))
    with tf(c, 0, up * 1800):
        bg(c, PAL["sky"], "#fff7f0")
        rect(c, 0, -1800, W, 1800, PAL["sky"])
        c.translate(540, 1300)
        c.scale(1.3, 1.3)
        c.translate(-540, -1300)
        for i in range(3):
            cloud(c, (100 + i * 400 + t * 20) % 1300 - 100, 330 + i * 60, 0.9, "#ffffff", 0.9)
        rect(c, 0, 1150, W, 900, PAL["lawn"])
        # květinová brána
        pth = skia.Path()
        pth.addArc(skia.Rect.MakeXYWH(620, 650, 340, 400), 180, 180)
        c.drawPath(pth, P(PAL["arch"], stroke=26))
        line(c, 633, 850, 633, 1160, PAL["arch"], 26)
        line(c, 947, 850, 947, 1160, PAL["arch"], 26)
        for k in range(14):
            a = math.radians(180 + k * 180 / 13)
            circle(c, 790 + 170 * math.cos(a), 850 + 200 * math.sin(a), 22, [PAL["flower"], "#ffffff", PAL["gold"]][k % 3])
        # hosté (z boku) – hýbou se a drží za ruce
        for k in range(11):
            x = 90 + k * 92
            y = 1420 + (k % 2) * 40
            bob = math.sin(t * 5 + k) * 6
            col = GUEST_COLS[k % len(GUEST_COLS)]
            arm = 200 if s.since("side") < 0 else 160 + 20 * math.sin(t * 4 + k)
            person(c, x, y + bob, 0.95, body=col, arm_l=arm, arm_r=-20 if s.since("side") > 0 else 330,
                   hair=["#3b2a20", "#e0a458", "#222222"][k % 3])
        # fotograf na štaflích
        with tf(c, 270, 1150):
            for sx in (-50, 50):
                line(c, sx, 0, sx * 0.4, -380, "#adb5bd", 12)
            for k in range(5):
                line(c, -44 + k * 6, -60 - k * 70, 44 - k * 6, -60 - k * 70, "#adb5bd", 8)
            person(c, 0, -380, 0.9, body="#212529", arm_l=300, arm_r=330, head_tilt=10)
            # megafon
            with tf(c, 60, -515, rot=-15):
                poly(c, [(0, -14), (70, -40), (70, 40), (0, 14)], PAL["gold"])
            if t % 1.2 < 0.8 and s.since("side") < 0:
                with tf(c, 220, -600, s=eback(clamp((t % 1.2) / 0.25))):
                    rect(c, -120, -60, 240, 100, "#ffffff", r=30)
                    text(c, "SRDCE!", 0, 10, 52, "#c1121f", name="black")
        if s.since("side") > 0.6:
            with tf(c, 540, 1000, s=eback(clamp((s.since("side") - 0.6) / 0.3))):
                rect(c, -150, -70, 300, 100, "#ffffff", r=30)
                text(c, "PARÁDA!", 0, 0, 52, "#2b9348", name="black")
    if up > 0:
        with tf(c, 0, -(1 - up) * H):
            aerial(c, s)


def guest_positions(s):
    """Plynulé přesuny mezi tvary: srdce -> brambora -> hvězda -> QR."""
    ta = s.since("above")
    tm = s.since("more")
    tq = s.since("qr")
    pos = POTATO.copy()
    if tm > 0:
        k = clamp(tm / s.dur("more"))
        pos = POTATO + (STAR - POTATO) * ease(clamp(k * 1.6)) if k < 0.62 else STAR + (HEART * 0 + STAR - STAR)
        if k >= 0.62:
            pos = STAR.copy()
    if tq > 0:
        pos = STAR + (QR_T - STAR) * ease(clamp(tq / 1.3))
    return pos


def aerial(c, s):
    t = s.t
    tq = s.since("qr")
    qk = ease(clamp(tq / 1.3)) if tq > 0 else 0
    bg(c, PAL["lawn"])
    rect(c, 0, 0, W, H, PAL["lawn_light"], qk)
    # tráva – pruhy od sekačky
    for k in range(10):
        rect(c, 0, k * 200, W, 100, "#ffffff", 0.06 * (1 - qk))
    # stolky a brána shora (mizí, jak kamera stoupá)
    zoom_out = clamp(s.since("more") / 2.0) if s.since("more") > 0 else 0
    if qk < 1:
        for (x, y) in [(170, 300), (900, 300), (160, 1500), (920, 1520)]:
            rr = 80 * (1 - 0.4 * zoom_out)
            for k in range(6):
                a_ = k * math.pi / 3
                circle(c, x + math.cos(a_) * rr * 1.35, y + math.sin(a_) * rr * 1.35, rr * 0.25, "#c9ada7", 1 - qk)
            circle(c, x, y, rr, "#ffffff", 1 - qk)
            circle(c, x, y, rr * 0.25, PAL["flower"], 1 - qk)
        pth = skia.Path()
        pth.addArc(skia.Rect.MakeXYWH(380, 1380, 320, 120), 180, 180)
        c.drawPath(pth, P("#ffffff", 1 - qk, stroke=20))
    pos = guest_positions(s)
    # kolik hostů je vidět (další přicházejí)
    tm = s.since("more")
    visible = int(N * (0.45 + 0.55 * clamp(tm / 1.5))) if tm > 0 else int(N * 0.45)
    r = lerp(18, 12, zoom_out)
    for idx in range(N):
        if ARRIVE[idx] >= visible and tq <= 0:
            continue
        x, y = pos[idx]
        if qk > 0:
            col = "#111d2c" if qk > 0.5 else COLS[idx]
            rr = lerp(r, QM * 0.62, qk)
            c.drawRoundRect(skia.Rect.MakeXYWH(x - rr, y - rr, 2 * rr, 2 * rr), rr * lerp(1, 0.25, qk), rr * lerp(1, 0.25, qk), P(col))
        else:
            circle(c, x + 3, y + 4, r, "#000000", 0.2)
            circle(c, x, y, r, COLS[idx])
            circle(c, x, y - r * 0.3, r * 0.45, "#f2c6a0")
    # brambora – vtip
    pa = s.since("potato")
    if 0 < pa and s.since("more") < 0.3:
        with tf(c, 860, 400, s=eback(clamp(pa / 0.4)), rot=12):
            c.drawOval(skia.Rect.MakeXYWH(-120, -75, 240, 150), P("#c08552"))
            for (dx, dy) in [(-50, -20), (20, 25), (60, -30)]:
                circle(c, dx, dy, 7, "#7f5539")
        text(c, "=", 700, 430, 90, "#1b263b", clamp(pa / 0.3), name="black")
    if tq > 1.3:
        qr_hud(c, 540, 820, 640, clamp((tq - 1.3) / 0.4), tq - 1.3)


def reveal(c, s):
    """Hosté (tečky) se zvětší v kruhová okna do skutečného záběru."""
    lt = s.since("reveal")
    img = s.v.clip("rv", "v12").frame(lt)
    rect(c, 0, 0, W, H, PAL["lawn_light"])
    g = ein(clamp(lt / 1.1))
    path = skia.Path()
    for (x, y) in QR_T:
        rr = QM * 0.62 + g * 260
        path.addCircle(x, y, rr)
    for (x, y) in QR_T[::3]:
        c.drawRoundRect(skia.Rect.MakeXYWH(x - QM * 0.31, y - QM * 0.31, QM * 0.62, QM * 0.62), 4, 4, P("#111d2c", 1 - g))
    c.save()
    c.clipPath(path, skia.ClipOp.kIntersect, True)
    draw_cover(c, img, zoom=1.15 - 0.05 * g, grade=grade_filter())
    c.restore()
    if lt > 1.0:
        draw_cover(c, img, zoom=1.1, grade=grade_filter(), a=ease((lt - 1.0) / 0.3))


def cta(c, s):
    cta_card(c, s.since("cta"), "Zachyťte svou akci z pohledu,\nkterý ze země neuvidíte.", "Napište a domluvte si natáčení",
             bg_img=s.v.clip("v17").frame(9.5))


def build():
    beats = [
        Beat("hook", "ground", 1.6, "Svatební hosté měli vytvořit obří srdce.", hl={"srdce."}, cap_y=640,
             sfx=[(0.0, "crowd", 0.5), (0.3, "pop", 0.4), (1.0, "pop", 0.4)]),
        Beat("side", "ground", 1.8, "Ze země to vypadalo skvěle.", hl={"skvěle."}, cap_y=640,
             sfx=[(0.6, "ding", 0.5), (0.0, "crowd", 0.4)]),
        Beat("above", "ground", 1.4, "Jenže shora...", hl={"shora..."}, sfx=[(0.0, "whoosh_up", 0.8)]),
        Beat("potato", "air", 1.8, "...to byla brambora.", hl={"brambora."}, sfx=[(0.0, "boing", 0.7), (0.4, "pop", 0.5)]),
        Beat("more", "air", 2.6, "Přišli další hosté. A tvar se pořád měnil.", hl={"měnil."},
             sfx=[(0.0, "crowd", 0.5)] + [(0.2 + k * 0.15, "step", 0.35) for k in range(10)]),
        Beat("qr", "air", 2.8, "Až se z dost velké výšky poskládali do tohohle.", hl={"tohohle."}, cap_y=1500,
             sfx=[(0.0, "whoosh", 0.5), (1.2, "ding", 0.5), (1.6, "scan", 0.6), (1.0, "riser", 0.5)]),
        Beat("reveal", "reveal", 2.2, "Z výšky vypadá každá akce jinak.", hl={"každá"},
             sfx=[(0.0, "impact", 0.8), (0.0, "whoosh_up", 0.5)]),
        Beat("moto", "moto", 2.6, "Sport, motorky i akce. Klidné záběry shora.", hl={"akce."}),
        Beat("fpv", "fpv", 2.4, "Nebo rychlé průlety FPV dronem.", hl={"fpv"}, sfx=[(0.0, "whoosh", 0.5)]),
        Beat("cta", "cta", 3.6, "Zachyťte svou akci z pohledu, který ze země neuvidíte. Napište a domluvte si natáčení.",
             nocap=True, sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"ground": ground, "air": aerial, "reveal": reveal,
              "moto": footage("v17", 0.5, 0.5, chip_txt="Motorka do kopce"),
              "fpv": footage("v16", 0.45, 0.55, chip_txt="FPV za motorkou lesem"), "cta": cta}
    meta = dict(qr=True, reveal_beat="reveal", cta_beat="cta", thumb_t=0.6, thumb_title="MĚLO TO BÝT\nSRDCE?",
                clips={"v12": "Vodní skútr", "v17": "Motorka do kopce", "v16": "FPV za motorkou lesem"},
                alt_hook="Fotograf chtěl srdce. Shora to byla brambora.",
                post="Hosté chtěli srdce. Shora to byla brambora. 🥔😅 Akce, sport a pohyb z perspektivy, kterou ze země nenatočíte – svetzeshora.cz",
                tags=["#dron", "#akce", "#fpv", "#videozdronu", "#svetzeshora"])
    style = dict(bpm=104, root=65, scale="maj", prog=[0, 5, 3, 4], inst="pluck", arp=[0, 2, 4, 5, 4, 2, 0, 4])
    return Video("08", "akce_z_vysky", "Svatební hosté a obří obrazec", beats, scenes, style, PAL["pink"], meta)

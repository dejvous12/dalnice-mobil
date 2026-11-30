"""VIDEO 06 — Turista, který ztratil horizont."""
import math

import skia

from engine import *
from props import *
from transitions import *

PAL = dict(sky="#a8dadc", sky2="#f1faee", dark="#264653", teal="#2a9d8f", sand="#e9c46a", orange="#f4a261",
           red="#e76f51", paper="#fdf0d5", ink="#6c584c", hiker="#e76f51")


def land_mountains(c, t):
    poly(c, [(-300, 1150), (150, 650), (420, 980), (700, 560), (1100, 1000), (1400, 1150)], "#577590")
    poly(c, [(700, 560), (620, 660), (760, 650)], "#ffffff", 0.9)
    poly(c, [(150, 650), (100, 720), (210, 720)], "#ffffff", 0.9)
    poly(c, [(-300, 1250), (300, 980), (800, 1120), (1400, 950), (1400, 1500), (-300, 1500)], PAL["teal"])


def land_lake(c, t):
    poly(c, [(-300, 1060), (400, 900), (900, 1000), (1400, 920), (1400, 1500), (-300, 1500)], "#6a994e")
    c.drawOval(skia.Rect.MakeXYWH(150, 1040, 800, 170), P("#48cae4"))
    for k in range(4):
        line(c, 300 + k * 120 + 30 * math.sin(t * 2 + k), 1110 + k * 18, 380 + k * 120 + 30 * math.sin(t * 2 + k),
             1110 + k * 18, "#ffffff", 5, 0.6)


def land_forest(c, t):
    poly(c, [(-300, 1150), (1400, 1050), (1400, 1500), (-300, 1500)], "#386641")
    for k in range(14):
        pine(c, -100 + k * 100, 1110 - (k % 3) * 20, 1.3 + 0.3 * (k % 2), "#1b4332")


LANDS = [land_mountains, land_lake, land_forest]


def hike(c, s):
    t = s.t
    tt = s.since("turn")
    idx = 0
    flips = 0
    if tt > 0:
        flips = min(3, int(tt / 0.75) + 1)
        idx = [0, 1, 2, 2][flips]
    tilt = (22 * math.sin(t * 1.3 - 1.2)) * (1 - s.ph("compass", 1.0))
    slide = 60 * math.sin(t * 0.9)
    big = s.since("bigmap")
    cover = ease(clamp(big / s.dur("bigmap"))) if big > 0 else 0
    bg(c, PAL["sky"], PAL["sky2"])
    with tf(c, W / 2, 1150, rot=tilt):
        c.translate(-W / 2 + slide, -1150)
        circle(c, 840, 520, 80, "#ffd166")
        for i in range(3):
            cloud(c, (200 + i * 400 + t * 25) % 1400 - 150, 420 + i * 80, 0.9, "#ffffff", 0.9)
        LANDS[idx](c, t)
        rect(c, -400, 1400, W + 800, 1000, "#5a7d4c" if idx != 2 else "#2d4a33")
    # turista (zůstává rovně, jen se naklání)
    face_dir = -1 if flips % 2 else 1
    with tf(c, 540, 1440, rot=-tilt * 0.35, s=2.0 * face_dir, sy=2.0):
        rect(c, -62, -160, 34, 80, PAL["dark"], r=10)  # batoh
        person(c, 0, 0, 1.0, body=PAL["hiker"], arm_l=140, arm_r=40, head_tilt=-6)
        # mapa v rukou
        if cover <= 0:
            rect(c, -70, -150, 140, 70, PAL["paper"], r=4)
            line(c, -50, -130, 40, -100, PAL["ink"], 3)
    # kompas nad hlavou
    ca = s.since("compass")
    if ca > 0 and s.since("qr") < 0.4:
        k = eback(clamp(ca / 0.4))
        cx, cy = 540, 860 - 20 * math.sin(t * 3)
        with tf(c, cx, cy, s=k * (1 - 0.25 * cover)):
            circle(c, 0, 0, 120, "#ffffff")
            circle(c, 0, 0, 120, PAL["dark"], stroke=14)
            for d_, l_ in (("S", -1), ("J", 1)):
                text(c, d_, 0, l_ * 88 + 14, 34, PAL["dark"], name="black")
            for n in range(4):
                ang = ca * 360 * (1.3 + 0.5 * n) * (1 if n % 2 else -1)
                with tf(c, 0, 0, rot=ang):
                    poly(c, [(0, -90), (12, 0), (0, 14), (-12, 0)], [PAL["red"], PAL["teal"], PAL["sand"], "#9b5de5"][n])
            circle(c, 0, 0, 10, PAL["dark"])
    # mapa roste přes celou obrazovku
    if big > 0:
        steps = [0, 0.55, 1.1, 1.65]
        n = sum(1 for x in steps if big >= x)
        target = [0.25, 0.5, 0.8, 1.35][n - 1]
        prev = [0.15, 0.25, 0.5, 0.8][n - 1]
        k = lerp(prev, target, eback(clamp((big - steps[n - 1]) / 0.35)))
        mw, mh = W * k * 1.1, H * k * 1.05
        with tf(c, 540, 1180 - 260 * k, rot=-4 * (1 - k)):
            shadow(c, -mw / 2 + 10, -mh / 2 + 16, mw, mh, a=0.3, blur=16)
            rect(c, -mw / 2, -mh / 2, mw, mh, PAL["paper"])
            c.save()
            c.clipRect(skia.Rect.MakeXYWH(-mw / 2, -mh / 2, mw, mh))
            c.scale(k, k)
            terrain_map(c, s, colour=s.ph("birds", 1.4))
            c.restore()
            for f in range(1, 4):
                line(c, -mw / 2 + mw * f / 4, -mh / 2, -mw / 2 + mw * f / 4, mh / 2, "#000000", 2, 0.08 * (1 - s.ph("birds", 1.0)))


def terrain_map(c, s, colour=0.0):
    """Turistická mapa (vrstevnice) -> krajina z ptačí perspektivy."""
    c.drawRect(skia.Rect.MakeXYWH(-W, -H, 2 * W, 2 * H), P(PAL["paper"]))
    if colour > 0:
        c.drawRect(skia.Rect.MakeXYWH(-W, -H, 2 * W, 2 * H), P("#6a994e", colour))
    for k in range(9):
        r = 90 + k * 70
        pth = skia.Path()
        pth.addOval(skia.Rect.MakeXYWH(-260 - r * 0.9, -420 - r * 0.55, r * 1.8, r * 1.1))
        c.drawPath(pth, P(PAL["ink"], 0.45 * (1 - colour), stroke=3))
        if colour > 0:
            c.drawPath(pth, P(["#90a955", "#4f772d", "#31572c"][k % 3], colour * 0.6, stroke=40))
    c.drawPath(path_pts([(-700, 300), (-200, 150), (100, 380), (500, 260), (900, 420)]),
               P(lerp_col("#4ea8de", colour), 1, stroke=lerp(10, 40, colour)))
    c.drawOval(skia.Rect.MakeXYWH(150, -200, 360, 220), P("#48cae4"))
    pp = P("#d00000", 0.8 * (1 - colour), stroke=6)
    pp.setPathEffect(skia.DashPathEffect.Make([20, 14], 0))
    c.drawPath(path_pts([(-500, 700), (-300, 500), (0, 560), (200, 300), (60, 0)]), pp)
    if colour > 0:
        for i in range(40):
            x = ((i * 137) % 1800) - 900
            y = ((i * 251) % 1800) - 900
            if abs(x - 330) < 220 and abs(y + 90) < 150:
                continue
            circle(c, x, y, 36, "#2d6a4f", colour)


def lerp_col(h, k):
    return h


def compass_qr(c, s):
    """Kompas přistane na mapě a jeho ciferník se otočí na QR."""
    rect(c, 0, 0, W, H, PAL["paper"])
    with tf(c, 540, 960, s=1.35):
        terrain_map(c, s, 1.0)
    qt = s.since("qr")
    drop = 1 - eout(clamp(qt / 0.5))
    with tf(c, 540, 820 - 900 * drop, s=1.0):
        circle(c, 10, 18, 420, "#000000", 0.3, blur=14)
        circle(c, 0, 0, 420, PAL["dark"])
        circle(c, 0, 0, 392, "#ffffff")
        # střelky se uklidní a zůstane jediná, která ukazuje vzhůru
        settle = ease(clamp((qt - 0.5) / 1.2))
        for n in range(4):
            if n > 0 and settle > 0.6:
                continue
            spin = qt * 300 * (n + 1) * (1 - settle)
            with tf(c, 0, 0, rot=spin, s=1 + 0.15 * settle * (n == 0)):
                poly(c, [(0, -300), (30, 0), (0, 40), (-30, 0)], [PAL["red"], PAL["teal"], PAL["sand"], "#9b5de5"][n],
                     1 - (0.6 * settle if n else 0))
        circle(c, 0, 0, 26, PAL["dark"])
        for d_, (dx, dy) in (("S", (0, -1)), ("J", (0, 1)), ("V", (1, 0)), ("Z", (-1, 0))):
            text(c, d_, dx * 340, dy * 340 + 18, 52, PAL["dark"], name="black")
        if settle > 0.95:
            text(c, "↑", 0, -430, 90, PAL["red"], (qt - 1.6) / 0.3 if qt < 1.9 else 1, name="black")


def reveal(c, s):
    lt = s.since("reveal")
    img = s.v.clip("rv", "v09").frame(lt * 0.9)
    with tf(c, 540, 960, s=1.35 + lt * 0.4):
        terrain_map(c, s, 1.0)
    t_iris(c, img, lt, 540, 820, 392, dur=1.2)


def cta(c, s):
    cta_card(c, s.since("cta"), "Některá místa vypadají\núplně jinak z výšky.", "Napište a domluvte si natáčení",
             bg_img=s.v.clip("v15").frame(4.6))


def build():
    beats = [
        Beat("hook", "hike", 1.6, "Turistovi právě utekl horizont.", hl={"horizont."}, cap_y=420,
             sfx=[(0.0, "whoosh", 0.5), (0.8, "boing", 0.4)]),
        Beat("turn", "hike", 2.4, "Otočil se. A krajina byla úplně jiná.", hl={"jiná."}, cap_y=420,
             sfx=[(0.0, "swish", 0.6), (0.75, "swish", 0.6), (1.5, "swish", 0.6)]),
        Beat("compass", "hike", 2.2, "Kompas ukazoval na všechny strany najednou.", hl={"všechny"}, cap_y=420,
             sfx=[(0.0, "pop", 0.6), (0.3, "tick", 0.5), (0.5, "tick", 0.5), (0.7, "tick", 0.5), (0.9, "tick", 0.5)]),
        Beat("bigmap", "hike", 2.3, "Tak rozložil větší mapu. A ještě větší.", hl={"větší."}, cap_y=420,
             sfx=[(0.0, "paper", 0.7), (0.55, "paper", 0.7), (1.1, "paper", 0.7), (1.65, "fold", 0.7)]),
        Beat("birds", "hike", 2.2, "Až mapa začala vypadat jako krajina z ptačí perspektivy.", hl={"ptačí"},
             sfx=[(0.0, "whoosh", 0.4)]),
        Beat("qr", "qr", 2.6, "Až kompas ukázal směr. Nahoru.", hl={"nahoru."}, cap_y=1500,
             sfx=[(0.0, "whoosh", 0.5), (0.5, "impact", 0.4), (0.7, "tick", 0.5), (1.0, "tick", 0.5), (1.6, "ding", 0.6), (0.8, "riser", 0.5)]),
        Beat("reveal", "reveal", 2.2, "Některá místa vypadají z výšky úplně jinak.", hl={"z", "výšky"},
             sfx=[(0.0, "whoosh_up", 0.8), (0.5, "impact", 0.5)]),
        Beat("mount", "mount", 2.6, "Hory, lesy, údolí i mraky pod vámi.", hl={"mraky"}),
        Beat("ridge", "ridge", 2.8, "Krajina z ptačí perspektivy. Plynulé video z dronu.", hl={"ptačí"},
             sfx=[(0.0, "whoosh", 0.4)]),
        Beat("cta", "cta", 3.6, "Některá místa vypadají z výšky úplně jinak. Napište a domluvte si natáčení.",
             nocap=True, sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"hike": hike, "qr": compass_qr, "reveal": reveal,
              "mount": footage("v08", 0.3, 0.7, chip_txt="Hory a mraky"),
              "ridge": footage("v15", 0.6, 0.4, chip_txt="Horský hřeben"), "cta": cta}
    meta = dict(reveal_beat="reveal", cta_beat="cta", thumb_t=0.4, thumb_title="KAM SE PODĚL\nHORIZONT?",
                clips={"v09": "Nad mraky", "v08": "Hory a mraky", "v15": "Horský hřeben"},
                alt_hook="Otočil se a krajina za ním byla úplně jiná.",
                post="Horizont mu utekl, kompas zešílel a mapa rostla. Až shora všechno dávalo smysl. 🧭🚁 svetzeshora.cz",
                tags=["#dron", "#krajina", "#hory", "#videozdronu", "#svetzeshora"])
    style = dict(bpm=92, root=59, scale="lyd", prog=[0, 1, 4, 5], inst="bell", arp=[0, 4, 7, 11, 7, 4, 2, 4],
                 pad_pre=True, kick_pre=False)
    return Video("06", "turista_bez_horizontu", "Turista, který ztratil horizont", beats, scenes, style, PAL["sand"], meta)

"""VIDEO 05 — Dům, který se nevešel do fotky."""
import math

import skia

from engine import *
from props import *
from transitions import *

PAL = dict(sky1="#bde0fe", sky2="#e9f5ff", grass="#8ab17d", wall="#f1e3c8", roof="#c8553d", trim="#5e503f",
           person="#3a86ff", road="#6c757d", accent="#ff006e")
GY = 1250


def big_house(c, x, y, s):
    """Velký dům; (x,y) = střed spodní hrany."""
    with tf(c, x, y, s=s):
        shadow(c, -330, -420, 660, 420, a=0.15, blur=14)
        rect(c, -330, -420, 660, 420, PAL["wall"])
        poly(c, [(-380, -420), (0, -680), (380, -420)], PAL["roof"])
        rect(c, 150, -640, 70, 140, "#8d6e63")
        for (wx, wy) in [(-260, -360), (-120, -360), (110, -360), (240, -360), (-260, -200), (200, -200)]:
            rect(c, wx - 45, wy, 90, 100, "#a2d2ff", r=6)
            rect(c, wx - 45, wy, 90, 100, PAL["trim"], r=6, stroke=6)
        rect(c, -55, -190, 110, 190, "#7f4f24", r=10)
        circle(c, 30, -95, 9, "#ffd166")
        poly(c, [(-260, -440), (0, -620), (260, -440)], "#ffffff", 0.08)


def dist(s):
    """Jak daleko už fotograf couvl (0 -> velké číslo)."""
    t = s.t
    d = 0.0
    tb, tf_, tt = s.v.starts["back"], s.v.starts["further"], s.v.starts["tiny"]
    if t > tb:
        d += 500 * ease(clamp((t - tb) / s.dur("back")))
    if t > tf_:
        d += 4200 * ease(clamp((t - tf_) / s.dur("further")))
    if t > tt:
        d += 1200 * clamp((t - tt) / s.dur("tiny"))
    return d


def house_scale(s):
    g = 1.0 + 0.00012 * dist(s)
    if s.t > s.v.starts["tiny"]:
        g *= 1 + 1.6 * ease(s.ph("tiny", s.dur("tiny")))
    return g


PROPS_ALONG = [(300, "car"), (900, "sign"), (1400, "tree"), (1900, "bench"), (2500, "sign"), (3000, "tree"),
               (3500, "bus"), (4100, "sign"), (4700, "tree"), (5300, "sign")]


def side(c, s):
    t = s.t
    d = dist(s)
    up = ease(s.ph("up", 1.1))
    with tf(c, 0, up * 1700):
        bg(c, PAL["sky1"], PAL["sky2"])
        rect(c, 0, -1800, W, 1800, PAL["sky1"])
        for i in range(3):
            cloud(c, (150 + i * 380 - d * 0.05) % 1300 - 100, 300 + i * 90, 1.0, "#ffffff", 0.9)
        c.save()
        c.translate(300, GY + 140)
        c.scale(1.35, 1.35)
        c.translate(-300, -GY)
        rect(c, -400, GY, W + 800, 900, PAL["grass"])
        rect(c, -400, GY + 120, W + 800, 110, PAL["road"])
        # dům: čím dál, tím (absurdně) větší
        hs = house_scale(s)
        hx = 760 + 120 * math.log1p(d / 800)
        big_house(c, hx, GY + 10, 0.85 * hs / (1 + d / 9000))
        # rekvizity, které míjí
        for (wd, kind) in PROPS_ALONG:
            x = 330 + (wd - d) * 0.55 + 120
            if x < -300 or x > W + 300 or wd > d + 900:
                continue
            if kind == "car":
                car_side(c, x, GY + 200, 1.0, "#ffbe0b")
            elif kind == "tree":
                tree(c, x, GY + 60, 1.6, "#52b788")
            elif kind == "bench":
                rect(c, x - 90, GY + 20, 180, 20, "#7f5539", r=6)
                rect(c, x - 80, GY + 40, 14, 50, "#7f5539")
                rect(c, x + 66, GY + 40, 14, 50, "#7f5539")
            elif kind == "bus":
                rect(c, x - 10, GY - 260, 20, 280, "#495057")
                rect(c, x - 60, GY - 300, 120, 70, "#2b9348", r=10)
                text(c, "BUS", x, GY - 250, 40, "#ffffff", name="black")
            elif kind == "sign":
                k = eback(clamp((d - wd + 700) / 300))
                with tf(c, x, GY + 40, s=k):
                    rect(c, -8, -220, 16, 220, "#adb5bd")
                    rect(c, -150, -300, 300, 90, PAL["accent"], r=12)
                    text(c, "JEŠTĚ DÁL →", 0, -240, 40, "#ffffff", name="black")
        # fotograf couvá
        step = math.sin(t * 12) if s.v.starts["back"] < t < s.v.starts["up"] else 0
        person(c, 300, GY + 290, 1.0, body=PAL["person"], arm_l=-20, arm_r=-35, leg=step, head_tilt=8)
        ph_s = 1 - 0.75 * ease(s.ph("tiny", s.dur("tiny")))
        phone(c, 375, GY + 135, 30 * ph_s + 10, 56 * ph_s + 16, rot=0)
        c.restore()
    # velký náhled displeje
    pv = 1 - ease(s.ph("up", 0.5))
    if pv > 0:
        k = 1 - 0.55 * ease(s.ph("tiny", s.dur("tiny")))
        pw, ph_ = 470 * k, 760 * k
        x0, y0 = 540 - pw / 2, 250
        with tf(c, 540, 250 + ph_ / 2, s=pv):
            c.translate(-540, -(250 + ph_ / 2))
            shadow(c, x0 + 10, y0 + 16, pw, ph_, a=0.3, r=60, blur=18)
            rect(c, x0 - 18, y0 - 18, pw + 36, ph_ + 36, "#111111", r=64 * k)
            c.save()
            c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y0, pw, ph_), 46 * k, 46 * k), True)
            rect(c, x0, y0, pw, ph_, PAL["sky1"])
            # co je vidět ve foťáku: vždycky jen kus domu
            frac = clamp(0.27 + 0.05 * math.log1p(dist(s) / 300), 0, 0.5)
            hs_ = pw / (660 * frac)
            big_house(c, 540, y0 + ph_ * 0.5 + 190 * hs_ * 0.9, hs_ * 0.9)
            rect(c, x0, y0 + ph_ - 90 * k, pw, 90 * k, "#000000", 0.35)
            circle(c, 540, y0 + ph_ - 45 * k, 30 * k, "#ffffff")
            c.restore()
            text(c, "NEVEJDE SE", 540, y0 + 70 * k, 44 * k, PAL["accent"], 0.9 if s.t % 0.8 < 0.55 else 0.4, name="black")
    if up > 0:
        with tf(c, 0, (1 - up) * -H):
            top(c, s)


def top(c, s):
    rect(c, 0, 0, W, H, "#7fb069")
    # pozemek (hranice)
    pp = P("#ffffff", 0.9, stroke=8)
    pp.setPathEffect(skia.DashPathEffect.Make([30, 20], 0))
    c.drawRect(skia.Rect.MakeXYWH(150, 330, 780, 1050), pp)
    rect(c, 0, 1460, W, 160, PAL["road"])
    rect(c, 470, 1200, 140, 270, "#ced4da")
    for (x, y) in [(220, 420), (850, 420), (230, 1250), (860, 1280), (870, 860)]:
        circle(c, x + 12, y + 14, 70, "#000000", 0.2)
        circle(c, x, y, 70, "#2d6a4f")
    rect(c, 250, 1020, 160, 100, "#48cae4", r=16)
    # dům shora
    shadow(c, 330, 520, 420, 460, a=0.3, blur=12)
    rect(c, 300, 500, 480, 500, PAL["roof"], r=8)
    poly(c, [(300, 500), (780, 500), (640, 750), (440, 750)], "#ffffff", 0.1)
    line(c, 440, 750, 640, 750, "#7f2d1f", 8)
    # cedule s QR na trávníku
    qk = s.ph("frame", 0.6, 0.4)
    with tf(c, 830, 1100, s=eback(qk)):
        rect(c, -8, 0, 16, 120, "#6c757d")
        rect(c, -95, -190, 190, 210, "#ffffff", r=12)
        draw_qr(c, 0, -85, 160, quiet=False)
    # hledáček: všechno se vejde
    fk = s.ph("frame", 0.6)
    L = 100
    for (x, y, sx, sy) in [(110, 290, 1, 1), (970, 290, -1, 1), (110, 1420, 1, -1), (970, 1420, -1, -1)]:
        line(c, x, y, x + sx * L, y, "#ffffff", 14, fk)
        line(c, x, y, x, y + sy * L, "#ffffff", 14, fk)
    if fk > 0.9 and s.since("qr") < 0:
        text(c, "VEJDE SE ✓", 540, 250, 56, "#ffffff", fk, name="black")


def air(c, s):
    z = ease(s.ph("qr", 1.1))
    sc = lerp(1, 3.9, z)
    with tf(c, W / 2, lerp(H / 2, 820, z), s=sc):
        c.translate(-lerp(W / 2, 830, z), -lerp(H / 2, 1015, z))
        top(c, s)
    if z > 0.95:
        qr_hud(c, 540, 820, 624, clamp(s.since("qr") / 0.4 - 2.5), s.since("qr") - 1.2)


def reveal(c, s):
    lt = s.since("reveal")
    img = s.v.clip("rv", "v19", 3.0).frame(max(0, lt - 0.12) if lt > 0.9 else 0)
    t_shutter(c, img, lt)


def cta(c, s):
    cta_card(c, s.since("cta"), "Potřebujete představit\nnemovitost nebo pozemek?", "Napište a domluvte si focení",
             bg_img=s.v.clip("v06").frame(9.0), extra="Letecké focení od 1 200 Kč")


def build():
    beats = [
        Beat("hook", "side", 1.6, "Chtěl vyfotit dům. Vešly se jen dveře.", hl={"dveře."}, cap_y=1450,
             sfx=[(0.0, "shutter", 0.6), (1.4, "boing", 0.4)]),
        Beat("back", "side", 1.4, "Tak couval.", hl={"couval."}, cap_y=1450,
             sfx=[(0.1 + k * 0.25, "step", 0.5) for k in range(5)]),
        Beat("further", "side", 3.4, "Přes ulici, přes park, přes půl města.", hl={"města."}, cap_y=1450,
             sfx=[(0.0, "whoosh", 0.5), (0.9, "pop", 0.5), (1.8, "pop", 0.5), (2.6, "pop", 0.5)]
             + [(k * 0.25, "step", 0.4) for k in range(13)]),
        Beat("tiny", "side", 2.2, "Telefon se zmenšoval. A dům jako by rostl.", hl={"rostl."}, cap_y=1450,
             sfx=[(0.0, "boing", 0.5), (1.0, "whoosh_up", 0.4)]),
        Beat("up", "side", 1.6, "Tak to zkusil jinak. Nahoru.", hl={"nahoru."}, cap_y=1450,
             sfx=[(0.0, "whoosh_up", 0.8)]),
        Beat("frame", "air", 2.2, "Shora se vešel celý dům i pozemek.", hl={"vešel"},
             cap_y=1560, sfx=[(0.3, "click", 0.6), (0.9, "ding", 0.5)]),
        Beat("qr", "air", 1.7, None, sfx=[(0.0, "whoosh", 0.5), (1.1, "scan", 0.6), (0.3, "riser", 0.5)]),
        Beat("reveal", "reveal", 2.2, "Cvak. A je to.", hl={"cvak."},
             sfx=[(0.0, "shutter", 0.9), (0.15, "impact", 0.6)]),
        Beat("village", "village", 3.0, "Letecké fotky budov, pozemků a areálů. Upravené, rovnou do inzerátu.",
             hl={"inzerátu."}),
        Beat("quarry", "quarry", 2.4, "Celek, který ze země nevyfotíte.", hl={"celek,"}, sfx=[(0.0, "whoosh", 0.4)]),
        Beat("cta", "cta", 3.8, "Potřebujete ukázat nemovitost nebo pozemek? Letecké focení od 1 200 korun.",
             nocap=True, sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"side": side, "air": air, "reveal": reveal,
              "village": footage("v19", 0.75, 0.35, key="rv", offset=2.1, flash=False, chip_txt="Průlet nad vesnicí"),
              "quarry": footage("v06", 0.3, 0.6, chip_txt="Areál z výšky"), "cta": cta}
    meta = dict(reveal_beat="reveal", cta_beat="cta", thumb_t=7.0, thumb_title="PROČ SE DŮM\nNEVEJDE DO FOTKY?",
                qr_t=None,
                clips={"v19": "Průlet nad vesnicí", "v06": "Lom a starý bagr"},
                alt_hook="Couval tři kilometry. Dům se do fotky pořád nevešel.",
                post="Couval přes půl města a dům se do fotky stejně nevešel. Stačilo to zkusit shora. 🏡🚁 Letecké focení nemovitostí od 1 200 Kč – svetzeshora.cz",
                tags=["#reality", "#nemovitosti", "#leteckefoceni", "#dron", "#svetzeshora"])
    style = dict(bpm=112, root=64, scale="maj", prog=[0, 3, 4, 0], inst="pluck", arp=[0, 2, 4, 2, 4, 7, 4, 2])
    return Video("05", "dum_mimo_fotku", "Dům, který se nevešel do fotky", beats, scenes, style, PAL["accent"], meta)

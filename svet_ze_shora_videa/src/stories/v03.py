"""VIDEO 03 — Hotel, který se schoval před hosty."""
import math

import skia

from engine import *
from props import *
from transitions import *

PAL = dict(sky1="#1f2a48", sky2="#e07a5f", hill1="#2a7f74", hill2="#1f5f57", hotel="#f2e8cf", roof="#3d405b",
           win="#ffd166", sign="#ef476f", guest="#118ab2", case="#ffd166", ground="#264f47")
GY = 1250


def hotel(c, x, y, s=1.0, a=1.0, lit=1.0):
    with tf(c, x, y, s=s):
        shadow(c, -150, -330, 300, 330, a=0.2, blur=12)
        rect(c, -150, -330, 300, 330, PAL["hotel"], a, r=6)
        rect(c, -170, -360, 340, 40, PAL["roof"], a, r=8)
        for r_ in range(3):
            for k in range(4):
                rect(c, -120 + k * 64, -300 + r_ * 85, 44, 52, PAL["win"], a * lit, r=6)
        rect(c, -40, -70, 80, 70, "#8d5a3b", a, r=8)
        rect(c, -110, -420, 220, 64, PAL["sign"], a, r=14)
        text(c, "HOTEL", 0, -373, 46, "#ffffff", a, name="black", spacing=4)


def hide_pos(s):
    """Kam se hotel právě schovává (x, sink 0-1)."""
    keys = [(0.0, 600, 0.0), (0.5, 600, 0.05), (1.3, 640, 0.6)]
    b = s.v.starts["hide"]
    keys += [(b, 640, 0.6), (b + 0.5, 270, 0.45), (b + 1.1, 270, 0.45), (b + 1.6, 840, 0.62), (b + 2.2, 840, 0.62),
             (b + 2.7, 540, 0.78)]
    t = s.t
    prev = keys[0]
    for k in keys:
        if k[0] <= t:
            prev = k
    nxt = next((k for k in keys if k[0] > t), keys[-1])
    if nxt is prev:
        return prev[1], prev[2], 0
    p = ease((t - prev[0]) / (nxt[0] - prev[0]))
    hop = math.sin(p * math.pi) * 160 if abs(nxt[1] - prev[1]) > 10 else 0
    return lerp(prev[1], nxt[1], p), lerp(prev[2], nxt[2], p), hop


def ground(c, s):
    t = s.t
    up = ease(s.ph("up", 1.2))
    with tf(c, 0, up * 1500):
        bg(c, PAL["sky1"], PAL["sky2"])
        rect(c, 0, -1600, W, 1600, PAL["sky1"])
        for i in range(30):
            circle(c, (i * 173) % W, (i * 97) % 700 + 60, 2.5, "#ffffff", 0.5 + 0.4 * math.sin(t * 2 + i))
        circle(c, 820, 360, 70, "#fff1d0", 0.9)
        hx, sink, hop = hide_pos(s)
        c.save()
        c.translate(540, 1150)
        c.scale(1.55, 1.55)
        c.translate(-540, -GY)
        # vzdálené kopce
        path = path_pts([(-50, 1000), (200, 880), (420, 960), (700, 840), (1130, 960), (1130, 1400), (-50, 1400)], False)
        c.drawPath(path, P(PAL["hill1"]))
        # hotel (za vším ostatním)
        hotel(c, hx, GY - 20 + sink * 360 - hop, 1.0)
        # velký kopec uprostřed
        hp_ = skia.Path()
        hp_.moveTo(140, GY + 40)
        hp_.quadTo(540, 880, 940, GY + 40)
        c.drawPath(hp_, P(PAL["hill2"]))
        # stromy vlevo, domy vpravo, keře
        for i, x in enumerate([150, 230, 320, 390]):
            tree(c, x, GY + 30, 1.5 + 0.2 * (i % 2), "#3a8f5c", sway=wobble(t, 0.5, 3, i * 0.2))
        for i, x in enumerate([740, 900]):
            house(c, x - 90, GY + 30, 180, 220 + i * 40, "#c9ada7", "#4a4e69", wins=2)
        rect(c, -300, GY + 20, W + 600, 900, PAL["ground"])
        c.drawPath(path_pts([(380, GY + 600), (300, GY + 300), (470, GY + 160), (640, GY + 40)]), P("#3c6b5f", stroke=70))
        for k in range(9):
            rect(c, 120 + k * 110, GY + 330, 10, 70, "#a98467")
        rect(c, 110, GY + 345, 900, 8, "#a98467")
        # cedule se točí
        st = s.since("signs")
        with tf(c, 470, GY + 190):
            rect(c, -8, -260, 16, 260, "#adb5bd", r=4)
            for k in range(4):
                spin = st * 360 * (0.8 + 0.35 * k) * (1 if k % 2 else -1) if st > 0 else k * 40 - 60
                ang = spin + k * 90
                with tf(c, 0, -230 + k * 52):
                    sxk = math.cos(math.radians(ang))
                    sg = 1 if sxk >= 0 else -1
                    with tf(c, 0, 0, s=sg, sy=1):
                        poly(c, [(0, -20), (150, -20), (180, 0), (150, 20), (0, 20)], [PAL["sign"], "#06d6a0", "#ffd166", "#118ab2"][k])
                    text(c, "HOTEL", 75 * sg, 11, 26, "#1b1b1b", name="black")
        # host s kufrem – smyčka zleva doprava
        lt = s.since("loop")
        if lt > 0:
            gx = ((lt * 520) % 1300) - 110
            step = math.sin(lt * 14)
        else:
            gx, step = 250, 0
        person(c, gx, GY + 250, 0.8, body=PAL["guest"], arm_l=120, arm_r=60, leg=step * (lt > 0),
               head_tilt=-8 + 10 * math.sin(t * 1.4))
        suitcase(c, gx + 70, GY + 254, 0.65, PAL["case"])
        if lt > 0:
            # počítadlo kol
            n = int((lt * 520 + 110) // 1300)
            if n > 0:
                text(c, f"znovu × {n}", 760, GY - 520, 40, "#ffffff", 0.9, name="black")
        # otazník
        qa = eback(clamp(t / 0.4))
        with tf(c, gx + 20, GY + 20 - 10 * math.sin(t * 3), s=qa * 0.75):
            circle(c, 0, 0, 52, "#ffffff")
            text(c, "?", 0, 26, 76, "#1b1b1b", name="black")
        c.restore()
    if up > 0:
        # pohled shora vyjíždí zespodu
        with tf(c, 0, (1 - up) * -H):
            top(c, s)


ROOF_X, ROOF_Y, ROOF_W, ROOF_H, ROOF_NX, ROOF_NY = 310, 690, 460, 380, 6, 5


def roof_col(i, j, on=True):
    return (PAL["win"] if (i + j) % 2 else "#ffb703") if on else ("#4a4e69" if (i + j) % 2 else "#565a7a")


TREE_TOP = [(x, y) for x in range(80, 1100, 130) for y in range(300, 1700, 140)]


def top(c, s):
    t = s.t
    rect(c, 0, 0, W, H, "#1f4f3f")
    roof = (540, 860, 420, 330)
    for i, (x, y) in enumerate(TREE_TOP):
        x2, y2 = x + (i * 37) % 60 - 30, y + (i * 53) % 60 - 30
        if abs(x2 - 540) < 300 and abs(y2 - 880) < 280:
            continue
        circle(c, x2 + 10, y2 + 14, 58, "#000000", 0.25)
        circle(c, x2, y2, 58, ["#2f7a52", "#3a8f5c", "#2a6b48"][i % 3])
    # areál: cesta, bazén
    c.drawPath(path_pts([(540, 1080), (600, 1300), (470, 1500), (560, 1700), (520, 2000)]), P("#8d8b7e", stroke=70))
    rect(c, 330, 1070, 420, 120, "#bfb7a5", r=12)
    rect(c, 640, 1090, 90, 70, "#36c5f0", r=10)
    rect(c, 300, 690, 480, 360, "#000000", 0.25, r=14)
    rq = s.ph("roofqr", 1.0)
    # střecha hotelu: dlaždice se postupně rozsvítí (pozornost na místo)
    for i in range(ROOF_NY):
        for j in range(ROOF_NX):
            x, y = ROOF_X + j * ROOF_W / ROOF_NX, ROOF_Y + i * ROOF_H / ROOF_NY
            on = rq > (i + j) / (ROOF_NX + ROOF_NY)
            rect(c, x + 2, y + 2, ROOF_W / ROOF_NX - 4, ROOF_H / ROOF_NY - 4, roof_col(i, j, on), r=6)
    if rq > 0:
        for k in range(2):
            ph = ((s.since("roofqr") * 0.7 + k * 0.5) % 1)
            rect(c, ROOF_X - 40 * ph, ROOF_Y - 40 * ph, ROOF_W + 80 * ph, ROOF_H + 80 * ph, PAL["win"], 0.8 * (1 - ph),
                 r=12, stroke=8)
    # malá tečka = host s kufrem
    gx = lerp(540, 540, 0)
    circle(c, 540, 1500 - 300 * ease(s.ph("up", 2.0)), 16, PAL["guest"])
    circle(c, 562, 1500 - 300 * ease(s.ph("up", 2.0)), 9, PAL["case"])


def top_zoom(c, s):
    """Po přeskládání střechy kamera najede na QR."""
    z = ease(s.ph("qr", 1.0))
    with tf(c, W / 2, lerp(H / 2, 1060 + 0 * z, z), s=lerp(1, 2.0, z)):
        c.translate(-W / 2, -lerp(H / 2, 880, z))
        top(c, s)


def scene_air(c, s):
    top_zoom(c, s)


def reveal(c, s):
    lt = s.since("reveal")
    img = s.v.clip("rv", "v13").frame(lt)
    top_zoom(c, s)
    # střecha v souřadnicích obrazovky (po dvojnásobném přiblížení)
    x0, y0 = (ROOF_X - 540) * 2 + 540, (ROOF_Y - 880) * 2 + 1060
    rect(c, x0, y0, ROOF_W * 2, ROOF_H * 2, "#1f4f3f")
    t_tiles_flip(c, img, lt, x0, y0, ROOF_W * 2, ROOF_H * 2, ROOF_NX, ROOF_NY, lambda i, j: roof_col(i, j))


def cta(c, s):
    cta_card(c, s.since("cta"), "Ukažte hostům víc\nnež jen pokoj.", "Napište a domluvte si natáčení",
             bg_img=s.v.clip("v11").frame(8.5), extra="Letecké focení a video pro ubytování")


def build():
    beats = [
        Beat("hook", "ground", 1.6, "Tenhle hotel se schovává před vlastním hostem.", hl={"schovává"},
             cap_y=470, sfx=[(0.0, "boing", 0.5), (0.3, "pop", 0.5)]),
        Beat("hide", "ground", 3.0, "Za stromy. Za domy. Za kopec.", hl={"kopec."},
             cap_y=470, sfx=[(0.05, "boing", 0.6), (1.15, "boing", 0.6), (2.25, "boing", 0.6)]),
        Beat("signs", "ground", 2.0, "Cedule ukazovaly na všechny strany.", hl={"všechny"},
             cap_y=470, sfx=[(0.0, "swish", 0.6), (0.4, "swish", 0.5), (0.8, "swish", 0.5)]),
        Beat("loop", "ground", 2.6, "A kufr se pořád vracel na stejné místo.", hl={"stejné"},
             cap_y=470, sfx=[(0.1 + k * 0.28, "step", 0.5) for k in range(8)]),
        Beat("up", "ground", 2.4, "Tak jsme vystoupali nad stromy.", hl={"nad", "stromy."},
             cap_y=470, sfx=[(0.0, "whoosh_up", 0.8)]),
        Beat("roofqr", "air", 2.2, "A z výšky bylo hned jasné, kde hotel je.", hl={"z", "výšky"}, cap_y=1450,
             sfx=[(0.0, "fold", 0.5), (0.5, "pop", 0.5), (1.0, "ding", 0.5)]),
        Beat("qr", "air", 1.3, None, sfx=[(0.0, "riser", 0.6)]),
        Beat("reveal", "reveal", 2.4, "Tohle je ten pravý pohled.", hl={"pravý"},
             sfx=[(0.0, "impact", 0.8), (0.0, "glitch", 0.3)]),
        Beat("hotel", "hotel", 3.0, "Poloha, okolí, bazén i atmosféra místa.", hl={"atmosféra"}),
        Beat("sea", "sea", 3.0, "Letecké fotky a video pro ubytování. Na web i na Booking.",
             hl={"ubytování."}, sfx=[(0.0, "whoosh", 0.4)]),
        Beat("cta", "cta", 3.6, "Ukažte hostům víc než jen pokoj. Napište a domluvte si natáčení.", nocap=True,
             sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"ground": ground, "air": scene_air, "reveal": reveal,
              "hotel": footage("v13", 0.6, 0.3, key="rv", offset=2.4, flash=False, chip_txt="Hotel v noci"),
              "sea": footage("v11", 0.2, 0.8, chip_txt="Okolí z výšky"), "cta": cta}
    meta = dict(reveal_beat="reveal", cta_beat="cta", thumb_t=2.2, thumb_title="KDE SE SCHOVAL\nTEN HOTEL?",
                clips={"v13": "Hotel v noci", "v11": "Západ slunce nad mořem"},
                alt_hook="Host přijel s kufrem. Hotel se před ním schoval za kopec.",
                post="Hotel, který si hraje na schovávanou. Hosté ho najdou až shora. 🏨🚁 Letecké focení a video pro ubytování – svetzeshora.cz",
                tags=["#dron", "#ubytovani", "#penzion", "#hotel", "#svetzeshora"])
    style = dict(bpm=100, root=60, scale="min", prog=[0, 5, 2, 6], inst="bell", arp=[0, 4, 2, 4, 7, 4, 2, 4])
    return Video("03", "hotel_ktery_se_schoval", "Hotel, který se schoval", beats, scenes, style, "#ffd166", meta)

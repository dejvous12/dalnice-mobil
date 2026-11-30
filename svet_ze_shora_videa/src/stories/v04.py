"""VIDEO 04 — Auto, které má vlastní stín."""
import math

import skia

from engine import *
from props import *
from transitions import *

PAL = dict(asphalt="#4a4e57", grass="#c9a227", leaf1="#e76f51", leaf2="#f4a261", leaf3="#e9c46a", car="#d62828",
           line="#f1faee", dark="#14161a", park="#5c616b")
SPEED = 380.0
PK = (300.0, None)  # parkovací místo (x, y se dopočítá)


def car_y(s):
    """Auto jede nahoru, při parkování stínu zpomalí a zastaví."""
    tp = s.v.starts["park"]
    t = s.t
    if t < tp:
        return -SPEED * t
    stop = -SPEED * tp - 900
    k = eout(clamp((t - tp) / 2.2))
    y = lerp(-SPEED * tp, stop, k)
    tc = s.v.starts["chase"]
    if t > tc:
        y = stop - 520 * ease(clamp((t - tc) / 2.6))
    return y


def park_y(s):
    return -SPEED * s.v.starts["park"] - 1200


def shadow_state(s):
    t = s.t
    cy = -SPEED * min(t, s.v.starts["park"])
    to = s.v.starts["over"]
    tp = s.v.starts["park"]
    ahead = 230 + 60 * t + (700 * ease(clamp((t - to) / 1.6)) if t > to else 0)
    x = 610 + 40 * math.sin(t * 2.2) - (130 * ease(clamp((t - to) / 1.2)) if t > to else 0)
    y = min(-SPEED * t, cy) - ahead
    ang = -90 + 18 * math.sin(t * 2.2)
    if t > tp:
        k = ease(clamp((t - tp) / 1.3))
        px, py = PK[0], park_y(s)
        x, y = lerp(x, px, k), lerp(y, py, k)
        ang = lerp(ang, -180, k)
    tc = s.v.starts["chase"]
    if t > tc:
        # stín uhání po klikaté trase, auto za ním
        k = clamp((t - tc) / 2.6)
        pts = [(PK[0], park_y(s)), (720, park_y(s) - 250), (360, park_y(s) - 520), (700, park_y(s) - 780),
               (540, park_y(s) - 1000)]
        (x, y), ang = point_on(path_pts(pts), ease(k))
    return x, y, ang


def road(c, s):
    t = s.t
    cyw = car_y(s)
    tc = s.v.starts["chase"]
    qz = s.ph("qr", 1.0)
    camy = lerp(cyw - 250, park_y(s) - 1000, ease(clamp((t - tc) / 2.6)) if t > tc else 0)
    rot = 0
    if t > tc:
        rot = 8 * math.sin((t - tc) * 1.3) * (1 - qz)
    with tf(c, W / 2, 1000, rot=rot, s=1.22 + (0.1 * clamp((t - tc) / 2) if t > tc else 0)):
        c.translate(-W / 2, -camy)
        top = camy - 1700
        bot = camy + 1500
        rect(c, -400, top, W + 800, bot - top, PAL["grass"])
        # listí na trávě
        k0 = int(top // 90) - 1
        for k in range(k0, int(bot // 90) + 1):
            for col_ in range(-3, 15):
                hsh = (k * 92821 + col_ * 68917) % 1000
                if hsh < 240:
                    x = col_ * 90 + (hsh % 70)
                    if 400 < x < 700:
                        continue
                    circle(c, x, k * 90 + (hsh % 50), 9 + hsh % 6, [PAL["leaf1"], PAL["leaf2"], PAL["leaf3"]][hsh % 3], 0.8)
        # silnice
        rect(c, 400, top, 300, bot - top, PAL["asphalt"])
        for k in range(int(top // 120) - 1, int(bot // 120) + 1):
            rect(c, 545, k * 120, 10, 60, PAL["line"], 0.85)
        # odbočka a parkoviště
        py = park_y(s)
        rect(c, 120, py - 230, 300, 460, PAL["park"], r=20)
        for k in range(4):
            line(c, 140, py - 230 + k * 115, 400, py - 230 + k * 115, "#ffffff", 5, 0.8)
        text(c, "P", 200, py + 40, 120, "#ffffff", 0.25, name="black")
        # stromy podél silnice (koruny shora)
        for k in range(int(top // 260) - 1, int(bot // 260) + 1):
            for side, bx in ((0, 300), (1, 820)):
                if side == 0 and abs(k * 260 - py) < 360:
                    continue
                x = bx + ((k * 37) % 70) - 35 + (side * 60)
                y = k * 260 + ((k * 53) % 90)
                circle(c, x + 18, y + 22, 92, "#000000", 0.22)
                circle(c, x, y, 92, [PAL["leaf1"], PAL["leaf2"], PAL["leaf3"]][(k + side) % 3])
                circle(c, x - 26, y - 24, 40, "#ffffff", 0.12)
        # pohybová stopa při honičce
        if t > tc:
            pts = [(PK[0], py), (720, py - 250), (360, py - 520), (700, py - 780), (540, py - 1000)]
            pth = path_pts(pts)
            k = ease(clamp((t - tc) / 2.6))
            seg_, _, _ = trim_path(pth, 0, k)
            c.drawPath(seg_, P("#ffffff", 0.85 * (1 - qz), stroke=26))
            c.drawPath(seg_, P(PAL["car"], 0.9 * (1 - qz), stroke=10))
        # stín
        sx, sy, sa = shadow_state(s)
        if qz <= 0:
            with tf(c, sx, sy, rot=sa, s=1.7):
                c.drawRoundRect(skia.Rect.MakeXYWH(-52, -28, 104, 56), 18, 18, P("#000000", 0.5, blur=5))
        # auto
        if t > tc:
            ck = clamp((t - tc - 0.35) / 2.6)
            pts = [(600, cyw), (PK[0] + 120, py + 120), (720, py - 250), (360, py - 520), (640, py - 760)]
            (cx_, cy_), ca = point_on(path_pts(pts), ease(ck))
        else:
            cx_, cy_, ca = 600, cyw, -90
        car_top(c, cx_, cy_, ca, 1.7, PAL["car"])
        # řidič se diví
        if s.v.starts["park"] + 1.2 < t < tc + 0.3:
            with tf(c, cx_ + 110, cy_ - 60, s=eback(clamp((t - s.v.starts["park"] - 1.2) / 0.3))):
                circle(c, 0, 0, 46, "#ffffff")
                text(c, "?!", 0, 20, 56, "#1b1b1b", name="black")
    # stín se zastaví a roztáhne přes celý obraz
    if qz > 0:
        k = ein(clamp((s.since("qr") - (s.dur("qr") - 0.85)) / 0.8))
        w_, h_ = lerp(180, 2600, k), lerp(100, 3600, k)
        with tf(c, 540, 820, rot=-90 * (1 - ease(qz))):
            c.drawRoundRect(skia.Rect.MakeXYWH(-w_ / 2, -h_ / 2, w_, h_), 30 + 300 * k, 30 + 300 * k,
                            P("#000000", lerp(0.5, 1.0, k), blur=6))


def reveal(c, s):
    lt = s.since("reveal")
    img = s.v.clip("rv", "superjizda").frame(lt)
    rect(c, 0, 0, W, H, "#000000")
    t_radial(c, img, lt, 540, 820, dur=0.7)


def cta(c, s):
    cta_card(c, s.since("cta"), "Chcete podobný záběr\nsvého auta?", "Napište a domluvte si natáčení",
             bg_img=s.v.clip("gt4rs").frame(10.5), extra="Akční a FPV video od 2 500 Kč")


def build():
    beats = [
        Beat("hook", "road", 1.6, "Tohle auto má neposlušný stín.", hl={"neposlušný"}, cap_y=1460,
             sfx=[(0.0, "car", 0.6), (0.6, "swish", 0.4)]),
        Beat("over", "road", 2.2, "Nejdřív ho předjel.", hl={"předjel."}, cap_y=1460,
             sfx=[(0.0, "whoosh", 0.7), (0.8, "car", 0.5)]),
        Beat("park", "road", 3.0, "Pak zaparkoval tam, kam auto ještě vůbec nedojelo.", hl={"nedojelo."},
             cap_y=1460, sfx=[(0.3, "swish", 0.5), (1.3, "click", 0.6), (1.6, "boing", 0.5)]),
        Beat("chase", "road", 2.6, "Řidič šlápl na plyn. A stín zase zmizel.", hl={"zmizel."}, cap_y=1460,
             sfx=[(0.0, "car", 0.7), (0.6, "whoosh", 0.6), (1.4, "whoosh", 0.6)]),
        Beat("qr", "road", 2.4, "Až se zastavil a ukázal, kam se dívat.", hl={"dívat."}, cap_y=1460,
             sfx=[(0.0, "swish", 0.6), (0.6, "whoosh_up", 0.6), (0.6, "riser", 0.5)]),
        Beat("reveal", "reveal", 2.2, "Shora. A v pohybu.", hl={"shora.", "pohybu."},
             sfx=[(0.0, "impact", 0.8), (0.0, "whoosh", 0.6)]),
        Beat("alley", "alley", 3.0, "Dron drží auto v záběru a letí s ním podél silnice.", hl={"letí"}),
        Beat("forest", "forest", 2.4, "Auta, motorky, sport, akce.", hl={"auta,"}, sfx=[(0.0, "whoosh", 0.4)]),
        Beat("gt", "gt", 2.4, "Záběry, které vypadají jako z filmu.", hl={"filmu."}, sfx=[(0.0, "whoosh", 0.4)]),
        Beat("cta", "cta", 3.6, "Chcete podobný záběr svého auta? Napište a domluvte si natáčení.", nocap=True,
             sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"road": road, "reveal": reveal,
              "alley": footage("superjizda", 0.4, 0.6, key="rv", offset=2.2, flash=False, chip_txt="Auto v podzimní aleji"),
              "forest": footage("v20", 0.1, 0.4, chip_txt="Sledování z dronu"),
              "gt": footage("gt4rs", 0.55, 0.75, start=2.0, chip_txt="Akční video"), "cta": cta}
    meta = dict(reveal_beat="reveal", cta_beat="cta", thumb_t=4.0, thumb_title="KAM UJÍŽDÍ\nTEN STÍN?",
                clips={"superjizda": "Auto v podzimní aleji", "v20": "Lesní cesta", "gt4rs": "Porsche GT4 RS"},
                alt_hook="Stín tohohle auta má vlastní hlavu.",
                post="Stín, který ujel vlastnímu autu. A pak ukázal, jak má vypadat záběr jízdy shora. 🚗🚁 Akční a FPV video – svetzeshora.cz",
                tags=["#dron", "#fpv", "#carvideo", "#autovideo", "#svetzeshora"])
    style = dict(bpm=118, root=55, scale="min", prog=[0, 6, 5, 4], inst="synth", arp=[0, 0, 7, 0, 3, 0, 7, 5])
    return Video("04", "auto_a_stin", "Auto, které má vlastní stín", beats, scenes, style, "#f4a261", meta)

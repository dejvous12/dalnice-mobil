"""VIDEO 01 — Město, které ukazuje nahoru."""
import math

import skia

from engine import *
from props import *

PAL = dict(sky1="#fbe9cf", sky2="#f6c9a0", ground="#e2c79f", road="#cdb38f", teal="#1f6f78", coral="#ff6b4a",
           navy="#1b2a41", mustard="#f2b134", cream="#fff7ea", paper="#efe3cc", block="#d9c7a7")
HOUSES = [(20, 180, 300, PAL["coral"], PAL["teal"]), (190, 200, 330, PAL["teal"], PAL["navy"]),
          (380, 190, 420, PAL["mustard"], PAL["coral"]), (560, 180, 300, PAL["coral"], PAL["navy"]),
          (730, 190, 380, PAL["cream"], PAL["teal"]), (910, 190, 290, PAL["teal"], PAL["coral"])]
GROUND_Y = 1180
SIGNS = [(230, 0.0), (390, 0.35), (560, 1.3), (720, 2.3), (860, 0.0)]  # x, kdy se otočí


def street(c, s):
    t = s.t
    bgp = s.ph("arrow", 1.6)
    # kamera: jemný nájezd + při obří šipce náklon nahoru
    zoom = 1.0 + 0.04 * clamp(t / 6)
    tilt = 380 * ease(s.ph("arrow", 1.5, 0.6))
    with tf(c, W / 2, 1060 + tilt, s=zoom * 1.5):
        c.translate(-W / 2, -GROUND_Y)
        rect(c, -400, -1600, W + 800, 1700, PAL["sky1"])
        p_ = skia.Paint(Shader=skia.GradientShader.MakeLinear(
            [skia.Point(0, 100), skia.Point(0, GROUND_Y)], [C(PAL["sky1"]), C(PAL["sky2"])]))
        c.drawRect(skia.Rect.MakeXYWH(-400, 100, W + 800, GROUND_Y), p_)
        circle(c, 800, 560, 80, "#fff3d6", 0.9)
        for i, (cx, cy) in enumerate([(200, 560), (760, 470), (480, 680)]):
            cloud(c, (cx + t * 12 * (1 + i * 0.3)) % 1300 - 100, cy, 0.9, "#ffffff", 0.85)
        rect(c, -400, GROUND_Y, W + 800, 1200, PAL["ground"])
        rect(c, 0, GROUND_Y + 40, W, 90, PAL["road"])
        for k in range(8):
            rect(c, k * 150 + 20 - (t * 40) % 150, GROUND_Y + 80, 70, 10, "#ffffff", 0.6)
        # obří šipka roste za domy
        ga = s.since("arrow")
        if ga > 0:
            g = eback(ga / 0.9, 1.4)
            Lh = 900 * g
            sh = wobble(ga, 3, 6 * clamp(1 - ga))
            arrow(c, 540 + sh, GROUND_Y, -90, Lh, PAL["coral"], 260 * clamp(g * 1.2))
        for (x, w, h, wall, roof) in HOUSES:
            shake = wobble(ga, 6, 5 * clamp(1 - ga / 0.8)) if ga > 0 else 0
            house(c, x + shake, GROUND_Y, w - 18, h, wall, roof)
        # cedule – na začátku už tři míří vzhůru, další se otáčí
        for i, (x, flip) in enumerate(SIGNS):
            p = eback((t - flip) / 0.35, 2.2) if flip > 0 else 1.0
            ang = lerp(0 if i % 2 else 180, -90, p)
            if ang < -200:
                ang += 360
            board = [PAL["navy"], PAL["teal"], PAL["coral"]][i % 3]
            signpost(c, x, GROUND_Y + 30, ang, board=board, h=190, s=0.75)
        # lidé – vyskakují z oken a dveří a ukazují nahoru
        pa = s.since("people")
        ppl = [(230, 0.0, "#e8505b"), (380, 0.12, "#3d5a80"), (520, 0.22, "#2a9d8f"), (660, 0.34, "#9b5de5"),
               (800, 0.45, "#f4a261"), (300, 0.6, "#264653"), (450, 0.7, "#e76f51"), (590, 0.82, "#457b9d")]
        for i, (x, d, col) in enumerate(ppl):
            k = eback((pa - d) / 0.35, 2.0) if pa > d else 0
            if k <= 0:
                continue
            y = GROUND_Y + 120 + (i % 2) * 36 + (1 - k) * 260
            arm = 262 + wobble(t, 1.4, 5, i * 0.3)
            person(c, x, y, 0.62, body=col, arm_l=200 if i % 2 else 240, arm_r=arm + 20, head_tilt=-14, a=1)
        # pes, který taky ukazuje (tlapkou)
        if pa > 1.0:
            k = eback((pa - 1.0) / 0.4)
            with tf(c, 860, GROUND_Y + 215, s=0.6 * k):
                rect(c, -55, -60, 110, 50, "#8d6e63", r=24)
                circle(c, 60, -75, 30, "#8d6e63")
                circle(c, 70, -78, 4, "#222")
                line(c, 40, -45, 52, -130, "#8d6e63", 14)
                line(c, -40, -20, -40, 10, "#8d6e63", 12)
                line(c, 20, -20, 20, 10, "#8d6e63", 12)
                line(c, -55, -50, -85, -80, "#8d6e63", 10)
    vignette(c, 0.18)


# --------------------------------------------------------------------- mapa
MAP_BLOCKS = []
for gx in range(-1, 6):
    for gy in range(-1, 9):
        MAP_BLOCKS.append((gx * 250 - 60, gy * 250 + 30, 200, 200, (gx * 7 + gy * 3) % 5))
ROOF = (540, 860)
PATHS = [
    [(-80, 300), (200, 320), (300, 600), (110, 700), (140, 980), (420, 900), (540, 860)],
    [(1160, 420), (900, 300), (700, 520), (920, 700), (800, 980), (620, 870), (540, 860)],
    [(1160, 1500), (820, 1560), (900, 1200), (620, 1300), (700, 1050), (540, 860)],
    [(-80, 1550), (260, 1400), (140, 1180), (400, 1240), (330, 1000), (540, 860)],
    [(540, -80), (640, 160), (380, 330), (560, 520), (420, 650), (540, 860)],
]
CAR_COLS = ["#ff6b4a", "#1f6f78", "#f2b134", "#3d5a80", "#9b5de5"]


def city_map(c, s, zoom_qr=0.0):
    t = s.since("cars")
    rot = wobble(t, 0.08, 7) * (1 - zoom_qr) + 10 * math.sin(t * 0.35) * (1 - zoom_qr)
    q = ease(zoom_qr)
    sc = lerp(1.0, 3.3, q)
    cy = lerp(H / 2, 820, q)
    with tf(c, W / 2, cy, rot=rot * (1 - q), s=sc):
        c.translate(-ROOF[0], -ROOF[1])
        rect(c, -800, -800, 2700, 3600, "#f7f1e5")
        cols = ["#d8c6a5", "#cfe0c3", "#e7cfb3", "#c9d7d9", "#e3d6bd"]
        for (x, y, w, h, k) in MAP_BLOCKS:
            if abs(x + 100 - ROOF[0]) < 130 and abs(y + 100 - ROOF[1]) < 130:
                continue
            rect(c, x, y, w, h, cols[k], r=18)
            if k in (0, 2, 4):
                for (dx, dy, ww, hh) in [(20, 20, 70, 60), (110, 30, 70, 80), (30, 110, 140, 60)]:
                    roof_top(c, x + dx, y + dy, ww, hh, ["#c96f53", "#5f7f8c", "#b98b4e"][k % 3], "#8a4b37")
            else:
                for (dx, dy) in [(50, 60), (140, 140), (60, 150)]:
                    circle(c, x + dx, y + dy, 26, "#7fb069")
        # trasy aut (podivné kličky)
        for i, pts in enumerate(PATHS):
            path = path_pts(pts)
            d0 = 0.15 * i
            p = ease(clamp((t - d0) / (s.dur("cars") + s.dur("roof") * 0.6 - d0)))
            seg_, _, _ = trim_path(path, 0, p)
            pp = P(CAR_COLS[i], 0.55, stroke=14)
            pp.setPathEffect(skia.DashPathEffect.Make([30, 22], -t * 80))
            c.drawPath(seg_, pp)
            (x, y), ang = point_on(path, p)
            if p < 0.995:
                car_top(c, x, y, ang, 0.8, CAR_COLS[i])
        # cílová střecha s QR
        rk = s.ph("roof", 0.5)
        x0, y0 = ROOF[0] - 140, ROOF[1] - 140
        shadow(c, x0 + 14, y0 + 16, 280, 280, a=0.3, blur=12)
        rect(c, x0, y0, 280, 280, "#40464f", r=10)
        if rk > 0:
            with tf(c, ROOF[0], ROOF[1], s=eback(rk, 1.6)):
                draw_qr(c, 0, 0, 230, dark="#111111", light="#ffffff")
        # pulzující kruh na střeše
        pr = s.since("roof")
        if 0 < pr and zoom_qr < 0.2:
            for k in range(2):
                ph = ((pr * 0.8 + k * 0.5) % 1)
                circle(c, ROOF[0], ROOF[1], 160 + 160 * ph, PAL["coral"], 0.6 * (1 - ph), stroke=8)


def map_scene(c, s):
    # příchod: rychlý švih ze scény ulice nahoru do mapy
    ta = s.since("cars")
    zq = s.ph("qr", 1.3)
    city_map(c, s, zq)
    if zq > 0.7:
        # skenovací rámeček
        k = eout((zq - 0.7) / 0.3)
        L, r0 = 90, 470
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            x, y = 540 + sx * r0 * (1.15 - 0.15 * k), 820 + sy * r0 * (1.15 - 0.15 * k)
            line(c, x, y, x - sx * L, y, "#ffffff", 12, k)
            line(c, x, y, x, y - sy * L, "#ffffff", 12, k)
        sl = s.since("qr") - 1.0
        if sl > 0:
            yy = 820 - 380 + ((sl * 0.9) % 1) * 760
            rect(c, 120, yy - 3, 840, 6, PAL["coral"], 0.85)
        text(c, "svetzeshora.cz", 540, 1360 - 120, 56, "#111111", k, name="bold")


def map_with_entry(c, s):
    ta = s.since("cars")
    if ta < 0.45:
        k = ease(ta / 0.45)
        with tf(c, 0, -H * (1 - k)):
            map_scene(c, s)
        with tf(c, 0, H * k):
            street(c, s)
    else:
        map_scene(c, s)


def reveal_scene(c, s):
    """QR moduly se promění v pixely skutečného záběru."""
    lt = s.since("reveal")
    img = s.v.clip("v21_v").frame(lt)
    p1 = ease(lt / 0.45)          # tmavé moduly -> obraz
    p2 = ease((lt - 0.25) / 1.0)  # světlé moduly + růst
    zoom = lerp(1.0, 3.2, ein(clamp((lt - 0.2) / 1.1)))
    if lt > 1.35:
        draw_cover(c, img, zoom=1.12 - 0.05 * clamp((lt - 1.35) / 3), grade=grade_filter())
        return
    rect(c, 0, 0, W, H, "#f7f1e5")
    M = qr_matrix()
    n = M.shape[0]
    size = 760 * zoom
    m = size / n
    x0, y0 = 540 - size / 2, 820 - size / 2
    rect(c, x0 - m * 3, y0 - m * 3, size + m * 6, size + m * 6, "#ffffff", r=m)
    path = skia.Path()
    for i in range(n):
        for j in range(n):
            d = math.hypot(i - n / 2, j - n / 2) / (n * 0.7)
            on = p1 > d * 0.6 if M[i, j] else p2 > d
            if M[i, j] and not on:
                rect(c, x0 + j * m, y0 + i * m, m + 0.5, m + 0.5, "#111111")
            if on:
                g = 0.55 + 0.45 * clamp((p2 - d) * 3) if not M[i, j] else 1.0
                g = max(g, ease((lt - 0.6) / 0.6) * 1.08)
                cx, cy = x0 + (j + 0.5) * m, y0 + (i + 0.5) * m
                path.addRect(skia.Rect.MakeXYWH(cx - m * g / 2, cy - m * g / 2, m * g + 0.6, m * g + 0.6))
    c.save()
    c.clipPath(path, skia.ClipOp.kIntersect, True)
    draw_cover(c, img, zoom=1.12, grade=grade_filter())
    c.restore()
    if lt > 0.9:
        draw_cover(c, img, zoom=1.12, a=ease((lt - 0.9) / 0.45), grade=grade_filter())


def cta(c, s):
    lt = s.since("cta")
    img = s.v.clip("v19").frame(8.5)
    cta_card(c, lt, "Ukažte své místo\nz jiné perspektivy.", "Napište a domluvte si natáčení", bg_img=img)


def build():
    beats = [
        Beat("hook", "street", 2.0, "Jednoho rána ukázaly všechny cedule nahoru.",
             hl={"nahoru."}, cap_y=1450, sfx=[(0.35, "click", 0.8), (0.7, "click", 0.8), (0.0, "whoosh", 0.3)]),
        Beat("people", "street", 2.0, "Pak i lidé. Úplně všichni.", hl={"všichni."}, cap_y=1450,
             sfx=[(0.0, "pop", 0.6), (0.22, "pop", 0.6), (0.45, "pop", 0.6), (0.7, "pop", 0.6), (1.0, "boing", 0.5)]),
        Beat("arrow", "street", 2.4, "Na náměstí vyrostla obří šipka.", hl={"obří", "šipka."}, cap_y=1450,
             sfx=[(0.0, "whoosh_up", 0.7), (0.5, "impact", 0.5)]),
        Beat("cars", "map", 2.6, "Auta jezdila po trasách bez smyslu.", hl={"smyslu."},
             sfx=[(0.0, "whoosh", 0.8), (0.4, "car", 0.5), (1.6, "car", 0.4)]),
        Beat("roof", "map", 2.0, "Všechny vedly k jedné střeše.", hl={"střeše."},
             sfx=[(0.1, "pop", 0.8), (0.4, "ding", 0.5)]),
        Beat("qr", "map", 2.4, "Pochopíš to, až se podíváš shora.", hl={"shora."},
             sfx=[(0.0, "whoosh_up", 0.6), (0.9, "scan", 0.6), (0.3, "riser", 0.6)]),
        Beat("reveal", "reveal", 2.2, "Některé věci dávají smysl jen z výšky.", hl={"z", "výšky."},
             sfx=[(0.0, "impact", 0.9), (0.0, "glitch", 0.35)]),
        Beat("city", "city", 3.0, "Ulice, střechy, celé okolí. Najednou to do sebe zapadá.",
             hl={"zapadá."}, sfx=[(0.0, "whoosh", 0.5)]),
        Beat("village", "village", 3.0,
             "Přesně takové záběry natáčí Svět ze shora. Plynulé video z dronu, hotové a sestříhané.",
             hl={"svět", "ze", "shora."}, sfx=[(0.0, "whoosh", 0.5)]),
        Beat("cta", "cta", 3.6, "Ukažte své místo z jiné perspektivy. Napište a domluvte si natáčení.",
             nocap=True, sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {
        "street": street,
        "map": map_with_entry,
        "reveal": reveal_scene,
        "city": footage("v01", 0.15, 0.85, chip_txt="Video z dronu"),
        "village": footage("v19", 0.3, 0.75, chip_txt="Plynulý průlet"),
        "cta": cta,
    }
    meta = dict(qr=True, reveal_beat="reveal", cta_beat="cta", thumb_t=0.9, thumb_title="PROČ VŠICHNI\nUKAZUJÍ NAHORU?",
                clips={"v21_v": "Soumrak nad městem a dálnicí (vertikální verze)", "v01": "Město v noci",
                       "v19": "Průlet nad vesnicí"},
                alt_hook="Celé město najednou ukazovalo do nebe. A nikdo nevěděl proč.",
                post="Celé město najednou ukazovalo nahoru. Odpověď byla vidět až shora. 🚁 Letecké video a focení dronem – svetzeshora.cz",
                tags=["#dron", "#leteckezabery", "#videozdronu", "#ceskebudejovice", "#svetzeshora"])
    style = dict(bpm=108, root=62, scale="maj", prog=[0, 4, 5, 3], inst="pluck", arp=[0, 4, 7, 4, 2, 4, 7, 9])
    return Video("01", "mesto_otocene_vzhuru", "Město, které ukazuje nahoru", beats, scenes, style, PAL["coral"], meta)

"""VIDEO 02 — Mapa, která se sama skládá."""
import math

import skia

from engine import *
from props import *
from transitions import *

PAL = dict(desk="#7a5238", desk2="#6b4630", paper="#f4ecd9", line="#c9b896", river="#3a86ff", green="#6a994e",
           field="#dfe7b8", red="#e63946", roof="#d1495b", wall="#edae49", wall2="#c98a2e", ink="#30343f")
MX, MY, MW, MH = 90, 330, 900, 1180  # papírová mapa
BUILD = [(220, 520, 90, 70, 0.0), (330, 500, 70, 60, -0.3), (700, 470, 110, 80, 0.15), (780, 600, 80, 70, 0.45),
         (260, 1150, 100, 80, 0.6), (380, 1240, 70, 60, 0.75), (740, 1180, 90, 90, 0.9), (640, 1300, 80, 60, 1.05),
         (180, 760, 70, 60, 1.2), (820, 900, 70, 70, 1.35), (470, 600, 60, 60, 1.5), (600, 1080, 70, 60, 1.65)]
TREES = [(150, 960), (190, 1010), (240, 950), (860, 1060), (900, 1110), (820, 1120), (560, 760), (600, 800),
         (300, 1360), (900, 760), (420, 1400), (130, 640)]
PIN = (560, 920)


def river_path(t, lift):
    pts = []
    for k in range(40):
        y = MY + MH * k / 39
        x = 470 + 160 * math.sin(k * 0.28 + 0.6) + 30 * math.sin(t * 2 + k * 0.5) * lift
        pts.append((x, y))
    return path_pts(pts)


def map_world(c, s, t, rise):
    """rise: 0 = plochá mapa, 1 = celý 3D svět."""
    shadow(c, MX + 16, MY + 22, MW, MH, a=0.35, blur=18)
    rect(c, MX, MY, MW, MH, PAL["paper"], r=6)
    for k in range(1, 3):  # sklady papíru
        line(c, MX + MW * k / 3, MY, MX + MW * k / 3, MY + MH, "#000000", 2, 0.06)
    line(c, MX, MY + MH / 2, MX + MW, MY + MH / 2, "#000000", 2, 0.06)
    # pole
    for (x, y, w, h) in [(120, 380, 260, 100), (720, 1350, 240, 130), (130, 1250, 120, 220)]:
        rect(c, x, y, w, h, PAL["field"], 0.9, r=8)
    # silnice (zvedají se se stínem)
    rl = clamp(rise * 1.4)
    roads = [[(MX, 700), (300, 690), (520, 860), (760, 840), (MX + MW, 800)],
             [(330, MY), (350, 560), (300, 900), (360, 1200), (420, MY + MH)],
             [(700, MY), (690, 700), (760, 840), (700, 1200), (760, MY + MH)]]
    for pts in roads:
        pth = path_pts(pts)
        c.save(); c.translate(10 * rl, 18 * rl)
        c.drawPath(pth, P("#000000", 0.18 * rl, stroke=34, blur=6))
        c.restore()
        c.save(); c.translate(0, -12 * rl)
        c.drawPath(pth, P("#5c5f66" if rl > 0.5 else PAL["line"], 1, stroke=lerp(14, 34, rl)))
        pp = P("#ffffff", 0.7 * rl, stroke=3)
        pp.setPathEffect(skia.DashPathEffect.Make([18, 16], 0))
        c.drawPath(pth, pp)
        c.restore()
    # řeka -> stuha
    rv = clamp(s.since("river") / 0.8) if s.since("river") > 0 else 0
    rp = river_path(t, rv)
    if rv > 0:
        c.save(); c.translate(14 * rv, 26 * rv)
        c.drawPath(rp, P("#000000", 0.18 * rv, stroke=46, blur=8))
        c.restore()
    c.save(); c.translate(0, -20 * rv)
    c.drawPath(rp, P(PAL["river"], 1, stroke=lerp(18, 46, rv)))
    c.drawPath(rp, P("#ffffff", 0.35 * rv, stroke=6))
    c.restore()
    # budovy rostou (šikmá projekce)
    for (x, y, w, h, d) in BUILD:
        g = eback(clamp((t - d) / 0.45), 1.8) if t > d else 0
        hh = 70 * g
        if g <= 0:
            rect(c, x, y, w, h, PAL["line"], 0.7, r=3, stroke=4)
            continue
        shadow(c, x + hh * 0.5, y + hh * 0.3, w, h, a=0.25, blur=8)
        poly(c, [(x, y + h), (x + w, y + h), (x + w, y + h - hh), (x, y + h - hh)], PAL["wall2"])
        rect(c, x, y - hh, w, h, PAL["roof"], r=4)
        line(c, x + 8, y - hh + h / 2, x + w - 8, y - hh + h / 2, "#000000", 4, 0.15)
        for k in range(int(w // 30)):
            rect(c, x + 10 + k * 28, y + h - hh + 14, 14, 18, "#fff3c4", 0.9 * (hh > 30))
    for i, (x, y) in enumerate(TREES):
        d = 0.3 + 0.12 * i
        g = eback(clamp((s.since("rise") - d * 0.5) / 0.4), 2) if s.since("rise") > d * 0.5 else 0
        if g > 0:
            with tf(c, x, y, s=g * 0.55):
                pine(c, 0, 0, 1, PAL["green"])
        else:
            circle(c, x, y - 20, 16, PAL["green"], 0.5)


def desk_props(c, t):
    # hrnek kávy a tužka = měřítko
    circle(c, 960, 260, 120, "#ffffff")
    circle(c, 960, 260, 92, "#5b3a29")
    circle(c, 940, 240, 30, "#ffffff", 0.12)
    with tf(c, 160, 1700, rot=-28):
        rect(c, -260, -20, 480, 40, "#ffb703", r=8)
        poly(c, [(220, -20), (290, 0), (220, 20)], "#f2d7a7")


def map_scene(c, s):
    t = s.t
    zoom_out = ease(s.ph("mini", 1.6))
    pin_in = ease(s.ph("pin", 1.4, 0.4))
    z = lerp(1.18, 0.82, zoom_out) * lerp(1, 1.9, pin_in)
    fx, fy = lerp(540, PIN[0], pin_in), lerp(940, PIN[1] - 60, pin_in)
    bg(c, PAL["desk"])
    with tf(c, W / 2, H / 2 - 40, s=z, rot=lerp(-3, 2, zoom_out)):
        c.translate(-fx, -fy)
        for k in range(14):
            line(c, -600, -400 + k * 220, 1700, -380 + k * 220, PAL["desk2"], 30, 0.5)
        desk_props(c, t)
        map_world(c, s, t, clamp(t / 4.0))
        # vatové mráčky nad mapou
        for i in range(3):
            k = zoom_out
            x = (200 + i * 330 + t * 30) % 1200 - 60
            cloud(c, x, 450 + i * 380, 0.9, "#ffffff", 0.75 * k)
        # rohový přehyb papíru (na začátku)
        f = 1 - ease(clamp(t / 1.2))
        if f > 0:
            poly(c, [(MX + MW - 220 * f, MY + MH), (MX + MW, MY + MH), (MX + MW, MY + MH - 220 * f)], PAL["desk"])
            poly(c, [(MX + MW - 220 * f, MY + MH), (MX + MW - 220 * f, MY + MH - 220 * f), (MX + MW, MY + MH - 220 * f)],
                 "#e6dcc4")
        # značka
        pt = s.since("pin")
        if pt > 0:
            drop = 1 - eout(clamp(pt / 0.45))
            bounce = abs(math.sin(clamp((pt - 0.45) / 0.4) * math.pi)) * 30 * (pt < 0.85)
            flip = s.ph("qr", 0.5)
            sxp = abs(math.cos(flip * math.pi)) if flip < 0.5 else 0
            if flip < 0.5:
                with tf(c, PIN[0], PIN[1] - 900 * drop - bounce, s=1, sy=1):
                    c.scale(max(sxp, 0.02), 1)
                    pin(c, 0, 0, 1.4, PAL["red"])
                circle(c, PIN[0], PIN[1] + 6, 26 * (1 - drop), "#000000", 0.25)
    # QR vyroste z hlavičky značky
    qt = s.since("qr")
    if qt > 0.25:
        k = eback(clamp((qt - 0.25) / 0.6), 1.3)
        size = 640 * k
        draw_qr(c, 540, 820, size)
        qr_hud(c, 540, 820, 640, clamp((qt - 0.8) / 0.4), qt - 0.8, url_col="#ffffff")


def reveal(c, s):
    lt = s.since("reveal")
    img = s.v.clip("rv", "v03").frame(lt)
    bg(c, PAL["desk"])
    t_dive(c, img, lt, 540, 820, 640, bgcol=PAL["desk"])


def cta(c, s):
    cta_card(c, s.since("cta"), "Máte místo, které stojí\nza to ukázat?", "Napište a domluvte si natáčení",
             bg_img=s.v.clip("v22").frame(9.0))


def build():
    beats = [
        Beat("hook", "map", 1.8, "Tahle mapa se začala skládat sama.", hl={"sama."},
             sfx=[(0.0, "paper", 0.8), (0.2, "fold", 0.6), (0.7, "pop", 0.5), (1.1, "pop", 0.5)]),
        Beat("rise", "map", 2.0, "Silnice se zvedly. Domy vyrostly.", hl={"vyrostly."},
             sfx=[(0.0, "fold", 0.6), (0.3, "pop", 0.5), (0.6, "pop", 0.5), (0.9, "pop", 0.5), (1.3, "pop", 0.5)]),
        Beat("river", "map", 1.8, "Z řeky se stala modrá stuha.", hl={"modrá", "stuha."},
             sfx=[(0.0, "swish", 0.6)]),
        Beat("mini", "map", 2.0, "Z papíru byl najednou malý svět.", hl={"malý", "svět."},
             sfx=[(0.0, "whoosh", 0.5)]),
        Beat("pin", "map", 2.6, "Jedna značka ukazovala na nenápadné místo.",
             hl={"nenápadné"}, sfx=[(0.0, "whoosh", 0.4), (0.45, "boing", 0.6)]),
        Beat("qr", "map", vo="Pak se značka otočila.", hl={"otočila."}, cap_y=1420, dur=2.6,
             sfx=[(0.0, "swish", 0.6), (0.3, "pop", 0.7), (0.9, "scan", 0.6), (0.6, "riser", 0.6)]),
        Beat("reveal", "reveal", 2.4, "Shora vypadá krajina úplně jinak.", hl={"shora"},
             sfx=[(0.0, "whoosh_up", 0.6), (0.8, "impact", 0.8)]),
        Beat("fields", "fields", 3.0, "Cesty, pole, hranice pozemků. Souvislosti, které ze země neuvidíte.",
             hl={"neuvidíte."}),
        Beat("snow", "snow", 3.0, "Pozemky, areály i krajina. Letecké focení a video z dronu.",
             hl={"focení", "video"}, sfx=[(0.0, "whoosh", 0.4)]),
        Beat("cta", "cta", 3.6, "Máte místo, které stojí za to ukázat? Napište Světu ze shora.", nocap=True,
             sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"map": map_scene, "reveal": reveal,
              "fields": footage("v03", 0.35, 0.6, key="rv", offset=2.4, flash=False, chip_txt="Letecké video"),
              "snow": footage("v22", 0.2, 0.7, chip_txt="Krajina shora"), "cta": cta}
    meta = dict(reveal_beat="reveal", cta_beat="cta", thumb_t=3.2, thumb_title="MAPA SE\nSKLÁDÁ SAMA?",
                clips={"v03": "Večer nad polem", "v22": "Zasněžená krajina za soumraku"},
                alt_hook="Položil jsem na stůl mapu. Za tři sekundy z ní byl svět.",
                post="Papírová mapa, která se sama poskládala do 3D světa. A pak ukázala, jak vypadá skutečná krajina shora. 🗺️🚁 svetzeshora.cz",
                tags=["#dron", "#krajinashora", "#leteckefoto", "#jiznicechy", "#svetzeshora"])
    style = dict(bpm=96, root=57, scale="dor", prog=[0, 3, 6, 4], inst="marimba", arp=[0, 2, 4, 7, 4, 2, 0, 2])
    return Video("02", "mapa_ktera_oziva", "Mapa, která se sama skládá", beats, scenes, style, PAL["river"], meta)

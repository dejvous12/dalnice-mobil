"""VIDEO 10 — Kamera, která hledá nejlepší úhel."""
import math

import skia

from engine import *
from props import *
from transitions import *

PAL = dict(sky="#cdeac0", sky2="#fefae0", hill="#90a955", hill2="#4f772d", tower="#bc6c25", roof="#9d0208",
           ui="#ffd60a", rec="#ff3b30", flower="#ff5d8f", leaf="#2d6a4f")


def viewfinder(c, t, a=1.0, tilt_warn=False):
    L = 110
    for (x, y, sx, sy) in [(70, 230, 1, 1), (1010, 230, -1, 1), (70, 1560, 1, -1), (1010, 1560, -1, -1)]:
        line(c, x, y, x + sx * L, y, "#ffffff", 10, a)
        line(c, x, y, x, y + sy * L, "#ffffff", 10, a)
    for k in (1, 2):
        line(c, W * k / 3, 230, W * k / 3, 1560, "#ffffff", 2, 0.35 * a)
        line(c, 70, 230 + 1330 * k / 3, 1010, 230 + 1330 * k / 3, "#ffffff", 2, 0.35 * a)
    if t % 1.0 < 0.6:
        circle(c, 120, 300, 16, PAL["rec"], a)
    text(c, "REC", 150, 314, 40, "#ffffff", a, name="bold", align="left")
    text(c, f"00:{int(t) // 60:02}:{int(t) % 60:02}", 960, 314, 40, "#ffffff", a, name="bold", align="right")
    rect(c, 860, 1490, 70, 34, "#ffffff", a, r=6, stroke=4)
    rect(c, 866, 1496, 44, 22, "#ffffff", a, r=3)
    if tilt_warn:
        line(c, 340, 895, 740, 895, PAL["rec"], 6, a)


def landscape(c, s, pan):
    t = s.t
    bg(c, PAL["sky"], PAL["sky2"])
    with tf(c, -pan, 0):
        circle(c, 880, 420, 80, "#ffd166")
        for i in range(3):
            cloud(c, (100 + i * 420 + t * 15) % 1500 - 100, 380 + i * 70, 1.0, "#ffffff")
        poly(c, [(-400, 1300), (200, 950), (600, 1150), (1000, 900), (1600, 1250), (1600, 2000), (-400, 2000)], PAL["hill"])
        poly(c, [(-400, 1500), (400, 1250), (1000, 1400), (1600, 1300), (1600, 2000), (-400, 2000)], PAL["hill2"])
        # rozhledna = objekt, který chceme vyfotit
        with tf(c, 540, 1180):
            poly(c, [(-70, 0), (70, 0), (40, -520), (-40, -520)], PAL["tower"])
            for k in range(5):
                line(c, -60 + k * 6, -100 * k, 60 - k * 6, -100 * k - 100, "#ffffff", 4, 0.25)
            rect(c, -80, -560, 160, 50, "#6c584c", r=6)
            poly(c, [(-90, -560), (0, -660), (90, -560)], PAL["roof"])
            rect(c, -10, -700, 20, 50, "#6c584c")


def obstacles(c, s):
    t = s.t
    # list v rohu (hook)
    lv = 1 - ease(s.ph("tree", 0.5))
    if lv > 0:
        with tf(c, -120 - 500 * (1 - lv), 800 + 30 * math.sin(t * 2), rot=20 + 5 * math.sin(t * 3)):
            path = skia.Path()
            path.moveTo(0, 0)
            path.cubicTo(250, -380, 750, -260, 820, 80)
            path.cubicTo(600, 360, 200, 300, 0, 0)
            c.drawPath(path, P(PAL["leaf"]))
            line(c, 0, 0, 760, 60, "#1b4332", 10)
    # strom
    tt = s.since("tree")
    if tt > 0 and s.since("sign") < 0.4:
        x = lerp(1400, 560, eout(clamp(tt / 0.5))) - (900 * ease(clamp((s.since("sign")) / 0.4)) if s.since("sign") > 0 else 0)
        tree(c, x, 1650, 4.2, "#40916c", sway=3 * math.sin(t * 2))
    # cedule
    ts = s.since("sign")
    if ts > 0 and s.since("corner") < 0.4:
        k = eback(clamp(ts / 0.4), 2)
        y = 1550 + 900 * ease(clamp(s.since("corner") / 0.4)) if s.since("corner") > 0 else 1550
        with tf(c, 560, y, s=k):
            rect(c, -14, -700, 28, 700, "#adb5bd")
            rect(c, -260, -820, 520, 230, "#ff9f1c", r=20)
            rect(c, -240, -800, 480, 190, "#ff9f1c", r=14, stroke=8)
            text(c, "OBJÍŽĎKA", 0, -680, 86, "#1b1b1b", name="black")
    # roh budovy + obří květina
    tc = s.since("corner")
    if tc > 0 and s.since("tilt") < 1.6:
        x = lerp(-700, -60, eout(clamp(tc / 0.4)))
        rect(c, x, 0, 620, H, "#adb5bd")
        for k in range(10):
            rect(c, x + 380, 120 + k * 170, 160, 110, "#5e6472", r=6)
        fk = eback(clamp((tc - 0.9) / 0.6), 1.6)
        if fk > 0:
            with tf(c, 700, 1800, s=fk):
                rect(c, -18, -900, 36, 900, "#2d6a4f")
                for k in range(8):
                    a_ = k * 45 + t * 20
                    with tf(c, 0, -900, rot=a_):
                        c.drawOval(skia.Rect.MakeXYWH(40, -70, 300, 140), P(PAL["flower"]))
                circle(c, 0, -900, 110, "#ffd166")


def vf_scene(c, s):
    t = s.t
    pan = 0.0
    if s.since("tree") > 0:
        pan = -120 * ease(s.ph("tree", 1.0))
    if s.since("sign") > 0:
        pan = lerp(-120, 160, ease(s.ph("sign", 1.0)))
    tl = s.since("tilt")
    rot, z = 0.0, 1.0
    if tl > 0:
        k = clamp(tl / s.dur("tilt"))
        rot = 22 * math.sin(tl * 4.5) * (1 - k * 0.6)
        z = 1 + 0.35 * math.sin(tl * 3.2) ** 2
    tq = s.since("qr")
    zq = ease(clamp((tq - 0.9) / 1.2)) if tq > 0 else 0
    if tq > 0:
        settle = 1 - ease(clamp(tq / 0.8))
        rot *= settle
        z = 1 + (z - 1) * settle
    with tf(c, W / 2, H / 2, rot=rot, s=z):
        c.translate(-W / 2, -H / 2)
        # kamera najede na QR nálepku na sloupu
        with tf(c, lerp(900, 540, zq), lerp(1300, 820, zq), s=math.exp(math.log(5.4) * zq)):
            c.translate(-900, -1300)
            landscape(c, s, pan)
            # sloup lampy s malou QR nálepkou (objeví se v beatu qr)
            if tq > 0:
                k = eback(clamp(tq / 0.4))
                rect(c, 893, 1050, 14, 700, "#6c757d")
                circle(c, 900, 1040, 26, "#ffd166")
                with tf(c, 900, 1300, s=k):
                    rect(c, -66, -66, 132, 132, "#ffffff", r=8)
                    draw_qr(c, 0, 0, 116, quiet=False)
            obstacles(c, s)
    viewfinder(c, t, 1.0, tilt_warn=tl > 0 and tq < 0)
    if tl > 0 and tq < 0:
        text(c, f"{rot:+.0f}°", 540, 880, 44, PAL["rec"], name="black")
    if tq > 0:
        # ostření na QR
        fk = clamp((tq - 0.3) / 0.4)
        x, y = lerp(900, 540, zq), lerp(1300, 820, zq)
        sz = lerp(260, 760, zq)
        rect(c, x - sz / 2, y - sz / 2, sz, sz, PAL["ui"], fk, r=12, stroke=8)
        if tq > 2.0:
            text(c, "AF ✓", x, y - sz / 2 - 24, 44, PAL["ui"], name="black")
            ua = clamp((tq - 2.0) / 0.3)
            rect(c, 540 - 250, 1232, 500, 80, "#111111", ua, r=40)
            text(c, "svetzeshora.cz", 540, 1290, 56, "#ffffff", ua)


def pixelate(c, img, res):
    """Vykreslí záběr v hrubém rozlišení (QR moduly -> obrazové pixely)."""
    nx = max(2, int(res))
    ny = max(2, int(res * H / W))
    small = skia.Surface(nx, ny)
    sc = small.getCanvas()
    iw, ih = img.width(), img.height()
    s_ = max(nx / iw, ny / ih) * 1.1
    sw, sh = nx / s_, ny / s_
    sc.drawImageRect(img, skia.Rect.MakeXYWH((iw - sw) / 2, (ih - sh) / 2, sw, sh), skia.Rect.MakeWH(nx, ny),
                     skia.SamplingOptions(skia.FilterMode.kLinear), skia.Paint())
    snap = small.makeImageSnapshot()
    c.drawImageRect(snap, skia.Rect.MakeWH(nx, ny), skia.Rect.MakeWH(W, H), skia.SamplingOptions(skia.FilterMode.kNearest), skia.Paint())


def reveal(c, s):
    lt = s.since("reveal")
    img = s.v.clip("rv", "v07").frame(lt)
    if lt < 0.35:
        # QR přes celou obrazovku -> stejné rozlišení jako mozaika
        rect(c, 0, 0, W, H, "#ffffff")
        draw_qr(c, 540, 820, lerp(760, 1400, ein(lt / 0.35)), quiet=False)
        c.saveLayerAlpha(None, int(255 * clamp(lt / 0.35)))
        pixelate(c, img, 25)
        c.restore()
    elif lt < 1.4:
        k = (lt - 0.35) / 1.05
        res = 25 * (2 ** (k * 5.5))
        if res > 700:
            draw_cover(c, img, zoom=1.1, grade=grade_filter())
        else:
            pixelate(c, img, res)
    else:
        draw_cover(c, img, zoom=1.1, grade=grade_filter())
    viewfinder(c, s.t, 1.0)


def vf_overlay(c, s, lt, D):
    viewfinder(c, s.t, 0.75)


def cta(c, s):
    cta_card(c, s.since("cta"), "Každý záběr potřebuje\nsprávnou perspektivu.", "Napište a domluvte si natáčení",
             bg_img=s.v.clip("v05").frame(9.0))


def build():
    beats = [
        Beat("hook", "vf", 1.6, "Tenhle záběr pořád něco kazí.", hl={"kazí."}, cap_y=1450,
             sfx=[(0.0, "beep", 0.6), (0.5, "swish", 0.5)]),
        Beat("tree", "vf", 1.4, "Nejdřív strom.", hl={"strom."}, cap_y=1450, sfx=[(0.0, "whoosh", 0.6)]),
        Beat("sign", "vf", 1.4, "Pak cedule.", hl={"cedule."}, cap_y=1450, sfx=[(0.0, "boing", 0.6)]),
        Beat("corner", "vf", 2.4, "Roh budovy. A obří květina.", hl={"květina."}, cap_y=1450,
             sfx=[(0.0, "whoosh", 0.6), (0.9, "boing", 0.7)]),
        Beat("tilt", "vf", 2.4, "Kamera se nakláněla, couvala, točila se...", hl={"točila"}, cap_y=1450,
             sfx=[(0.0, "swish", 0.5), (0.7, "swish", 0.5), (1.4, "swish", 0.5), (1.9, "beep", 0.5)]),
        Beat("qr", "vf", 2.8, "Až se na sloupu objevil malý čtvereček.", hl={"čtvereček."}, cap_y=1450,
             sfx=[(0.0, "pop", 0.7), (0.4, "beep", 0.6), (0.9, "whoosh", 0.5), (2.0, "ding", 0.5), (1.4, "riser", 0.5)]),
        Beat("reveal", "reveal", 2.4, "Správný úhel se často najde až z výšky.", hl={"z", "výšky."},
             sfx=[(0.0, "glitch", 0.5), (0.3, "impact", 0.7)]),
        Beat("fpv", "fpv", 2.2, "Plynulé video. Rychlé průlety FPV.", hl={"fpv."}, sfx=[(0.0, "whoosh", 0.5)]),
        Beat("glacier", "glacier", 2.2, "Sledování pohybu. Fotky i video.", hl={"pohybu."}, sfx=[(0.0, "whoosh", 0.5)]),
        Beat("forest", "forest", 2.2, "Vždycky z té nejlepší perspektivy.", hl={"nejlepší"}, sfx=[(0.0, "whoosh", 0.5)]),
        Beat("cta", "cta", 3.6, "Každý záběr potřebuje správnou perspektivu. Napište a domluvte si natáčení.",
             nocap=True, sfx=[(0.0, "chime", 0.7)]),
    ]
    scenes = {"vf": vf_scene, "reveal": reveal,
              "fpv": footage("v02", 0.5, 0.5, overlay=vf_overlay),
              "glacier": footage("v04", 0.4, 0.6, overlay=vf_overlay),
              "forest": footage("v05", 0.5, 0.5, overlay=vf_overlay), "cta": cta}
    meta = dict(reveal_beat="reveal", cta_beat="cta", thumb_t=7.0, thumb_title="PROČ TO NEJDE\nVYFOTIT?",
                clips={"v07": "Člun na tyrkysové vodě", "v02": "FPV mezi štíty Alp", "v04": "FPV nad ledovcem",
                       "v05": "FPV lesem do údolí"},
                alt_hook="Strom, cedule, roh domu a obří květina. Tenhle záběr nejde udělat.",
                post="Strom, cedule, roh budovy a obří květina. Nejlepší úhel se někdy najde jen shora. 🎥🚁 svetzeshora.cz",
                tags=["#dron", "#fpv", "#videozdronu", "#perspektiva", "#svetzeshora"])
    style = dict(bpm=110, root=62, scale="dor", prog=[0, 3, 4, 6], inst="synth", arp=[0, 7, 3, 7, 5, 7, 3, 2])
    return Video("10", "hledani_spravneho_uhlu", "Kamera, která hledá nejlepší úhel", beats, scenes, style, PAL["ui"], meta)

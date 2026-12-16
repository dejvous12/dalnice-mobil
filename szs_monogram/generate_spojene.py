"""Série „Spojené SZS“: S plynule navazuje na Z a Z na S (spojité lišty).
20 variant × 5 barev z webu svetzeshora.cz = 100 návrhů -> spojene/png, spojene/svg, spojene/prehled.
Spuštění: python3 generate_spojene.py
"""
import math
import os

import skia

from generate import (CX, CY, FONT, H, PALETTES, W, background, col, monogram, paint, skew_path, text_path, union)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spojene")
MW, MH = 1120, 330


def szs(cx=CX, cy=CY, w=MW, h=MH, t=62, d=None):
    """Spojené SZS jako jedna cesta + jednotlivé části (lišty, diagonály) a rozměry."""
    bars, diags, box = monogram(cx, cy, w, h, t, 0, d=d)
    return union(bars + diags), bars, diags, box


def fill(c, path, color, a=1.0):
    c.drawPath(path, paint(color, a))


def s01(c, P):  # Základ
    u, *_ = szs()
    fill(c, u, P["main"])


def s02(c, P):  # Tenký
    u, *_ = szs(t=28, d=40)
    fill(c, u, P["main"])


def s03(c, P):  # Těžký
    u, *_ = szs(t=96, d=150, h=MH + 30)
    fill(c, u, P["main"])


def s04(c, P):  # Široký – nízký a dlouhý
    u, *_ = szs(w=1320, h=230, t=52, d=80)
    fill(c, u, P["main"])


def s05(c, P):  # Kompaktní – vyšší
    u, *_ = szs(w=820, h=420, t=64, d=96)
    fill(c, u, P["main"])


def s06(c, P):  # Zaoblený – oblé vnější rohy
    u, *_ = szs(t=50, d=74)
    fill(c, u, P["main"])
    c.drawPath(u, paint(P["main"], stroke=22, join="round"))


def s07(c, P):  # Obrys
    u, *_ = szs(t=72)
    c.drawPath(u, paint(P["main"], stroke=7))


def s08(c, P):  # Dvojitá linka
    u, *_ = szs(t=72)
    c.drawPath(u, paint(P["main"], stroke=22))
    c.drawPath(u, paint(P["bg"], stroke=8))


def s09(c, P):  # Kurzíva – pohyb
    u, *_ = szs(w=MW - 80)
    fill(c, skew_path(u, -0.32, CX, CY), P["main"])


def s10(c, P):  # Akcentní Z
    u, bars, diags, _ = szs()
    fill(c, u, P["main"])
    fill(c, diags[1], P["accent"])


def s11(c, P):  # Akcentní diagonály
    u, bars, diags, _ = szs()
    fill(c, u, P["main"])
    for q in diags:
        fill(c, q, P["accent"])


def s12(c, P):  # Jemné řezy – naznačené hranice písmen
    u, bars, diags, (x0, y0, tw, th, w) = szs()
    fill(c, u, P["main"])
    for i in (1, 2):
        x = x0 + i * w
        c.drawRect(skia.Rect(x - 3, y0 - 2, x + 3, y0 + 64), paint(P["bg"]))
        c.drawRect(skia.Rect(x - 3, y0 + th - 64, x + 3, y0 + th + 2), paint(P["bg"]))


def s13(c, P):  # Rychlost – lišty vybíhají do stran jako stopa pohybu
    u, bars, diags, (x0, y0, tw, th, w) = szs(w=MW - 220)
    fill(c, u, P["main"])
    for y, side in [(y0, -1), (y0 + th - 62, 1)]:
        pos = x0 if side < 0 else x0 + tw
        for j, L in enumerate([130, 80, 40]):
            gap = 22
            if side < 0:
                xa = pos - gap - L
                pos = xa
            else:
                xa = pos + gap
                pos = xa + L
            c.drawRect(skia.Rect(xa, y, xa + L, y + 62), paint(P["accent"] if j == 0 else P["main"], 1 - j * 0.3))


def s14(c, P):  # Vrtule – kroužky na koncích lišt (motiv faviconu)
    u, bars, diags, (x0, y0, tw, th, w) = szs(w=MW - 140, h=MH - 40, t=56)
    fill(c, u, P["main"])
    for (x, y) in [(x0, y0 + 28), (x0 + tw, y0 + 28), (x0, y0 + th - 28), (x0 + tw, y0 + th - 28)]:
        c.drawCircle(x, y, 58, paint(P["accent"], stroke=12))


def s15(c, P):  # Oranžový střed (motiv faviconu)
    u, *_ = szs()
    fill(c, u, P["main"])
    s = 70
    c.drawRoundRect(skia.Rect(CX - s / 2, CY - s / 2, CX + s / 2, CY + s / 2), 14, 14, paint(P["accent"]))


def s16(c, P):  # Odznak – zaoblený čtverec
    s = 640
    c.drawRoundRect(skia.Rect(CX - s / 2, CY - s / 2, CX + s / 2, CY + s / 2), 70, 70, paint(P["accent"], stroke=14))
    u, *_ = szs(w=480, h=190, t=36, d=56)
    fill(c, u, P["main"])


def s17(c, P):  # Odznak – kruh (objektiv)
    c.drawCircle(CX, CY, 330, paint(P["main"], stroke=12))
    c.drawCircle(CX, CY, 300, paint(P["accent"], stroke=4))
    u, *_ = szs(w=460, h=175, t=34, d=52)
    fill(c, u, P["main"])


def s18(c, P):  # 3D hloubka – pohled shora
    u, *_ = szs(cx=CX - 20, cy=CY - 20, w=MW - 60)
    for k in range(28, 0, -2):
        q = skia.Path(u)
        q.offset(k * 0.9, k * 1.1)
        fill(c, q, P["accent"], 1.0 if k == 2 else 0.22)
    fill(c, u, P["main"])


def s19(c, P):  # Pixelový
    u, bars, diags, (x0, y0, tw, th, w) = szs(t=66)
    step = 22
    for yy in range(int(y0) - step, int(y0 + th) + step, step):
        for xx in range(int(x0) - step, int(x0 + tw) + step, step):
            if u.contains(xx + step / 2, yy + step / 2):
                c.drawRect(skia.Rect(xx + 2, yy + 2, xx + step - 2, yy + step - 2), paint(P["main"]))


def s20(c, P):  # S nápisem
    u, bars, diags, (x0, y0, tw, th, w) = szs(cy=CY - 80, w=MW - 260, h=MH - 80, t=50, d=72)
    fill(c, u, P["main"])
    c.drawRect(skia.Rect(x0, y0 + th + 52, x0 + tw, y0 + th + 58), paint(P["accent"]))
    c.drawPath(text_path("SVĚT ZE SHORA", 88, CX, y0 + th + 170, spacing=18), paint(P["main"]))


DESIGNS = [
    ("01_zaklad", "Základ", s01), ("02_tenky", "Tenký", s02), ("03_tezky", "Těžký", s03),
    ("04_siroky", "Široký", s04), ("05_kompaktni", "Kompaktní", s05), ("06_zaobleny", "Zaoblený", s06),
    ("07_obrys", "Obrys", s07), ("08_dvojita_linka", "Dvojitá linka", s08), ("09_kurziva", "Kurzíva", s09),
    ("10_akcent_z", "Akcentní Z", s10), ("11_akcent_diagonaly", "Akcentní diagonály", s11),
    ("12_jemne_rezy", "Jemné řezy", s12), ("13_rychlost", "Rychlost", s13), ("14_vrtule", "Vrtule", s14),
    ("15_oranzovy_stred", "Oranžový střed", s15), ("16_odznak_ctverec", "Odznak – čtverec", s16),
    ("17_odznak_kruh", "Odznak – kruh", s17), ("18_3d_hloubka", "3D hloubka", s18), ("19_pixelovy", "Pixelový", s19),
    ("20_s_napisem", "S nápisem", s20),
]


def draw(c, fn, P):
    background(c, P)
    fn(c, P)


def main():
    for d in ("png", "svg", "prehled"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    surf = skia.Surface(W, H)
    tiles = {}
    for pkey, pname, P in PALETTES:
        for dkey, dname, fn in DESIGNS:
            name = f"spojene_{pkey}_{dkey}"
            c = surf.getCanvas()
            draw(c, fn, P)
            img = surf.makeImageSnapshot()
            img.save(os.path.join(OUT, "png", name + ".png"), skia.kPNG)
            tiles[(pkey, dkey)] = img
            stream = skia.FILEWStream(os.path.join(OUT, "svg", name + ".svg"))
            sc = skia.SVGCanvas.Make(skia.Rect(W, H), stream)
            draw(sc, fn, P)
            del sc
            stream.flush()
            del stream
    samp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    tw_, th_ = 400, 225
    lab = skia.Font(skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"), 18)
    big = skia.Font(skia.Typeface.MakeFromFile(FONT), 44)
    for pkey, pname, P in PALETTES:
        sheet = skia.Surface(4 * tw_ + 5 * 12, 5 * (th_ + 34) + 6 * 12 + 60)
        c = sheet.getCanvas()
        c.clear(col("#2b2b2b"))
        c.drawString(f"SZS spojené – {pname}", 12, 48, big, paint("#ffffff"))
        for i, (dkey, dname, _) in enumerate(DESIGNS):
            x = 12 + (i % 4) * (tw_ + 12)
            y = 72 + (i // 4) * (th_ + 34 + 12)
            c.drawImageRect(tiles[(pkey, dkey)], skia.Rect(x, y, x + tw_, y + th_), samp, None)
            c.drawString(f"{dkey[:2]} · {dname}", x, y + th_ + 24, lab, paint("#dddddd"))
        sheet.makeImageSnapshot().save(os.path.join(OUT, "prehled", f"prehled_spojene_{pkey}.png"), skia.kPNG)
    t2w, t2h = 240, 135
    all_ = skia.Surface(10 * t2w, 10 * t2h)
    c = all_.getCanvas()
    for r, (pkey, _, _) in enumerate(PALETTES):
        for i, (dkey, _, _) in enumerate(DESIGNS):
            x, y = (i % 10) * t2w, (r * 2 + i // 10) * t2h
            c.drawImageRect(tiles[(pkey, dkey)], skia.Rect(x, y, x + t2w, y + t2h), samp, None)
    all_.makeImageSnapshot().save(os.path.join(OUT, "prehled", "prehled_spojene_vse_100.png"), skia.kPNG)
    print("hotovo:", len(PALETTES) * len(DESIGNS))


if __name__ == "__main__":
    main()

"""SZS monogram – 20 konstrukcí × 5 barevných kombinací z webu svetzeshora.cz = 100 návrhů.
Výstup: png/ (1600×900), svg/ (vektor), prehled/ (přehledové archy).
Spuštění: python3 generate.py
"""
import math
import os

import skia

OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1600, 900
FONT = os.path.join(OUT, "..", "svet_ze_shora_videa", "assets", "fonts", "BigShoulders-ExtraBold.ttf")

# Barvy převzaté z CSS webu svetzeshora.cz (--bg, --bg-3, --text, --muted, --accent, --accent-ink)
PALETTES = [
    ("A_tmava", "Tmavá (web)", dict(bg="#0c0c0b", dots="#22211e", main="#f2eee6", accent="#ff6b2c", dim="#1c1b19")),
    ("B_tmava_oranzova", "Tmavá + oranžová", dict(bg="#0c0c0b", dots="#22211e", main="#ff6b2c", accent="#f2eee6", dim="#2a1408")),
    ("C_oranzova", "Oranžová", dict(bg="#ff6b2c", dots="#ff8450", main="#140a04", accent="#f2eee6", dim="#c4501f")),
    ("D_svetla", "Světlá krémová", dict(bg="#f2eee6", dots="#dcd6ca", main="#0c0c0b", accent="#ff6b2c", dim="#cfc8ba")),
    ("E_tlumena", "Tlumená šedá", dict(bg="#1c1b19", dots="#2a2926", main="#a29d93", accent="#ff6b2c", dim="#141412")),
]


def col(h, a=1.0):
    h = h.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a * 255))


def paint(h, a=1.0, stroke=0, join="miter"):
    p = skia.Paint(AntiAlias=True, Color=col(h, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeJoin({"miter": skia.Paint.kMiter_Join, "round": skia.Paint.kRound_Join}[join])
        p.setStrokeCap(skia.Paint.kButt_Cap if join == "miter" else skia.Paint.kRound_Cap)
    return p


def rect_path(x, y, w, h):
    p = skia.Path()
    p.addRect(x, y, x + w, y + h)
    return p


def poly_path(pts):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    return p


def union(paths):
    out = paths[0]
    for q in paths[1:]:
        out = skia.Op(out, q, skia.PathOp.kUnion_PathOp)
    return out


# ---------------------------------------------------------------- geometrie písmen
def letter(kind, x0, y0, w, h, t, d=None, gap=0.0):
    """kind 'S' = horní lišta, diagonála \\, spodní lišta (jako v předloze); 'Z' = diagonála /.
    Vrací (lišty, diagonála) jako cesty. gap > 0 vytvoří šablonové mezery."""
    d = d or t * 1.45
    top = rect_path(x0, y0, w, t)
    bot = rect_path(x0, y0 + h - t, w, t)
    a, b = y0 + t + gap, y0 + h - t - gap
    k = (w - d) / (b - a + 2 * gap) if gap else (w - d) / (b - a)
    if kind == "S":
        x1 = x0 + gap * k
        x2 = x0 + w - d - gap * k
        diag = poly_path([(x1, a), (x1 + d, a), (x2 + d, b), (x2, b)])
    else:
        x1 = x0 + w - d - gap * k
        x2 = x0 + gap * k
        diag = poly_path([(x1, a), (x1 + d, a), (x2 + d, b), (x2, b)])
    if gap:
        return [top, bot], diag
    return [top, bot], diag


def monogram(cx, cy, total_w, h, t, g, d=None, gap=0.0):
    w = (total_w - 2 * g) / 3
    x0 = cx - total_w / 2
    y0 = cy - h / 2
    bars, diags = [], []
    for i, kind in enumerate("SZS"):
        b, dg = letter(kind, x0 + i * (w + g), y0, w, h, t, d, gap)
        bars += b
        diags.append(dg)
    return bars, diags, (x0, y0, total_w, h, w)


def skew_path(p, kx, cx, cy):
    m = skia.Matrix()
    m.setSkew(kx, 0, cx, cy)
    q = skia.Path(p)
    q.transform(m)
    return q


# ---------------------------------------------------------------- pozadí
def background(c, P):
    c.drawRect(skia.Rect(0, 0, W, H), paint(P["bg"]))
    pd = paint(P["dots"])
    for y in range(18, H, 28):
        for x in range(18, W, 28):
            c.drawCircle(x, y, 1.6, pd)


def text_path(s, size, cx, y, spacing=0.0):
    font = skia.Font(skia.Typeface.MakeFromFile(FONT), size)
    glyphs = font.textToGlyphs(s)
    widths = font.getWidths(glyphs)
    total = sum(widths) + spacing * (len(glyphs) - 1)
    x = cx - total / 2
    out = skia.Path()
    for g_, wd in zip(glyphs, widths):
        gp = font.getPath(g_)
        if gp is not None:
            gp.offset(x, y)
            out.addPath(gp)
        x += wd + spacing
    return out


# ---------------------------------------------------------------- 20 konstrukcí
CX, CY, MW, MH = W / 2, H / 2, 1120, 330


def v01(c, P):  # Klasik (věrně předloze)
    bars, diags, _ = monogram(CX, CY, MW, MH, 62, 16)
    for p in bars + diags:
        c.drawPath(p, paint(P["main"]))


def v02(c, P):  # Tenký
    bars, diags, _ = monogram(CX, CY, MW, MH, 26, 18, d=36)
    for p in bars + diags:
        c.drawPath(p, paint(P["main"]))


def v03(c, P):  # Těžký
    bars, diags, _ = monogram(CX, CY, MW, MH + 20, 96, 14, d=150)
    for p in bars + diags:
        c.drawPath(p, paint(P["main"]))


def v04(c, P):  # Spojitý – lišty splynou v jednu linku
    bars, diags, _ = monogram(CX, CY, MW, MH, 62, 0)
    c.drawPath(union(bars + diags), paint(P["main"]))


def v05(c, P):  # Zaoblený
    bars, diags, _ = monogram(CX, CY, MW - 40, MH - 20, 58, 22)
    p = paint(P["main"])
    p.setPathEffect(skia.CornerPathEffect.Make(26))
    for q in bars + diags:
        c.drawPath(q, p)


def per_letter_unions(bars, diags):
    return [union([bars[2 * i], bars[2 * i + 1], diags[i]]) for i in range(3)]


def v06(c, P):  # Obrys
    bars, diags, _ = monogram(CX, CY, MW, MH, 70, 22)
    for u in per_letter_unions(bars, diags):
        c.drawPath(u, paint(P["main"], stroke=7))


def v07(c, P):  # Kurzíva – rychlost, pohyb
    bars, diags, _ = monogram(CX, CY, MW - 60, MH, 62, 16)
    for q in bars + diags:
        c.drawPath(skew_path(q, -0.32, CX, CY), paint(P["main"]))


def v08(c, P):  # Šablona (stencil) – mezery mezi lištami a diagonálou
    bars, diags, _ = monogram(CX, CY, MW, MH, 62, 16, gap=12)
    for q in bars + diags:
        c.drawPath(q, paint(P["main"]))


def v09(c, P):  # Odznak – zaoblený čtverec
    s = 640
    c.drawRoundRect(skia.Rect(CX - s / 2, CY - s / 2, CX + s / 2, CY + s / 2), 70, 70, paint(P["accent"], stroke=14))
    bars, diags, _ = monogram(CX, CY, 470, 200, 38, 8)
    for q in bars + diags:
        c.drawPath(q, paint(P["main"]))


def v10(c, P):  # Odznak – kruh (jako objektiv kamery)
    c.drawCircle(CX, CY, 330, paint(P["main"], stroke=12))
    c.drawCircle(CX, CY, 300, paint(P["accent"], stroke=4))
    bars, diags, _ = monogram(CX, CY, 440, 180, 36, 8)
    for q in bars + diags:
        c.drawPath(q, paint(P["main"]))


def v11(c, P):  # Akcentní diagonály
    bars, diags, _ = monogram(CX, CY, MW, MH, 62, 16)
    for q in bars:
        c.drawPath(q, paint(P["main"]))
    for q in diags:
        c.drawPath(q, paint(P["accent"]))


def v12(c, P):  # Akcentní Z uprostřed
    bars, diags, _ = monogram(CX, CY, MW, MH, 62, 16)
    for i, q in enumerate(diags):
        cc = P["accent"] if i == 1 else P["main"]
        c.drawPath(q, paint(cc))
        c.drawPath(bars[2 * i], paint(cc))
        c.drawPath(bars[2 * i + 1], paint(cc))


def v13(c, P):  # Vrtule – kroužky v rozích jako dron (motiv faviconu)
    bars, diags, (x0, y0, tw, th, _) = monogram(CX, CY, MW - 120, MH - 40, 56, 16)
    for q in bars + diags:
        c.drawPath(q, paint(P["main"]))
    r = 56
    for (x, y) in [(x0 - r * 0.2, y0 - r * 0.2), (x0 + tw + r * 0.2, y0 - r * 0.2),
                   (x0 - r * 0.2, y0 + th + r * 0.2), (x0 + tw + r * 0.2, y0 + th + r * 0.2)]:
        c.drawCircle(x, y, r, paint(P["accent"], stroke=12))


def v14(c, P):  # Oranžový čtverec ve středu (motiv faviconu)
    bars, diags, _ = monogram(CX, CY, MW, MH, 62, 16)
    for q in bars + diags:
        c.drawPath(q, paint(P["main"]))
    s = 74
    c.drawRoundRect(skia.Rect(CX - s / 2, CY - s / 2, CX + s / 2, CY + s / 2), 14, 14, paint(P["accent"]))


def v15(c, P):  # Linka – každé písmeno jedním tahem
    g = 40
    w = (MW - 2 * g) / 3
    x0, y0 = CX - MW / 2, CY - MH / 2
    for i, kind in enumerate("SZS"):
        xa = x0 + i * (w + g)
        if kind == "S":
            pts = [(xa + w, y0), (xa, y0), (xa + w, y0 + MH), (xa, y0 + MH)]
        else:
            pts = [(xa, y0), (xa + w, y0), (xa, y0 + MH), (xa + w, y0 + MH)]
        path = skia.Path()
        path.moveTo(*pts[0])
        for q in pts[1:]:
            path.lineTo(*q)
        c.drawPath(path, paint(P["main"], stroke=30, join="round"))


def v16(c, P):  # Dvojitá linka
    bars, diags, _ = monogram(CX, CY, MW, MH, 70, 26)
    for u in per_letter_unions(bars, diags):
        c.drawPath(u, paint(P["main"], stroke=22))
        c.drawPath(u, paint(P["bg"], stroke=8))


def v17(c, P):  # Výřez – monogram vyříznutý z plného pruhu
    pad = 70
    bars, diags, (x0, y0, tw, th, _) = monogram(CX, CY, MW - 80, MH - 40, 58, 14)
    c.drawRoundRect(skia.Rect(x0 - pad, y0 - pad, x0 + tw + pad, y0 + th + pad), 28, 28, paint(P["main"]))
    for q in bars + diags:
        c.drawPath(q, paint(P["bg"]))
    c.drawRect(skia.Rect(x0 + tw + pad - 54, y0 - pad + 24, x0 + tw + pad - 24, y0 - pad + 54), paint(P["accent"]))


def v18(c, P):  # 3D – hloubka, pohled shora
    bars, diags, _ = monogram(CX - 20, CY - 20, MW - 60, MH, 62, 16)
    u = union(bars + diags)
    for k in range(28, 0, -2):
        q = skia.Path(u)
        q.offset(k * 0.9, k * 1.1)
        c.drawPath(q, paint(P["accent"], 1.0 if k == 2 else 0.22))
    c.drawPath(u, paint(P["main"]))


def v19(c, P):  # Pixelový – poskládaný z modulů (jako snímek z výšky)
    bars, diags, (x0, y0, tw, th, _) = monogram(CX, CY, MW, MH, 66, 22)
    u = union(bars + diags)
    step = 22
    for yy in range(int(y0) - step, int(y0 + th) + step, step):
        for xx in range(int(x0) - step, int(x0 + tw) + step, step):
            if u.contains(xx + step / 2, yy + step / 2):
                c.drawRect(skia.Rect(xx + 2, yy + 2, xx + step - 2, yy + step - 2), paint(P["main"]))


def v20(c, P):  # S nápisem
    bars, diags, (x0, y0, tw, th, _) = monogram(CX, CY - 80, MW - 260, MH - 80, 50, 12)
    for q in bars + diags:
        c.drawPath(q, paint(P["main"]))
    c.drawRect(skia.Rect(x0, y0 + th + 52, x0 + tw, y0 + th + 58), paint(P["accent"]))
    c.drawPath(text_path("SVĚT ZE SHORA", 88, CX, y0 + th + 170, spacing=18), paint(P["main"]))


DESIGNS = [
    ("01_klasik", "Klasik", v01), ("02_tenky", "Tenký", v02), ("03_tezky", "Těžký", v03),
    ("04_spojity", "Spojitý", v04), ("05_zaobleny", "Zaoblený", v05), ("06_obrys", "Obrys", v06),
    ("07_kurziva", "Kurzíva", v07), ("08_sablona", "Šablona", v08), ("09_odznak_ctverec", "Odznak – čtverec", v09),
    ("10_odznak_kruh", "Odznak – kruh", v10), ("11_akcent_diagonaly", "Akcentní diagonály", v11),
    ("12_akcent_z", "Akcentní Z", v12), ("13_vrtule", "Vrtule", v13), ("14_ctverec_stred", "Oranžový střed", v14),
    ("15_jedna_linie", "Jedna linie", v15), ("16_dvojita_linka", "Dvojitá linka", v16), ("17_vyrez", "Výřez", v17),
    ("18_3d_hloubka", "3D hloubka", v18), ("19_pixelovy", "Pixelový", v19), ("20_s_napisem", "S nápisem", v20),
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
            name = f"{pkey}_{dkey}"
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
    # přehledy: jeden arch na barevnou kombinaci (4×5) + celkový arch 10×10
    tw_, th_ = 400, 225
    lab = skia.Font(skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"), 18)
    for pkey, pname, P in PALETTES:
        sheet = skia.Surface(4 * tw_ + 5 * 12, 5 * (th_ + 34) + 6 * 12 + 60)
        c = sheet.getCanvas()
        c.clear(col("#2b2b2b"))
        big = skia.Font(skia.Typeface.MakeFromFile(FONT), 44)
        c.drawString(f"SZS – {pname}", 12, 48, big, paint("#ffffff"))
        for i, (dkey, dname, _) in enumerate(DESIGNS):
            x = 12 + (i % 4) * (tw_ + 12)
            y = 72 + (i // 4) * (th_ + 34 + 12)
            c.drawImageRect(tiles[(pkey, dkey)], skia.Rect(x, y, x + tw_, y + th_),
                            skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
            c.drawString(f"{dkey[:2]} · {dname}", x, y + th_ + 24, lab, paint("#dddddd"))
        sheet.makeImageSnapshot().save(os.path.join(OUT, "prehled", f"prehled_{pkey}.png"), skia.kPNG)
    t2w, t2h = 240, 135
    all_ = skia.Surface(10 * t2w, 10 * t2h)
    c = all_.getCanvas()
    for r, (pkey, _, _) in enumerate(PALETTES):
        for i, (dkey, _, _) in enumerate(DESIGNS):
            row = r * 2 + i // 10
            x, y = (i % 10) * t2w, row * t2h
            c.drawImageRect(tiles[(pkey, dkey)], skia.Rect(x, y, x + t2w, y + t2h),
                            skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), None)
    all_.makeImageSnapshot().save(os.path.join(OUT, "prehled", "prehled_vse_100.png"), skia.kPNG)
    print("hotovo:", len(PALETTES) * len(DESIGNS), "návrhů")


if __name__ == "__main__":
    main()

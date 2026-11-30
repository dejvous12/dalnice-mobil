"""Různé QR -> reálný záběr přechody (každé video používá jiný)."""
import math

import skia

from engine import *


def qr_hud(c, cx, cy, size, k, lt, col="#ffffff", scan="#ff6b2c", url_col="#ffffff", url_y=None, url_bg="#111111"):
    """Skenovací rámeček + čitelná adresa webu pod QR."""
    if k <= 0:
        return
    L, r0 = size * 0.14, size * 0.62
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, y = cx + sx * r0 * (1.15 - 0.15 * k), cy + sy * r0 * (1.15 - 0.15 * k)
        line(c, x, y, x - sx * L, y, col, 12, k)
        line(c, x, y, x, y - sy * L, col, 12, k)
    if lt > 0.5:
        yy = cy - size / 2 + ((lt * 0.9) % 1) * size
        rect(c, cx - size / 2 - 20, yy - 3, size + 40, 6, scan, 0.8 * k)
    uy = url_y or cy + size / 2 + 115
    if url_bg:
        w = tw("svetzeshora.cz", 56) + 60
        rect(c, cx - w / 2, uy - 58, w, 80, url_bg, k, r=40)
    text(c, "svetzeshora.cz", cx, uy, 56, url_col, k)


def _qr_cells(cx, cy, size):
    M = qr_matrix()
    n = M.shape[0]
    m = size / n
    return M, n, m, cx - size / 2, cy - size / 2


def t_dive(c, img, lt, cx, cy, size, bgcol="#ffffff", dur=1.2, grade=None):
    """Kamera se ponoří do středového modulu QR, ze kterého se stane okno do záběru."""
    p = ein(clamp(lt / dur))
    z = math.exp(lerp(0, math.log(40), p))
    with tf(c, W / 2, H / 2, s=z):
        c.translate(-cx, -cy)
        rect(c, -3000, -3000, 8000, 8000, bgcol)
        draw_qr(c, cx, cy, size)
    M, n, m, x0, y0 = _qr_cells(cx, cy, size)
    win = m * z * (0.4 + 3 * p)
    w2 = clamp(lerp(win, W * 1.5, ease((lt - dur * 0.5) / (dur * 0.6))), 0, W * 2)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(W / 2 - w2 / 2, H / 2 - w2 * H / W / 2, w2, w2 * H / W))
    draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())
    c.restore()


def t_flip(c, img, lt, cx, cy, size, bgcol, grade=None, dur=1.1):
    """Moduly se otočí jako kartičky a z druhé strany je skutečný záběr."""
    M, n, m, x0, y0 = _qr_cells(cx, cy, size)
    bgz = ease(clamp((lt - 0.5) / 0.8))
    rect(c, 0, 0, W, H, bgcol)
    draw_cover(c, img, zoom=1.1, a=bgz, grade=grade or grade_filter())
    rect(c, x0 - 3 * m, y0 - 3 * m, size + 6 * m, size + 6 * m, "#ffffff", 1 - bgz)
    for i in range(n):
        for j in range(n):
            d = (i + j) / (2 * n)
            ph = clamp((lt - d * 0.6) / 0.35)
            sx = abs(math.cos(ph * math.pi))
            x, y = x0 + j * m, y0 + i * m
            if ph < 0.5:
                if M[i, j]:
                    rect(c, x + m * (1 - sx) / 2, y, m * sx + 0.5, m + 0.5, "#111111", 1 - bgz)
            else:
                c.save()
                c.clipRect(skia.Rect.MakeXYWH(x + m * (1 - sx) / 2, y, m * sx + 0.6, m + 0.6))
                draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())
                c.restore()


def t_iris(c, img, lt, cx, cy, r0, dur=1.0, ring="#ffffff", grade=None):
    r = lerp(r0, 2400, ein(clamp(lt / dur)) ** 0.8)
    c.save()
    path = skia.Path()
    path.addCircle(cx, cy, r)
    c.clipPath(path, skia.ClipOp.kIntersect, True)
    draw_cover(c, img, zoom=1.2 - 0.1 * clamp(lt / dur), grade=grade or grade_filter())
    c.restore()
    circle(c, cx, cy, r, ring, 0.9 * (1 - clamp(lt / dur)), stroke=14)


def t_radial(c, img, lt, cx, cy, dur=0.9, grade=None):
    """Radiální stíračka (jako ručička hodin) ze středu QR."""
    a = 360 * ease(clamp(lt / dur))
    if a >= 359.5:
        draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())
        return
    c.save()
    path = skia.Path()
    path.moveTo(cx, cy)
    path.arcTo(skia.Rect.MakeXYWH(cx - 3000, cy - 3000, 6000, 6000), -90, a, False)
    path.close()
    c.clipPath(path, skia.ClipOp.kIntersect, True)
    draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())
    c.restore()


def t_shatter_up(c, img, lt, cx, cy, size, bgcol, dur=1.3, grade=None):
    """QR dílky (jako kostičky) odletí nahoru a pod nimi je záběr."""
    M, n, m, x0, y0 = _qr_cells(cx, cy, size)
    zoom = lerp(1.0, 1.0, 0)
    draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())
    cover = 1 - ease(clamp((lt - 0.2) / 0.9))
    if cover > 0:
        # okolí QR (podklad) se rozjede do stran
        c.save()
        hole = skia.Path()
        hole.addRect(skia.Rect.MakeXYWH(x0 - 3 * m, y0 - 3 * m, size + 6 * m, size + 6 * m))
        c.clipPath(hole, skia.ClipOp.kDifference, True)
        rect(c, 0, 0, W, H, bgcol, cover)
        c.restore()
    for i in range(n):
        for j in range(n):
            d = math.hypot(i - n / 2, j - n / 2) / n
            ph = clamp((lt - d * 0.8) / 0.6)
            if ph >= 1:
                continue
            x, y = x0 + j * m, y0 + i * m - ein(ph) * 1400
            col = "#111111" if M[i, j] else "#ffffff"
            rot = ph * 120 * (1 if (i + j) % 2 else -1)
            with tf(c, x + m / 2, y + m / 2, rot=rot, s=1 - 0.3 * ph):
                rect(c, -m / 2 - 0.4, -m / 2 - 0.4, m + 0.8, m + 0.8, col, 1)
    # okraj QR (quiet zone) zmizí s prvními dílky
    if lt < 0.25:
        pass


def t_card_flip(c, img, lt, draw_front, dur=0.9, grade=None):
    """Celý obraz se otočí jako hrací deska; na rubu je záběr."""
    ph = clamp(lt / dur)
    ang = ph * math.pi
    sx = abs(math.cos(ang))
    rect(c, 0, 0, W, H, "#111111")
    with tf(c, W / 2, H / 2, s=max(0.001, sx) * (1 - 0.12 * math.sin(ang)), sy=1 - 0.12 * math.sin(ang)):
        c.translate(-W / 2, -H / 2)
        if ph < 0.5:
            draw_front(c)
        else:
            draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())


def t_shutter(c, img, lt, grade=None):
    """Spoušť fotoaparátu: blesk, zamrzlá fotka v rámečku, pak se rozpohybuje."""
    if lt < 0.12:
        rect(c, 0, 0, W, H, "#ffffff")
        return
    k = ease(clamp((lt - 0.12) / 0.9))
    rect(c, 0, 0, W, H, "#1a1a1a")
    sc = lerp(0.78, 1.0, k)
    rot = lerp(-4, 0, k)
    with tf(c, W / 2, H / 2, rot=rot, s=sc):
        c.translate(-W / 2, -H / 2)
        b = lerp(36, 0, k)
        rect(c, -b, -b, W + 2 * b, H + 2 * b, "#ffffff")
        draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())
    if lt < 0.4:
        rect(c, 0, 0, W, H, "#ffffff", 1 - (lt - 0.12) / 0.28)


def t_tiles_flip(c, img, lt, x0, y0, w, h, nx, ny, col_fn, grade=None):
    """Mřížka dlaždic (např. střecha) se otočí jako kartičky; z rubu je skutečný záběr.
    Pozadí kreslí volající; po otočení se záběr rozlije přes celý obraz."""
    mw, mh = w / nx, h / ny
    full = ease(clamp((lt - 0.75) / 0.5))
    for i in range(ny):
        for j in range(nx):
            d = (i + j) / (nx + ny)
            ph = clamp((lt - d * 0.55) / 0.35)
            sx = abs(math.cos(ph * math.pi))
            x, y = x0 + j * mw, y0 + i * mh
            if ph < 0.5:
                rect(c, x + mw * (1 - sx) / 2 + 2, y + 2, mw * sx - 4, mh - 4, col_fn(i, j), r=6)
            else:
                c.save()
                c.clipRect(skia.Rect.MakeXYWH(x + mw * (1 - sx) / 2, y, mw * sx + 0.6, mh + 0.6))
                draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())
                c.restore()
    if full > 0:
        draw_cover(c, img, zoom=1.1, a=full, grade=grade or grade_filter())


def brick_grid(c, cols, a=1.0, seed=3, nx=8):
    """Celá obrazovka pokrytá kostkami ze shora (s výstupky)."""
    u = W / nx
    ny = int(math.ceil(H / u))
    for i in range(ny):
        for j in range(nx):
            col = cols[(i * 7 + j * 3 + seed) % len(cols)]
            rect(c, j * u + 2, i * u + 2, u - 4, u - 4, col, a, r=8)
            circle(c, j * u + u / 2 + 3, i * u + u / 2 + 5, u * 0.28, "#000000", 0.18 * a)
            circle(c, j * u + u / 2, i * u + u / 2, u * 0.28, col, a)
            circle(c, j * u + u / 2 - 6, i * u + u / 2 - 6, u * 0.12, "#ffffff", 0.25 * a)


def t_bricks_up(c, img, lt, cols, grade=None, nx=8):
    """Kostky ze shora odletí nahoru a odkryjí skutečný záběr."""
    draw_cover(c, img, zoom=1.1, grade=grade or grade_filter())
    u = W / nx
    ny = int(math.ceil(H / u))
    for i in range(ny):
        for j in range(nx):
            d = math.hypot(i - ny / 2, (j - nx / 2) * 1.6) / ny
            ph = clamp((lt - d * 0.9) / 0.55)
            if ph >= 1:
                continue
            col = cols[(i * 7 + j * 3 + 3) % len(cols)]
            x, y = j * u, i * u - ein(ph) * 1500
            with tf(c, x + u / 2, y + u / 2, rot=ph * 140 * (1 if (i + j) % 2 else -1), s=1 + 0.4 * ph):
                rect(c, -u / 2 + 2, -u / 2 + 2, u - 4, u - 4, col, r=8)
                circle(c, 0, 0, u * 0.28, "#ffffff", 0.2)

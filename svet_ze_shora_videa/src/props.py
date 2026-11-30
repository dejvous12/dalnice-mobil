"""Opakovaně použitelné vektorové rekvizity (každé video je kombinuje po svém)."""
import math

import skia

from engine import (C, P, H, W, circle, clamp, eback, ease, eout, line, poly, rect, text, tf, tw, wobble,
                    lerp, shadow)


def house(c, x, y, w, h, wall, roof, win="#fff3c4", door="#5a3b2e", roof_h=None, wins=2, a=1.0, lit=1.0):
    """Dům z boku; (x,y) = levý dolní roh."""
    rh = roof_h or w * 0.42
    shadow(c, x + 8, y - h + 8, w, h, a=0.12 * a, blur=10)
    rect(c, x, y - h, w, h, wall, a)
    poly(c, [(x - w * 0.08, y - h), (x + w / 2, y - h - rh), (x + w * 1.08, y - h)], roof, a)
    rows = max(1, int(h // 130))
    for r_ in range(rows):
        for k in range(wins):
            ww = w * 0.22
            wx = x + w * (k + 1) / (wins + 1) - ww / 2
            wy = y - h + 30 + r_ * 120
            if wy + ww * 1.1 > y - 90 and rows > 1:
                continue
            rect(c, wx, wy, ww, ww * 1.1, win, a * lit, r=4)
            line(c, wx + ww / 2, wy, wx + ww / 2, wy + ww * 1.1, wall, 3, a)
    rect(c, x + w / 2 - w * 0.11, y - w * 0.36, w * 0.22, w * 0.36, door, a, r=6)


def tree(c, x, y, s=1.0, leaf="#4f9a62", trunk="#7a5236", sway=0.0, a=1.0):
    with tf(c, x, y, rot=sway, s=s):
        rect(c, -9, -90, 18, 90, trunk, a, r=4)
        circle(c, 0, -120, 58, leaf, a)
        circle(c, -34, -92, 40, leaf, a)
        circle(c, 34, -92, 40, leaf, a)
        circle(c, -14, -140, 30, "#ffffff", 0.08 * a)


def pine(c, x, y, s=1.0, col="#2f6b4f", a=1.0):
    with tf(c, x, y, s=s):
        rect(c, -7, -30, 14, 30, "#5b3d2a", a)
        for k in range(3):
            yy = -30 - k * 45
            poly(c, [(-60 + k * 12, yy), (0, yy - 85), (60 - k * 12, yy)], col, a)


def person(c, x, y, s=1.0, body="#e8505b", skin="#f2c6a0", hair="#3b2a20", arm_l=200, arm_r=160, a=1.0,
           leg=0.0, head_tilt=0.0, legs_col="#2d3142"):
    """Postavička; (x,y) = chodidla. arm úhly ve stupních (0 = vpravo, 270 = nahoru)."""
    with tf(c, x, y, s=s):
        # nohy
        for sgn in (-1, 1):
            ang = math.radians(90 + sgn * 8 + leg * sgn * 25)
            line(c, sgn * 10, -70, sgn * 10 + math.cos(ang) * 70 - sgn * 10 + sgn * 6, -70 + math.sin(ang) * 70,
                 legs_col, 16, a)
        rect(c, -26, -150, 52, 90, body, a, r=22)
        with tf(c, 0, -180, rot=head_tilt):
            circle(c, 0, 0, 30, skin, a)
            path = skia.Path()
            path.addArc(skia.Rect.MakeXYWH(-31, -32, 62, 56), 180, 180)
            c.drawPath(path, P(hair, a))
            circle(c, 10, 2, 3.5, "#222222", a)
            circle(c, -6, 2, 3.5, "#222222", a)
        for ang_, sx in ((arm_l, -22), (arm_r, 22)):
            r_ = math.radians(ang_)
            ex, ey = sx + math.cos(r_) * 80, -135 + math.sin(r_) * 80
            line(c, sx, -135, ex, ey, body, 15, a)
            circle(c, ex, ey, 10, skin, a)
            line(c, ex, ey, ex + math.cos(r_) * 16, ey + math.sin(r_) * 16, skin, 6, a)


def arrow(c, x, y, ang, L, col, w=None, a=1.0):
    """Šipka od (x,y) ve směru ang (stupně), délka L."""
    w = w or L * 0.28
    with tf(c, x, y, rot=ang):
        rect(c, 0, -w * 0.32, L - w * 0.9, w * 0.64, col, a, r=w * 0.12)
        poly(c, [(L - w * 1.05, -w * 0.75), (L, 0), (L - w * 1.05, w * 0.75)], col, a)


def signpost(c, x, y, ang, col="#ffffff", txt=None, board="#1f6f78", h=200, a=1.0, s=1.0):
    """Směrovka na sloupku; ang = kam ukazuje cedule."""
    with tf(c, x, y, s=s):
        rect(c, -7, -h, 14, h, "#6b6b6b", a, r=4)
        with tf(c, 0, -h, rot=ang):
            poly(c, [(-20, -32), (120, -32), (160, 0), (120, 32), (-20, 32)], board, a)
            if txt:
                text(c, txt, 60, 12, 28, col, a, name="bold")
            else:
                arrow(c, 5, 0, 0, 120, col, 36, a)


def car_side(c, x, y, s=1.0, body="#e94f37", a=1.0, wheel_rot=0.0):
    with tf(c, x, y, s=s):
        shadow(c, -100, -10, 200, 18, a=0.2 * a, r=9, blur=8)
        path = skia.Path()
        path.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-110, -70, 220, 52), 18, 18))
        c.drawPath(path, P(body, a))
        poly(c, [(-60, -70), (-35, -112), (45, -112), (75, -70)], body, a)
        poly(c, [(-48, -72), (-29, -104), (5, -104), (5, -72)], "#cfe8ff", a)
        poly(c, [(13, -72), (13, -104), (40, -104), (62, -72)], "#cfe8ff", a)
        for wx in (-62, 62):
            circle(c, wx, -18, 24, "#222222", a)
            circle(c, wx, -18, 10, "#bbbbbb", a)
            with tf(c, wx, -18, rot=wheel_rot):
                line(c, -9, 0, 9, 0, "#555555", 3, a)


def car_top(c, x, y, ang, s=1.0, body="#e94f37", a=1.0):
    """Auto shora; ang = směr jízdy."""
    with tf(c, x, y, rot=ang, s=s):
        shadow(c, -52, -26, 104, 52, a=0.25 * a, r=16, blur=8)
        rect(c, -50, -26, 100, 52, body, a, r=16)
        rect(c, -14, -21, 34, 42, "#cfe8ff", a, r=8)
        rect(c, -38, -20, 18, 40, "#ffffff", 0.18 * a, r=6)
        circle(c, 46, -16, 5, "#fff6a8", a)
        circle(c, 46, 16, 5, "#fff6a8", a)


def roof_top(c, x, y, w, h, col, ridge=None, a=1.0):
    """Budova z ptačí perspektivy."""
    shadow(c, x + 10, y + 12, w, h, a=0.22 * a, blur=10)
    rect(c, x, y, w, h, col, a, r=6)
    if ridge:
        line(c, x + 14, y + h / 2, x + w - 14, y + h / 2, ridge, 6, a)
        poly(c, [(x, y), (x + w, y), (x + w - 14, y + h / 2), (x + 14, y + h / 2)], "#ffffff", 0.12 * a)


def suitcase(c, x, y, s=1.0, col="#f2a541", a=1.0):
    with tf(c, x, y, s=s):
        rect(c, -22, -132, 44, 24, "#555555", a, r=10, stroke=8)
        rect(c, -50, -112, 100, 112, col, a, r=14)
        line(c, -24, -100, -24, -12, "#000000", 4, 0.2 * a)
        line(c, 24, -100, 24, -12, "#000000", 4, 0.2 * a)
        circle(c, -32, 4, 8, "#333333", a)
        circle(c, 32, 4, 8, "#333333", a)


def phone(c, x, y, w, h, col="#1b1b1f", screen="#9fd3ff", a=1.0, rot=0):
    with tf(c, x, y, rot=rot):
        rect(c, -w / 2, -h / 2, w, h, col, a, r=w * 0.16)
        rect(c, -w / 2 + 10, -h / 2 + 18, w - 20, h - 36, screen, a, r=w * 0.1)


def pin(c, x, y, s=1.0, col="#ff6b2c", a=1.0):
    with tf(c, x, y, s=s):
        path = skia.Path()
        path.moveTo(0, 0)
        path.cubicTo(-18, -30, -38, -48, -38, -72)
        path.arcTo(skia.Rect.MakeXYWH(-38, -110, 76, 76), 180, 180, False)
        path.cubicTo(38, -48, 18, -30, 0, 0)
        c.drawPath(path, P(col, a))
        circle(c, 0, -72, 15, "#ffffff", a)


def cloud(c, x, y, s=1.0, col="#ffffff", a=1.0):
    with tf(c, x, y, s=s):
        for (dx, dy, r_) in [(-50, 0, 40), (0, -20, 55), (55, 0, 42), (0, 15, 45)]:
            circle(c, dx, dy, r_, col, a)


def drone(c, x, y, s=1.0, body="#1c1c1c", a=1.0, t=0.0, led="#ff6b2c"):
    with tf(c, x, y, s=s):
        for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            line(c, 0, 0, sx * 70, sy * 46, body, 10, a)
            with tf(c, sx * 70, sy * 46, s=1, sy=0.3):
                circle(c, 0, 0, 44, "#9aa0a6", 0.35 * a)
                line(c, -44 * math.cos(t * 60), -44 * math.sin(t * 60) * 3, 44 * math.cos(t * 60),
                     44 * math.sin(t * 60) * 3, "#555555", 4, a)
        rect(c, -42, -22, 84, 44, body, a, r=14)
        circle(c, 0, 26, 14, "#333333", a)
        circle(c, 0, 26, 7, "#7fb3ff", a)
        circle(c, 30, -10, 5, led, a)

"""Společný produkční základ pro kampaň Svět ze shora.

Jediný zdroj časování: každé video je seznam "beatů". Délka beatu se odvozuje
z délky skutečně namluvené věty (Piper TTS) -> z ní se počítá obraz, titulky,
zvukové efekty i hudba.
"""
import hashlib
import json
import math
import os
import subprocess
import wave

import numpy as np
import qrcode
import skia

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda *p: os.path.join(ROOT, *p)
W, H, FPS = 1080, 1920, 30
SR = 48000
URL = "https://svetzeshora.cz/"

# ---------------------------------------------------------------- barvy a pera
BRAND_DARK, BRAND_LIGHT, BRAND_ORANGE = "#0c0c0b", "#f2eee6", "#ff6b2c"


def C(h, a=1.0):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.Color(r, g, b, int(max(0, min(1, a)) * 255))


def P(color, a=1.0, stroke=0, cap=True, blur=0):
    p = skia.Paint(AntiAlias=True, Color=C(color, a) if isinstance(color, str) else color)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def eout(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ein(t):
    t = clamp(t)
    return t * t * t


def eback(t, s=1.70158):
    t = clamp(t)
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2


def eelastic(t):
    t = clamp(t)
    if t in (0, 1):
        return t
    return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi) / 3) + 1


def seg(t, a, b):
    return clamp((t - a) / (b - a)) if b != a else float(t >= a)


def wobble(t, f=1.0, a=1.0, ph=0.0):
    return math.sin((t * f + ph) * 2 * math.pi) * a


# ---------------------------------------------------------------- kreslení
class tf:
    """with tf(c, x, y, rot=deg, s=scale): ..."""

    def __init__(self, c, x=0, y=0, rot=0, s=1.0, sy=None):
        self.c, self.a = c, (x, y, rot, s, s if sy is None else sy)

    def __enter__(self):
        x, y, r, s, sy = self.a
        self.c.save()
        self.c.translate(x, y)
        if r:
            self.c.rotate(r)
        if s != 1 or sy != 1:
            self.c.scale(s, sy)
        return self.c

    def __exit__(self, *a):
        self.c.restore()


def rect(c, x, y, w, h, col, a=1.0, r=0, stroke=0):
    p = P(col, a, stroke)
    rr = skia.Rect.MakeXYWH(x, y, w, h)
    c.drawRoundRect(rr, r, r, p) if r else c.drawRect(rr, p)


def circle(c, x, y, r, col, a=1.0, stroke=0, blur=0):
    c.drawCircle(x, y, r, P(col, a, stroke, blur=blur))


def line(c, x1, y1, x2, y2, col, w=6, a=1.0):
    c.drawLine(x1, y1, x2, y2, P(col, a, stroke=w))


def poly(c, pts, col, a=1.0, stroke=0, close=True):
    path = skia.Path()
    path.moveTo(*pts[0])
    for q in pts[1:]:
        path.lineTo(*q)
    if close:
        path.close()
    c.drawPath(path, P(col, a, stroke))


def path_pts(pts, smooth=True):
    path = skia.Path()
    path.moveTo(*pts[0])
    if not smooth or len(pts) < 3:
        for q in pts[1:]:
            path.lineTo(*q)
        return path
    for i in range(1, len(pts) - 1):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
        path.quadTo(pts[i][0], pts[i][1], mx, my)
    path.lineTo(*pts[-1])
    return path


def trim_path(path, t0, t1):
    """Vrátí část cesty (0..1) -- pro kreslení čar postupně."""
    meas = skia.PathMeasure(path, False)
    L = meas.getLength()
    out = skia.Path()
    if L > 0 and t1 > t0:
        meas.getSegment(L * t0, L * t1, out, True)
    return out, meas, L


def point_on(path, t):
    meas = skia.PathMeasure(path, False)
    L = meas.getLength()
    pos, tan = meas.getPosTan(L * clamp(t))
    return (pos.x(), pos.y()), math.degrees(math.atan2(tan.y(), tan.x()))


def shadow(c, x, y, w, h, a=0.18, r=0, blur=14, col="#000000"):
    p = P(col, a, blur=blur)
    rr = skia.Rect.MakeXYWH(x, y, w, h)
    c.drawRoundRect(rr, r, r, p)


def bg(c, top, bottom=None):
    if bottom is None:
        c.clear(C(top))
        return
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, H)], [C(top), C(bottom)]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)


def vignette(c, a=0.35):
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial(
        skia.Point(W / 2, H / 2), H * 0.75, [C("#000000", 0), C("#000000", a)], [0.55, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)


# ---------------------------------------------------------------- písmo
_TF = {}


def face(name):
    if name not in _TF:
        files = {
            "display": A("assets/fonts/BigShoulders-ExtraBold.ttf"),
            "bold": "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf",
            "black": "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
            "semi": "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf",
            "reg": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
        }
        _TF[name] = skia.Typeface.MakeFromFile(files[name])
    return _TF[name]


def font(size, name="bold"):
    f = skia.Font(face(name), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setSubpixel(True)
    return f


def tw(s, size, name="bold"):
    return font(size, name).measureText(s)


def text(c, s, x, y, size, col, a=1.0, name="bold", align="center", spacing=0):
    f = font(size, name)
    w = f.measureText(s) + spacing * max(0, len(s) - 1)
    x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    if spacing:
        for ch in s:
            c.drawString(ch, x0, y, f, P(col, a))
            x0 += f.measureText(ch) + spacing
    else:
        c.drawString(s, x0, y, f, P(col, a))
    return w


# ---------------------------------------------------------------- titulky
CAP_Y = 1370          # střed titulkového bloku (bezpečná zóna y 220-1500)
CAP_SIZE = 66
CAP_MAXW = 860


def wrap_words(words, size, maxw):
    lines, cur = [], []
    for w in words:
        test = " ".join(x[0] for x in cur + [w])
        if cur and tw(test, size) > maxw:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def draw_caption(c, s, age, accent, y=CAP_Y, hl=(), style="pill"):
    """age = sekundy od zobrazení bloku (pop-in animace)."""
    words = []
    for w in s.split(" "):
        key = w.strip(".,!?–:;„“\"").lower()
        words.append((w, key in hl))
    lines = wrap_words(words, CAP_SIZE, CAP_MAXW)
    lh = CAP_SIZE * 1.18
    k = eback(age / 0.16) if age < 0.16 else 1.0
    sc = 0.86 + 0.14 * k
    al = clamp(age / 0.08)
    with tf(c, W / 2, y, s=sc):
        tot_h = lh * len(lines)
        maxw = max(tw(" ".join(x[0] for x in ln), CAP_SIZE) for ln in lines)
        pad = 34
        if style == "pill":
            rect(c, -maxw / 2 - pad, -tot_h / 2 - 22, maxw + 2 * pad, tot_h + 40, "#000000", 0.62 * al, r=34)
        for i, ln in enumerate(lines):
            lw = tw(" ".join(x[0] for x in ln), CAP_SIZE)
            x = -lw / 2
            yy = -tot_h / 2 + lh * i + CAP_SIZE * 0.92
            sp = tw(" ", CAP_SIZE)
            for wd, h in ln:
                if style != "pill":
                    text(c, wd, x + 3, yy + 4, CAP_SIZE, "#000000", 0.55 * al, align="left")
                text(c, wd, x, yy, CAP_SIZE, accent if h else "#ffffff", al, align="left")
                x += tw(wd, CAP_SIZE) + sp


NBSP = "\u00a0"
GLUE = ("Svět ze shora", "Svět ze shora.", "Světa ze shora", "od 1 200 Kč", "od 1 900 Kč", "od 2 500 Kč", "z výšky", "z dronu")
SHORT = {"z", "v", "k", "s", "a", "i", "o", "u", "ve", "ze", "na", "do", "po", "od", "se", "to", "je", "jen", "pro"}


def split_caption(line, max_words=5):
    """Rozdělí větu na vyvážené bloky 2-5 slov (nejdřív u interpunkce, nikdy po předložce)."""
    for g in GLUE:
        line = line.replace(g, g.replace(" ", NBSP))
    # 1) rozdělení podle interpunkce
    parts, cur = [], []
    for w in line.split(" "):
        cur.append(w)
        if w[-1] in ".,!?:;–":
            parts.append(cur)
            cur = []
    if cur:
        parts.append(cur)
    # spoj velmi krátké části
    merged = []
    for p_ in parts:
        if merged and (len(p_) == 1 or len(merged[-1]) == 1) and len(merged[-1]) + len(p_) <= max_words:
            merged[-1] = merged[-1] + p_
        else:
            merged.append(p_)
    # 2) dlouhé části rozděl rovnoměrně
    blocks = []
    for p_ in merged:
        n = len(p_)
        k = math.ceil(n / max_words)
        size = math.ceil(n / k)
        i = 0
        while i < n:
            j = min(n, i + size)
            while j < n and j - i > 2 and p_[j - 1].lower() in SHORT:
                j -= 1
            blocks.append(p_[i:j])
            i = j
    return [" ".join(b) for b in blocks]


# ---------------------------------------------------------------- QR kód
_QR = None


def qr_matrix():
    global _QR
    if _QR is None:
        q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
        q.add_data(URL)
        q.make(fit=True)
        _QR = np.array(q.get_matrix(), dtype=bool)
    return _QR


def draw_qr(c, cx, cy, size, dark="#111111", light="#ffffff", quiet=True, a=1.0,
            module_fn=None, r=0.0):
    """Skutečný QR kód na svetzeshora.cz. module_fn(i,j,x,y,m) -> True = modul nakreslen jinak."""
    M = qr_matrix()
    n = M.shape[0]
    m = size / n
    x0, y0 = cx - size / 2, cy - size / 2
    if quiet:
        q = m * 3
        rect(c, x0 - q, y0 - q, size + 2 * q, size + 2 * q, light, a, r=m * 1.2)
    pd = P(dark, a)
    for i in range(n):
        for j in range(n):
            x, y = x0 + j * m, y0 + i * m
            if module_fn and module_fn(i, j, x, y, m):
                continue
            if M[i, j]:
                rr = skia.Rect.MakeXYWH(x - 0.4, y - 0.4, m + 0.8, m + 0.8)
                if r:
                    c.drawRoundRect(rr, m * r, m * r, pd)
                else:
                    c.drawRect(rr, pd)
    return n, m


# ---------------------------------------------------------------- reálné záběry
class Clip:
    """Sekvenční čtečka klipu z galerie svetzeshora.cz (30 fps, RGBA)."""

    def __init__(self, name, start=0.0, speed=1.0):
        self.name, self.start, self.speed = name, start, speed
        self.path = A("assets/clips", name + ".mp4")
        info = json.loads(subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height:format=duration", "-of", "json", self.path]))
        self.w, self.h = info["streams"][0]["width"], info["streams"][0]["height"]
        self.dur = (float(info["format"]["duration"]) - start) / speed
        self.proc, self.idx, self.img = None, -1, None

    def _open(self, t0):
        if self.proc:
            self.proc.kill()
        ss = self.start + t0 * self.speed
        self.proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", self.path, "-vf",
             f"setpts=PTS/{self.speed},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
            stdout=subprocess.PIPE, bufsize=self.w * self.h * 8)
        self.idx = int(round(t0 * FPS)) - 1
        self.base = self.idx

    def frame(self, t):
        t = clamp(t, 0, max(0, self.dur - 1.5 / FPS))
        want = int(t * FPS)
        if self.proc is None or want < self.idx or want > self.idx + 90:
            self._open(want / FPS)
        n = self.w * self.h * 4
        while self.idx < want:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:
                break
            self.idx += 1
            arr = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 4)
            self.img = skia.Image.fromarray(arr.copy(), colorType=skia.kRGBA_8888_ColorType)
        return self.img

    def close(self):
        if self.proc:
            self.proc.kill()
            self.proc = None


SAMPLING = skia.SamplingOptions(skia.CubicResampler.Mitchell())


def draw_cover(c, img, x=0, y=0, w=W, h=H, zoom=1.0, panx=0.5, pany=0.5, a=1.0, grade=None):
    if img is None:
        return
    iw, ih = img.width(), img.height()
    s = max(w / iw, h / ih) * zoom
    sw, sh = w / s, h / s
    sx, sy = (iw - sw) * clamp(panx), (ih - sh) * clamp(pany)
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(clamp(a))
    if grade:
        p.setColorFilter(grade)
    c.drawImageRect(img, skia.Rect.MakeXYWH(sx, sy, sw, sh), skia.Rect.MakeXYWH(x, y, w, h), SAMPLING, p)


def grade_filter(sat=1.08, contrast=1.06, bright=0.0):
    """Jemná barevná korekce záběrů pro mobil."""
    lum = np.array([0.2126, 0.7152, 0.0722])
    m = np.zeros((4, 5))
    for i in range(3):
        for j in range(3):
            m[i, j] = (1 - sat) * lum[j] + (sat if i == j else 0)
        m[i, :3] *= contrast
        m[i, 4] = (0.5 - 0.5 * contrast) + bright
    m[3, 3] = 1
    return skia.ColorFilters.Matrix(list(m.flatten()))


# ---------------------------------------------------------------- logo / CTA
def brand_mark(c, cx, cy, size, a=1.0):
    """Značka ze souboru favicon webu svetzeshora.cz (stejná geometrie, viewBox 30x30)."""
    s = size / 30
    with tf(c, cx - size / 2, cy - size / 2, s=s):
        rect(c, 0, 0, 30, 30, BRAND_DARK, a, r=7)
        for (x, y) in [(8, 8), (22, 8), (8, 22), (22, 22)]:
            circle(c, x, y, 3.6, BRAND_LIGHT, a, stroke=1.8)
        line(c, 10.5, 10.5, 19.5, 19.5, BRAND_LIGHT, 1.8, a)
        line(c, 19.5, 10.5, 10.5, 19.5, BRAND_LIGHT, 1.8, a)
        rect(c, 12, 12, 6, 6, BRAND_ORANGE, a, r=1.6)


def wordmark(c, cx, y, size, a=1.0, col=BRAND_LIGHT):
    parts = [("Svět", col), ("Ze", BRAND_ORANGE), ("Shora", col)]
    tot = sum(tw(p, size, "display") for p, _ in parts)
    x = cx - tot / 2
    for p, cc in parts:
        text(c, p, x, y, size, cc, a, name="display", align="left")
        x += tw(p, size, "display")


def cta_card(c, lt, tagline, cta, extra=None, bg_img=None, accent=BRAND_ORANGE):
    """Závěrečná karta: logo, přínos, web, jedna výzva."""
    if bg_img is not None:
        draw_cover(c, bg_img, zoom=1.08 + 0.02 * lt)
        rect(c, 0, 0, W, H, BRAND_DARK, 0.78 * eout(lt / 0.5))
    else:
        bg(c, BRAND_DARK)
    k = lambda d: eout((lt - d) / 0.45)
    with tf(c, W / 2, 610, s=0.6 + 0.4 * eback((lt) / 0.5)):
        brand_mark(c, 0, 0, 190, a=k(0))
    wordmark(c, W / 2, 860 + 30 * (1 - k(0.1)), 128, a=k(0.1))
    y = 990
    for i, ln in enumerate(tagline.split("\n")):
        text(c, ln, W / 2, y + 70 * i + 20 * (1 - k(0.25)), 52, BRAND_LIGHT, k(0.25), name="semi")
    yb = 1220 + 20 * (1 - k(0.45))
    bw = max(tw(cta, 50) + 110, 640)
    rect(c, W / 2 - bw / 2, yb - 62, bw, 112, accent, k(0.45), r=56)
    text(c, cta, W / 2, yb + 17, 50, BRAND_DARK, k(0.45))
    text(c, "svetzeshora.cz", W / 2, 1400 + 20 * (1 - k(0.6)), 64, BRAND_LIGHT, k(0.6), name="bold")
    if extra:
        text(c, extra, W / 2, 1480, 40, "#bdb7ab", k(0.75), name="semi")


def chip(c, s, x, y, col="#ffffff", fg="#111111", a=1.0, size=44):
    w = tw(s, size, "semi") + 44
    rect(c, x, y, w, size + 30, col, a, r=(size + 30) / 2)
    text(c, s, x + 22, y + size + 6, size, fg, a, name="semi", align="left")
    return w


# ---------------------------------------------------------------- audio: hlas
_VOICE = None


def tts(text_, length_scale=0.84):
    """Český hlas Piper cs_CZ-jirka-medium (CC0 dataset). Výstup: mono float 48 kHz."""
    global _VOICE
    key = hashlib.md5(f"{text_}|{length_scale}|v2".encode()).hexdigest()[:16]
    cache = A("build/tts", key + ".npy")
    if os.path.exists(cache):
        return np.load(cache)
    os.makedirs(A("build/tts"), exist_ok=True)
    from piper import PiperVoice, SynthesisConfig
    if _VOICE is None:
        _VOICE = PiperVoice.load(A("assets/voice/cs_CZ-jirka-medium.onnx"))
    raw = A("build/tts", key + ".wav")
    with wave.open(raw, "wb") as wf:
        _VOICE.synthesize_wav(text_, wf, syn_config=SynthesisConfig(
            length_scale=length_scale, noise_scale=0.55, noise_w_scale=0.6))
    out = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", raw, "-af",
         "highpass=f=70,equalizer=f=220:t=q:w=1.2:g=1.5,equalizer=f=3200:t=q:w=1.4:g=2.5,"
         "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
         "aresample=48000:resampler=soxr",
         "-f", "f32le", "-ac", "1", "-"])
    a = np.frombuffer(out, np.float32).copy()
    # ořez ticha na krajích
    env = np.abs(a) > 0.01
    if env.any():
        i0, i1 = np.argmax(env), len(a) - np.argmax(env[::-1])
        a = a[max(0, i0 - 480): min(len(a), i1 + 2400)]
    np.save(cache, a)
    return a


# ---------------------------------------------------------------- audio: syntéza
def _t(d):
    return np.arange(int(d * SR)) / SR


def env_ad(n, att, dec_tau):
    t = np.arange(n) / SR
    e = np.exp(-t / dec_tau)
    na = max(1, int(att * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n)


def lp(x, fc):
    """Jednoduchý low-pass přes FFT (bez scipy)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def hp(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (fc / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))


def bp(x, f0, q=2.0):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= np.exp(-((np.log2(np.maximum(f, 1) / f0)) ** 2) * q * q)
    return np.fft.irfft(X, len(x))


def sfx(name, seed=1):
    """Procedurálně syntetizované originální zvukové efekty (mono)."""
    rng = np.random.default_rng(seed)
    if name == "whoosh":
        d = 0.7; n = int(d * SR); t = _t(d)
        e = np.sin(np.pi * t / d) ** 2
        x = bp(noise(n, seed), 900, 0.8) * e
        return x / np.abs(x).max() * 0.6
    if name == "whoosh_up":
        d = 1.0; n = int(d * SR); t = _t(d)
        x = noise(n, seed)
        X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
        out = np.zeros(n)
        for k in range(8):
            fc = 300 * 2 ** (k * 0.6)
            seg_ = np.fft.irfft(X * np.exp(-((np.log2(np.maximum(f, 1) / fc)) ** 2) * 3), n)
            w_ = np.exp(-((t / d - k / 8) ** 2) / 0.02)
            out += seg_ * w_
        out *= np.minimum(1, t / 0.1)
        return out / np.abs(out).max() * 0.6
    if name == "riser":
        d = 2.2; n = int(d * SR); t = _t(d)
        x = hp(noise(n, seed), 1500) * (t / d) ** 2.5
        tone = np.sin(2 * np.pi * np.cumsum(200 + 600 * (t / d) ** 2) / SR) * (t / d) ** 2 * 0.3
        y = x * 0.5 + tone
        return y / np.abs(y).max() * 0.5
    if name == "impact":
        d = 1.6; n = int(d * SR); t = _t(d)
        sub = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 3) + 35) / SR) * np.exp(-t * 2.5)
        hit = lp(noise(n, seed), 2500) * np.exp(-t * 18)
        y = sub + 0.5 * hit
        return y / np.abs(y).max() * 0.8
    if name == "pop":
        d = 0.18; t = _t(d)
        y = np.sin(2 * np.pi * np.cumsum(900 - 2500 * t) / SR) * np.exp(-t * 30)
        return y * 0.5
    if name == "click":
        d = 0.06; n = int(d * SR); t = _t(d)
        y = hp(noise(n, seed), 2000) * np.exp(-t * 120) + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 90) * 0.5
        return y / np.abs(y).max() * 0.45
    if name == "tick":
        d = 0.05; t = _t(d)
        return np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 140) * 0.35
    if name == "paper":
        d = 0.55; n = int(d * SR); t = _t(d)
        crack = (rng.random(n) < 0.004).astype(float) * rng.standard_normal(n)
        x = bp(noise(n, seed), 3500, 0.7) * (0.4 + 0.6 * np.abs(np.sin(t * 40))) + lp(crack, 6000) * 4
        x *= np.sin(np.pi * t / d)
        return x / np.abs(x).max() * 0.4
    if name == "fold":
        d = 0.35; n = int(d * SR); t = _t(d)
        x = bp(noise(n, seed), 1800, 1.0) * np.exp(-t * 9) + np.sin(2 * np.pi * 160 * t) * np.exp(-t * 30) * 0.6
        return x / np.abs(x).max() * 0.45
    if name == "ding":
        d = 1.2; t = _t(d)
        y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) * g for f, k, g in
                [(1318.5, 3, 1), (2637, 5, 0.4), (3950, 8, 0.15)])
        return y * 0.28
    if name == "chime":
        d = 2.0; t = _t(d); y = np.zeros_like(t)
        for i, m in enumerate([76, 79, 83, 88]):
            st = int(i * 0.09 * SR)
            tt = t[: len(t) - st]
            y[st:] += np.sin(2 * np.pi * mtof(m) * tt) * np.exp(-tt * 2.5) * 0.25
        return y
    if name == "boing":
        d = 0.5; t = _t(d)
        f = 220 + 120 * np.sin(t * 2 * np.pi * 12) * np.exp(-t * 6)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * 0.45
    if name == "step":
        d = 0.12; n = int(d * SR); t = _t(d)
        y = lp(noise(n, seed), 700) * np.exp(-t * 45)
        return y / np.abs(y).max() * 0.4
    if name == "car":
        d = 1.4; t = _t(d)
        f = 70 + 30 * np.sin(np.pi * t / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sign(np.sin(3 * ph))) * np.sin(np.pi * t / d)
        return lp(y, 900) * 0.35
    if name == "shutter":
        d = 0.22; n = int(d * SR); t = _t(d)
        y = hp(noise(n, seed), 1500) * (np.exp(-t * 60) + 0.8 * np.exp(-np.maximum(0, t - 0.09) * 70) * (t > 0.09))
        return y / np.abs(y).max() * 0.5
    if name == "glitch":
        d = 0.5; n = int(d * SR); t = _t(d)
        sq = np.sign(np.sin(2 * np.pi * (600 + 1800 * rng.random()) * t))
        gate = (np.floor(t * 40) % 3 != 0).astype(float)
        y = (sq * 0.3 + hp(noise(n, seed), 4000) * 0.4) * gate * np.exp(-t * 4)
        return y * 0.5
    if name == "beep":
        d = 0.16; t = _t(d)
        y = np.sin(2 * np.pi * 1760 * t) * np.minimum(1, (d - t) / 0.02) * np.minimum(1, t / 0.005)
        return y * 0.25
    if name == "scan":
        d = 0.6; t = _t(d)
        y = np.sin(2 * np.pi * np.cumsum(800 + 1600 * t / d) / SR) * np.sin(np.pi * t / d) * 0.2
        return y
    if name == "brick":
        d = 0.2; n = int(d * SR); t = _t(d)
        y = (np.sin(2 * np.pi * 520 * t) + 0.6 * np.sin(2 * np.pi * 1310 * t)) * np.exp(-t * 35) + bp(noise(n, seed), 2500) * np.exp(-t * 60) * 0.4
        return y * 0.4
    if name == "dice":
        d = 0.7; n = int(d * SR); y = np.zeros(n)
        for k, tt in enumerate([0.0, 0.14, 0.25, 0.33, 0.39]):
            st = int(tt * SR); m = int(0.05 * SR)
            tk = np.arange(m) / SR
            y[st:st + m] += np.sin(2 * np.pi * (1500 + 300 * k) * tk) * np.exp(-tk * 90) * (1 - k * 0.15)
        return y * 0.5
    if name == "crowd":
        d = 1.5; n = int(d * SR); t = _t(d)
        y = bp(noise(n, seed), 600, 0.6) * (0.6 + 0.4 * np.sin(t * 7)) * np.sin(np.pi * t / d)
        return y / np.abs(y).max() * 0.25
    if name == "swish":
        d = 0.3; n = int(d * SR); t = _t(d)
        y = bp(noise(n, seed), 2500, 1.2) * np.sin(np.pi * t / d) ** 2
        return y / np.abs(y).max() * 0.4
    raise KeyError(name)


# ---------------------------------------------------------------- audio: hudba
def music(style, dur, reveal, cta):
    """Originální procedurální hudba. style: dict(bpm, root, scale, prog, inst)."""
    bpm, root = style["bpm"], style["root"]
    scale = {"maj": [0, 2, 4, 5, 7, 9, 11], "min": [0, 2, 3, 5, 7, 8, 10],
             "dor": [0, 2, 3, 5, 7, 9, 10], "lyd": [0, 2, 4, 6, 7, 9, 11]}[style.get("scale", "maj")]
    prog = style.get("prog", [0, 5, 3, 4])
    n = int((dur + 2) * SR)
    L = np.zeros(n); R = np.zeros(n)
    beat = 60 / bpm
    bar = beat * 4
    rng = np.random.default_rng(style.get("seed", 3))

    def deg(d, octv=0):
        o, i = divmod(d, 7)
        return root + 12 * (o + octv) + scale[i]

    def add(sig, t0, gl=1.0, gr=1.0):
        i = int(t0 * SR)
        if i >= n or i < 0:
            return
        m = min(len(sig), n - i)
        L[i:i + m] += sig[:m] * gl
        R[i:i + m] += sig[:m] * gr

    inst = style.get("inst", "pluck")

    def note(m, d, kind, vel=1.0):
        t = _t(d)
        f = mtof(m)
        if kind == "pluck":
            y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 6)
        elif kind == "marimba":
            y = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 20)) * np.exp(-t * 7)
        elif kind == "bell":
            y = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 3.5)
        elif kind == "synth":
            y = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 6)) * np.exp(-t * 4)
        elif kind == "bass":
            y = (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / 0.01) * np.exp(-t * 1.6)
        elif kind == "pad":
            y = sum(np.sin(2 * np.pi * f * k * t * (1 + 0.002 * s)) / (k * 1.5) for k in (1, 2, 3) for s in (-1, 1))
            y *= np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8)
        y *= np.minimum(1, t / 0.004)
        return y * vel

    t = 0.0
    bi = 0
    pre_cut = reveal - 0.45  # krátké ticho před odhalením
    while t < dur + 1:
        chord = prog[bi % len(prog)]
        full = t >= reveal
        outro = t >= cta
        # pad
        if full or style.get("pad_pre"):
            for d_ in (0, 2, 4):
                add(note(deg(chord + d_, 0), bar + 0.4, "pad", 0.05 if not outro else 0.06), t, 0.9, 1.1)
        # bas
        if full and not outro:
            for k in (0, 2):
                add(note(deg(chord, -2), beat * 2, "bass", 0.32), t + k * beat)
        # arpeggio / melodie
        pat = style.get("arp", [0, 2, 4, 2, 7, 4, 2, 4])
        step = bar / len(pat)
        for k, d_ in enumerate(pat):
            tt = t + k * step
            if pre_cut <= tt < reveal:
                continue
            if outro and k % 2:
                continue
            v = 0.17 if full else 0.15
            pan = 0.5 + 0.35 * math.sin(k)
            add(note(deg(chord + d_, 1), step * 2.5, inst, v * (0.85 + 0.3 * rng.random())), tt, 1.2 - pan, 0.2 + pan)
        # rytmus
        for k in range(4):
            tt = t + k * beat
            if pre_cut <= tt < reveal or tt >= cta + bar:
                continue
            if full or style.get("kick_pre", True):
                kt = _t(0.25)
                kick = np.sin(2 * np.pi * np.cumsum(110 * np.exp(-kt * 25) + 45) / SR) * np.exp(-kt * 14)
                add(kick * (0.5 if full else 0.28), tt)
            if full:
                hn = int(0.04 * SR)
                hat = hp(noise(hn, int(tt * 100)), 7000) * np.exp(-np.arange(hn) / SR * 120) * 0.07
                add(hat, tt + beat / 2, 0.7, 1.0)
                if k in (1, 3):
                    cn = int(0.15 * SR)
                    clap = bp(noise(cn, int(tt * 77)), 1500, 1) * np.exp(-np.arange(cn) / SR * 25) * 0.12
                    add(clap, tt, 1.0, 0.8)
        t += bar
        bi += 1
    L, R = L[: int(dur * SR)], R[: int(dur * SR)]
    fade = int(1.2 * SR)
    L[-fade:] *= np.linspace(1, 0, fade); R[-fade:] *= np.linspace(1, 0, fade)
    return np.stack([L, R], 1)


# ---------------------------------------------------------------- časová osa
class Beat:
    def __init__(self, name, scene, dur=2.0, vo=None, hl=(), sfx=(), vo_at=0.06, pad=0.18, cap=None,
                 cap_style="pill", cap_y=None, nocap=False):
        self.name, self.scene, self.min_dur, self.vo, self.hl = name, scene, dur, vo, set(hl)
        self.sfx, self.vo_at, self.pad, self.cap = list(sfx), vo_at, pad, cap
        self.cap_style, self.cap_y, self.nocap = cap_style, cap_y, nocap


class S:
    """Stav pro kreslicí funkci scény."""

    def __init__(self, video, t):
        self.v, self.t = video, t

    def since(self, name):
        return self.t - self.v.starts[name]

    def ph(self, name, d=1.0, delay=0.0):
        return clamp((self.since(name) - delay) / d)

    def dur(self, name):
        return self.v.durs[name]


class Video:
    def __init__(self, vid, slug, title, beats, scenes, music_style, accent, meta):
        self.id, self.slug, self.title = vid, slug, title
        self.beats, self.scenes, self.music_style, self.accent, self.meta = beats, scenes, music_style, accent, meta
        self.clips = {}

    def clip(self, key, name=None, start=0.0, speed=1.0):
        if name is None and ":" in key:
            name = key.split(":")[1]
        if key not in self.clips:
            self.clips[key] = Clip(name or key, start, speed)
        return self.clips[key]

    # -- jediný zdroj časování
    def plan(self):
        t = 0.0
        self.starts, self.durs, self.vo_events, self.captions, self.sfx_events = {}, {}, [], [], []
        for b in self.beats:
            self.starts[b.name] = t
            d = b.min_dur
            if b.vo:
                audio = tts(b.vo)
                L = len(audio) / SR
                d = max(d, b.vo_at + L + b.pad)
                self.vo_events.append((t + b.vo_at, audio))
                if not b.nocap:
                    blocks = split_caption(b.cap or b.vo)
                    chars = [len(x) for x in blocks]
                    tot = sum(chars)
                    tt = t + b.vo_at
                    for blk, ch in zip(blocks, chars):
                        bd = L * ch / tot
                        t_on = 0.0 if not self.captions and t == 0 else max(0, tt - 0.05)
                        self.captions.append([t_on, tt + bd, blk, b.hl, b.cap_style, b.cap_y])
                        tt += bd
            for (st, nm, g) in b.sfx:
                self.sfx_events.append((t + (st if st >= 0 else d + st), nm, g))
            self.durs[b.name] = d
            t += d
        self.total = t
        # titulky navazují (bez blikání mezer < 0.25 s)
        for i in range(len(self.captions) - 1):
            a, b = self.captions[i], self.captions[i + 1]
            if b[0] - a[1] < 0.25:
                a[1] = b[0]
        self.scene_start = {}
        for b in self.beats:
            self.scene_start.setdefault(b.scene, self.starts[b.name])
        return self.total

    def beat_at(self, t):
        cur = self.beats[0]
        for b in self.beats:
            if self.starts[b.name] <= t:
                cur = b
        return cur

    def draw(self, c, t, captions=True):
        b = self.beat_at(t)
        s = S(self, t)
        self.scenes[b.scene](c, s)
        if captions:
            for (t0, t1, txt, hl, st, cy) in self.captions:
                if t0 <= t < t1:
                    draw_caption(c, txt, t - t0 + (0.5 if t0 == 0 else 0), self.accent, y=cy or CAP_Y, hl=hl, style=st)

    # -- render
    def render(self, out_dir, preview=False):
        os.makedirs(A("build"), exist_ok=True)
        total = self.plan()
        nf = int(round(total * FPS))
        surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
        c = surf.getCanvas()
        vtmp = A("build", f"{self.id}_video.mp4")
        scale = ["-vf", "scale=540:960"] if preview else []
        enc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", *scale, "-c:v", "libx264", "-preset", "medium" if not preview else "veryfast",
             "-crf", "17" if not preview else "24", "-pix_fmt", "yuv420p", "-profile:v", "high",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", vtmp],
            stdin=subprocess.PIPE)
        for i in range(nf):
            t = i / FPS
            c.clear(C("#000000"))
            self.draw(c, t)
            enc.stdin.write(surf.toarray().tobytes())
        enc.stdin.close()
        enc.wait()
        for cl in self.clips.values():
            cl.close()
        wav = self.mix(total)
        name = f"{self.id}_{self.slug}.mp4"
        out = os.path.join(out_dir, name)
        subprocess.check_call(
            ["ffmpeg", "-v", "error", "-y", "-i", vtmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest", "-movflags", "+faststart", out])
        self.write_srt(A("subtitles", f"{self.id}_{self.slug}.srt"))
        return out

    def mix(self, total):
        n = int(total * SR) + SR
        voice = np.zeros(n)
        for t0, a in self.vo_events:
            i = int(t0 * SR)
            voice[i:i + len(a)] += a[: n - i]
        fx = np.zeros((n, 2))
        for k, (t0, nm, g) in enumerate(self.sfx_events):
            s_ = sfx(nm, seed=k + 1) * g
            i = int(t0 * SR)
            if i >= n:
                continue
            m = min(len(s_), n - i)
            pan = 0.5 + 0.25 * math.sin(k * 1.7)
            fx[i:i + m, 0] += s_[:m] * (1.15 - pan)
            fx[i:i + m, 1] += s_[:m] * (0.35 + pan)
        reveal = self.starts[self.meta["reveal_beat"]]
        cta = self.starts[self.meta["cta_beat"]]
        mu = music(self.music_style, n / SR, reveal, cta)
        if len(mu) < n:
            mu = np.concatenate([mu, np.zeros((n - len(mu), 2))])
        mu = mu[:n]
        # ducking hudby pod hlasem
        env = np.convolve(np.abs(voice), np.ones(4800) / 4800, mode="same")
        env = np.convolve((env > 0.01).astype(float), np.ones(9600) / 9600, mode="same")
        duck = 1 - 0.55 * clamp_arr(env)
        mu *= duck[:, None]
        mix = mu * 0.55 + fx * 0.8 + voice[:, None] * 1.0
        stems = A("audio_stems")
        os.makedirs(stems, exist_ok=True)
        raw = A("build", f"{self.id}_mix.f32")
        mix[: int(total * SR)].astype(np.float32).tofile(raw)
        np.stack([voice, voice], 1)[: int(total * SR)].astype(np.float32).tofile(A("build", f"{self.id}_vo.f32"))
        # 2-průchodová normalizace hlasitosti: -14 LUFS, true peak -1.5 dBTP
        meas = subprocess.run(
            ["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw, "-af",
             "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
            capture_output=True, text=True).stderr
        js = json.loads(meas[meas.rindex("{"): meas.rindex("}") + 1])
        ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
              f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
        out = A("build", f"{self.id}_mix.wav")
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                               "-af", ln + ",aresample=48000", "-c:a", "pcm_s16le", out])
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i",
                               A("build", f"{self.id}_vo.f32"), "-c:a", "flac",
                               os.path.join(stems, f"{self.id}_{self.slug}_voiceover.flac")])
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:a", "flac",
                               os.path.join(stems, f"{self.id}_{self.slug}_mix.flac")])
        return out

    def write_srt(self, path):
        def ts(x):
            ms = int(round(x * 1000))
            h_, ms = divmod(ms, 3600000)
            m_, ms = divmod(ms, 60000)
            s_, ms = divmod(ms, 1000)
            return f"{h_:02}:{m_:02}:{s_:02},{ms:03}"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for i, (t0, t1, txt, *_r) in enumerate(self.captions, 1):
                f.write(f"{i}\n{ts(t0)} --> {ts(t1)}\n{txt.replace(NBSP, ' ')}\n\n")

    def still(self, t, path, captions=True, overlay=None):
        self.plan() if not hasattr(self, "starts") else None
        surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
        c = surf.getCanvas()
        c.clear(C("#000000"))
        self.draw(c, t, captions)
        if overlay:
            overlay(c)
        surf.makeImageSnapshot().save(path, skia.kPNG)
        return surf.toarray()


def clamp_arr(x):
    return np.clip(x, 0, 1)


def footage(name, panfrom=0.5, panto=0.5, zoom=1.0, start=0.0, speed=1.0, chip_txt=None, flash=True,
            zoom_to=None, panyfrom=0.5, panyto=0.5, key=None, offset=0.0, overlay=None):
    """Scéna se skutečným záběrem z galerie (vertikální výřez s pomalým pohybem kamery)."""
    def scene(c, s):
        sc = s.v.beat_at(s.t).scene
        lt = s.t - s.v.scene_start[sc]
        D = sum(s.v.durs[x.name] for x in s.v.beats if x.scene == sc)
        img = s.v.clip(key or (sc + ":" + name), name, start, speed).frame(lt + offset)
        p = clamp(lt / max(D, 0.1))
        z = lerp(zoom, zoom_to if zoom_to else zoom + 0.06, p)
        draw_cover(c, img, zoom=z, panx=lerp(panfrom, panto, ease(p)), pany=lerp(panyfrom, panyto, ease(p)),
                   grade=grade_filter())
        if chip_txt:
            chip(c, chip_txt, 70, 250, "#ffffff", "#111111", eout(lt / 0.4) * (1 - seg(lt, D - 0.3, D)))
        if flash and lt < 0.18:
            rect(c, 0, 0, W, H, "#ffffff", 0.45 * (1 - lt / 0.18))
        if overlay:
            overlay(c, s, lt, D)
    return scene

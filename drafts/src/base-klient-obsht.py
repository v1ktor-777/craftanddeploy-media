"""Reel: „Клиент Ви търси в 22:00“ — night inquiry story, real Renova site footage."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
OUT = '/home/user/reelg/frames'; os.makedirs(OUT, exist_ok=True)
GOLD = (226, 168, 92); WHITE = (245, 240, 232); DARK = (14, 14, 16); NIGHT = (8, 12, 24)
FD = '/usr/share/fonts/opentype/inter/'
_fc = {}
def F(name, size):
    k = (name, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + name, size)
    return _fc[k]
BIG = F('InterDisplay-ExtraBold.otf', 90)
HUGE = F('InterDisplay-ExtraBold.otf', 118)
SM = F('Inter-SemiBold.otf', 34)
CHIP = F('Inter-SemiBold.otf', 34)

CAP = '/home/user/reel22/renova/'
meta = json.load(open(CAP + 'meta.json'))
PHOTO = '/home/user/renova/public/images/projects/banya/16.jpg'

def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def ease_back(t):
    t = min(max(t, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def ease_io(t): t = min(max(t, 0), 1); return 0.5 - 0.5 * math.cos(math.pi * t)

# ---------------- static layers ----------------
yy, xx = np.mgrid[0:H, 0:W]
def cover(path, w, h):
    im = Image.open(path).convert('RGB'); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - w) // 2; y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))
# night bathroom: blurred, blue, dark (blur at quarter size)
ph = cover(PHOTO, W // 4, H // 4).filter(ImageFilter.GaussianBlur(3)).resize((int(W * 1.1), int(H * 1.1)), Image.BILINEAR)
a = np.asarray(ph).astype(np.float32)
lum = a.mean(axis=2, keepdims=True)
a = lum * np.array([0.55, 0.68, 1.0]) * 0.42
NIGHT_PH = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
vign = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
VIGN = np.clip(1 - 0.75 * np.clip(vign - 0.35, 0, 1), 0.2, 1).astype(np.float32)[..., None]
def night_bg(f):
    s = 1.0 + 0.06 * f / 200
    cw, ch = int(W * 1.1 / s), int(H * 1.1 / s)
    x = (NIGHT_PH.width - cw) // 2; y = (NIGHT_PH.height - ch) // 2
    im = NIGHT_PH.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)
    return Image.fromarray((np.asarray(im) * VIGN).astype(np.uint8)).convert('RGBA')

# dark studio background with gold glow + grid (scene D)
bg = np.zeros((H, W, 3), np.float32) + np.array(DARK, np.float32)
d = np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - 1000) / 1000) ** 2)
bg += (np.clip(1 - d, 0, 1) ** 2 * 0.22)[..., None] * np.array(GOLD, np.float32)
bg += (((xx % 60 == 0) | (yy % 60 == 0)) * 6.0)[..., None]
BG = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

# morning background (scene E): deep night -> warm dawn
def dawn(p):
    top = np.array([12, 16, 30]) * (1 - p) + np.array([40, 30, 40]) * p
    mid = np.array([14, 18, 34]) * (1 - p) + np.array([150, 92, 52]) * p
    bot = np.array([10, 12, 22]) * (1 - p) + np.array([226, 160, 92]) * p
    t = np.linspace(0, 1, H)[:, None]
    col = np.where(t < 0.55, top + (mid - top) * (t / 0.55), mid + (bot - mid) * ((t - 0.55) / 0.45))
    return Image.fromarray(np.repeat(col[:, None, :], W, axis=1).astype(np.uint8)).convert('RGBA')
DAWN = [dawn(i / 20) for i in range(21)]

# phone
SCW, SCH = 500, 1082; SB = 42
PW, PHH = SCW + 32, SCH + SB + 32
PX, PY_FINAL = (W - PW) // 2, 410
def make_phone():
    S = 2
    im = Image.new('RGBA', (PW * S, PHH * S), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, PW * S - 1, PHH * S - 1), 84 * S, fill=(28, 28, 32))
    dd.rounded_rectangle((4 * S, 4 * S, PW * S - 5 * S, PHH * S - 5 * S), 80 * S, outline=(70, 68, 66), width=2 * S)
    mask = Image.new('L', (PW * S, PHH * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((16 * S, 16 * S, (16 + SCW) * S, (16 + SCH + SB) * S), 68 * S, fill=255)
    return im.resize((PW, PHH), Image.LANCZOS), mask.resize((PW, PHH), Image.LANCZOS)
PHONE, SMASK = make_phone()
SMASK_IN = SMASK.crop((16, 16, 16 + SCW, 16 + SCH + SB))
SHADOW = Image.new('L', (PW + 160, PHH + 160), 0)
ImageDraw.Draw(SHADOW).rounded_rectangle((80, 100, PW + 80, PHH + 90), 84, fill=150)
SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(40))
SHADOW_RGBA = Image.new('RGBA', SHADOW.size, (0, 0, 0, 255)); SHADOW_RGBA.putalpha(SHADOW)
def status_bar(time_txt, light=True):
    bgc, fg = ((248, 250, 250), (10, 10, 10)) if light else ((16, 18, 24), (240, 240, 240))
    s = Image.new('RGB', (SCW, SB), bgc); sd = ImageDraw.Draw(s)
    sd.text((48, 8), time_txt, font=F('Inter-SemiBold.otf', 23), fill=fg)
    sd.rounded_rectangle((SCW // 2 - 64, 7, SCW // 2 + 64, 37), 15, fill=(0, 0, 0))
    for i in range(4): sd.rectangle((SCW - 112 + i * 9, 28 - i * 5, SCW - 106 + i * 9, 30), fill=fg)
    sd.rounded_rectangle((SCW - 70, 14, SCW - 36, 30), 4, outline=fg, width=2)
    sd.rectangle((SCW - 67, 17, SCW - 46, 27), fill=fg)
    return s
SB_SITE = status_bar('22:15', True)
SB_SITE2 = status_bar('22:16', True)
SB_DARK = status_bar('22:14', False)

def place_phone(img, screen_rgb, py):
    img.alpha_composite(SHADOW_RGBA, (PX - 80, py - 60))
    img.alpha_composite(PHONE, (PX, py))
    img.paste(screen_rgb, (PX + 16, py + 16), SMASK_IN)

# search screen (scene B) – generic, no brand
def search_screen(f):
    s = Image.new('RGB', (SCW, SCH + SB), (16, 18, 24)); sd = ImageDraw.Draw(s)
    s.paste(SB_DARK, (0, 0))
    y0 = SB + 70
    sd.rounded_rectangle((28, y0, SCW - 28, y0 + 84), 42, fill=(38, 41, 50))
    # magnifier
    sd.ellipse((56, y0 + 24, 86, y0 + 54), outline=(170, 172, 180), width=4)
    sd.line((82, y0 + 50, 96, y0 + 64), fill=(170, 172, 180), width=5)
    n = max(0, min(len(QUERY), (f - TYPE0) // 2 + 1)) if f >= TYPE0 else 0
    txt = QUERY[:n]
    ft = F('Inter-Medium.otf', 30)
    sd.text((114, y0 + 23), txt if n else 'Търсене…', font=ft, fill=(240, 240, 240) if n else (120, 122, 130))
    if f < T_RESULTS and (f // 8) % 2 == 0:
        cx = 114 + sd.textlength(txt, font=ft) + 3 if n else 112
        sd.rectangle((cx, y0 + 22, cx + 3, y0 + 62), fill=GOLD)
    # results skeletons
    for k in range(4):
        t = f - T_RESULTS - k * 4
        if t < 0: continue
        p = ease_out(t / 10)
        yk = y0 + 140 + k * 250 + int((1 - p) * 60)
        c = int(255 * p)
        L = Image.new('RGBA', (SCW, 230), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
        ld.rounded_rectangle((28, 0, SCW - 28, 220), 26, fill=(30, 33, 42, c))
        ld.rounded_rectangle((56, 34, 300, 54), 10, fill=(80, 86, 100, c))
        ld.rounded_rectangle((56, 78, SCW - 70, 96), 9, fill=(58, 62, 74, c))
        ld.rounded_rectangle((56, 112, SCW - 130, 130), 9, fill=(58, 62, 74, c))
        ld.rounded_rectangle((56, 160, 200, 188), 14, fill=(52, 56, 68, c))
        s.paste(L, (0, yk), L)
    return s

def site_screen(f):
    s = Image.new('RGB', (SCW, SCH + SB))
    s.paste(SB_SITE2 if f >= T_FORM else SB_SITE, (0, 0))
    s.paste(Image.open(f'{CAP}{cap_idx(f):04d}.jpg').resize((SCW, SCH), Image.BILINEAR), (0, SB))
    return s

# ---------------- text helpers ----------------
def word_layer(img, lines, f0s, x, y, font, f, box_line=None, color=WHITE, lh=1.08, center=False, box_color=GOLD, box_text=DARK):
    if box_line is not None: lh = 1.2
    dr = ImageDraw.Draw(img)
    for li, (words, starts) in enumerate(zip(lines, f0s)):
        tw = sum(dr.textlength(w + ' ', font=font) for w in words) - dr.textlength(' ', font=font)
        cx = (W - tw) / 2 if center else x
        ly = y + li * int(font.size * lh)
        boxed = (box_line == li)
        if boxed and f > starts[0]:
            # box grows with the words revealed so far (never an empty bar)
            shown = [w for w, st in zip(words, starts) if f >= st]
            tw_s = sum(dr.textlength(w + ' ', font=font) for w in shown) - dr.textlength(' ', font=font)
            p = ease_out((f - starts[0]) / 8)
            prev = [w for w, st in zip(words, starts) if f - 6 >= st]
            tw_p = (sum(dr.textlength(w + ' ', font=font) for w in prev) - dr.textlength(' ', font=font)) if prev else 0
            last = max(st for st in starts if f >= st)
            q = ease_out((f - last) / 6)
            bw = (tw_p + (tw_s - tw_p) * q if prev else tw_s * p) + 36
            if bw > 32:
                dr.rounded_rectangle((cx - 18, ly + 4, cx - 18 + bw, ly + font.size + 22), 16, fill=box_color)
        for w, st in zip(words, starts):
            ww = dr.textlength(w + ' ', font=font)
            if f >= st:
                p = ease_back((f - st) / 9)
                sz = max(4, int(font.size * (0.55 + 0.45 * p)))
                fn = F(os.path.basename(font.path), sz)
                al = int(255 * min(1, (f - st) / 4))
                col = box_text if boxed else color
                tl = Image.new('RGBA', (int(ww) + 60, font.size + 50), (0, 0, 0, 0))
                ImageDraw.Draw(tl).text((0, 0), w, font=fn, fill=col + (al,))
                img.alpha_composite(tl, (int(cx), int(ly + (font.size - sz) * 0.7)))
            cx += ww

def fade_text(img, txt, font, x, y, f, f0, color=WHITE, center=False, dur=10):
    if f < f0: return
    al = int(255 * min(1, (f - f0) / dur)); dy = int((1 - ease_out((f - f0) / dur)) * 16)
    dr = ImageDraw.Draw(img); tw = dr.textlength(txt, font=font)
    L = Image.new('RGBA', (int(tw) + 20, font.size + 30), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((0, 0), txt, font=font, fill=color + (al,))
    img.alpha_composite(L, (int((W - tw) / 2 if center else x), y + dy))

def chip(img, text, t, y, icon='check', left=999):
    dr = ImageDraw.Draw(img)
    tw = dr.textlength(text, font=CHIP); w = int(tw + 124); h = 84
    p = ease_back(t / 10)
    if left < 7: p *= ease_out(left / 7)
    if p <= 0.02: return
    L = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((4, 8, w + 4, h + 8), 42, fill=(0, 0, 0, 110))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); ld = ImageDraw.Draw(L)
    ld.rounded_rectangle((0, 0, w, h), 42, fill=WHITE)
    ld.ellipse((12, 12, 72, 72), fill=GOLD)
    ld.line((28, 43, 38, 54, 57, 31), fill=DARK, width=7, joint='curve')
    ld.text((90, 22), text, font=CHIP, fill=DARK)
    s = max(0.05, p)
    L2 = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.BILINEAR)
    img.alpha_composite(L2, (int(W / 2 - L2.width / 2 + 10 * s), int(y + h / 2 - L2.height / 2)))

def clock(img, txt, cx, cy, size, alpha=1.0, blink=True, f=0, color=WHITE, glow=True):
    fn = F('InterDisplay-SemiBold.otf', size)
    dr = ImageDraw.Draw(img); tw = dr.textlength(txt, font=fn)
    L = Image.new('RGBA', (int(tw) + 120, size + 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    show_colon = (not blink) or f < 40 or ((f // 15) % 2 == 0)
    t2 = txt if show_colon else txt.replace(':', ' ')
    ld.text((60, 30), t2, font=fn, fill=color + (int(255 * alpha),))
    if glow:
        g = L.resize((L.width // 4, L.height // 4)).filter(ImageFilter.GaussianBlur(6)).resize(L.size)
        ga = np.asarray(g).copy(); ga[..., 3] = (ga[..., 3] * 0.6).astype(np.uint8)
        img.alpha_composite(Image.fromarray(ga), (int(cx - L.width / 2), int(cy - L.height / 2)))
    img.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def tiny_brand(img, f, f0, dark=False):
    # light branding only: small handle
    fade_text(img, 'Пишете ни: @craftanddeploy', F('InterDisplay-Bold.otf', 44), 0, 1230, f, f0,
              color=(DARK if dark else WHITE), center=True)


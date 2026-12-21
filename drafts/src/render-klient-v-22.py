"""Reel: „Клиент Ви търси в 22:00“ — night inquiry story, real Renova site footage."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
OUT = 'frames'; os.makedirs(OUT, exist_ok=True)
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

CAP = 'renova/'
meta = json.load(open(CAP + 'meta.json'))
PHOTO = '/home/user/renova/public/images/projects/banya/16.jpg'

# ---------------- timeline ----------------
A0, B0 = 0, 106
CAP_OFF = 0
TYPE0 = B0 + 30; QUERY = 'ВиК майстор Пловдив'
T_RESULTS = TYPE0 + 2 * len(QUERY) + 6
T_WHO = T_RESULTS + 10
C0 = T_WHO + 26 + 63
C2 = C0 + 30 + 46
D0 = C2 + 20 + 40
def cap_idx(f): return min(max(f - D0 + CAP_OFF, 0), meta['n'] - 1)
def cap_to_f(i): return D0 + i - CAP_OFF
T_FORM = cap_to_f(meta['marks']['form'])
T_TAP = cap_to_f(meta['marks']['submit']) + 4
T_SENT = T_TAP + 10
T_CHIPS = [(cap_to_f(meta['marks']['vik']) - 4, 'Иван вижда, че правите точно това'),
           (cap_to_f(meta['marks']['proekti']) + 2, 'Вижда реални завършени обекти'),
           (cap_to_f(meta['marks']['form']) + 6, 'Попълва запитване'),
           (T_SENT, 'Изпраща запитване в 22:16')]
E0 = T_SENT + 55
T_NOTIF = E0 + 26
T_SLEPT = E0 + 44
F0 = T_SLEPT + 17 + 80
N = F0 + 145
timing = {'A0': A0, 'B0': B0, 'C0': C0, 'C2': C2, 'D0': D0, 'E0': E0, 'F0': F0, 'type0': TYPE0, 'nq': len(QUERY),
          'results': T_RESULTS, 'who': T_WHO, 'chips': [c[0] for c in T_CHIPS], 'tap': T_TAP, 'sent': T_SENT,
          'form': T_FORM, 'marks': meta['marks'], 'notif': T_NOTIF, 'slept': T_SLEPT, 'N': N}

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
        if boxed and f > starts[0] and (tw + 36) * ease_out((f - starts[0]) / 8) > 32:
            p = ease_out((f - starts[0]) / 8)
            dr.rounded_rectangle((cx - 18, ly + 4, cx - 18 + (tw + 36) * p, ly + font.size + 22), 16, fill=box_color)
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

# ---------------- render ----------------
def scene_e(f):
    p = min(1, (f - E0) / 30)
    img = DAWN[int(round(p * 20))].copy()
    # 22:16 fades out fully, then 08:00 fades in (no double exposure)
    if f < E0 + 16:
        a = min((f - E0) / 6, 1, (E0 + 16 - f) / 8)
        clock(img, '22:16', W / 2, 520, 260, alpha=max(0, a), blink=False, glow=False)
    elif f < E0 + 27:
        t = (f - E0 - 16) / 11
        clock(img, '08:00', W / 2, 560 - int(ease_out(t) * 40), 260, alpha=t, blink=False)
    else:
        clock(img, '08:00', W / 2, 520, 260, blink=False)
    fade_text(img, 'На сутринта', F('InterDisplay-Bold.otf', 52), 0, 300, f, E0 + 18, center=True, color=(220, 214, 204))
    if f >= T_NOTIF:
        t = ease_back((f - T_NOTIF) / 14)
        cw, chh = 800, 230; x = (W - cw) // 2; y = int(760 - (1 - t) * 300)
        L = Image.new('RGBA', (cw + 60, chh + 70), (0, 0, 0, 0))
        sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((14, 22, cw + 14, chh + 22), 44, fill=(0, 0, 0, 90))
        L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); ld = ImageDraw.Draw(L)
        ld.rounded_rectangle((0, 0, cw, chh), 44, fill=(250, 247, 242, 245))
        ld.rounded_rectangle((34, 40, 110, 116), 20, fill=GOLD)
        ld.rectangle((52, 60, 92, 90), outline=DARK, width=4)
        ld.line((52, 60, 72, 78, 92, 60), fill=DARK, width=4)
        ld.text((134, 38), 'Имейл · получен в 22:16', font=F('Inter-Medium.otf', 26), fill=(120, 112, 100))
        ld.text((134, 74), 'Запитване от Иван', font=F('InterDisplay-Bold.otf', 40), fill=DARK)
        ld.text((134, 130), 'Телефон: 0888 000 000', font=F('Inter-Medium.otf', 30), fill=(60, 54, 46))
        ld.text((134, 170), 'Спука се тръба в банята. Може ли…', font=F('Inter-Regular.otf', 30), fill=(60, 54, 46))
        al = min(1, (f - T_NOTIF) / 5)
        la = np.asarray(L).copy(); la[..., 3] = (la[..., 3] * al).astype(np.uint8)
        img.alpha_composite(Image.fromarray(la), (x, y))
    word_layer(img, [['Сайтът', 'работи,'], ['докато', 'спите.']], [[T_SLEPT, T_SLEPT + 5], [T_SLEPT + 12, T_SLEPT + 17]], 0, 1110,
               F('InterDisplay-ExtraBold.otf', 104), f, box_line=1, center=True, color=WHITE, box_color=DARK, box_text=GOLD)
    return img

def render(f):
    if f < C0:
        img = night_bg(f)
        # scene A: clock + story (all fades out before the phone arrives)
        if f < B0:
            k = 1.0 if f < B0 - 10 else (B0 - f) / 10
            L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            p = ease_back((f + 6) / 12)
            fade_text(L, 'Вашият следващ клиент.', F('Inter-SemiBold.otf', 42), 0, 330, f, -9, center=True, color=GOLD)
            clock(L, '22:14', W / 2, 560, int(300 * (0.6 + 0.4 * p)), alpha=min(1, (f + 4) / 6), blink=False)
            word_layer(L, [['Спука', 'се', 'тръба'], ['в', 'банята.']], [[16, 21, 24], [32, 36]], 0, 860, BIG, f, box_line=1, center=True)
            fade_text(L, 'Иван грабва телефона.', F('Inter-SemiBold.otf', 44), 0, 1170, f, 46, center=True)
            if k < 1:
                la = np.asarray(L).copy(); la[..., 3] = (la[..., 3] * k).astype(np.uint8); L = Image.fromarray(la)
            img.alpha_composite(L)
        # scene B: search on phone
        if f >= B0:
            p = ease_back((f - B0) / 20)
            py = int(PY_FINAL + 40 + (1 - p) * 1500)
            if py < H:
                place_phone(img, search_screen(f), py)
            fade_text(img, 'Търси майстор. Сега.', F('InterDisplay-Bold.otf', 58), 0, 250, f, B0 + 20, center=True)
            if f >= T_WHO:
                t = f - T_WHO
                img.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(160 * min(1, t / 8)))))
                word_layer(img, [['Кого', 'ще'], ['намери'], ['в', '22:14?']], [[T_WHO + 2, T_WHO + 6], [T_WHO + 11], [T_WHO + 19, T_WHO + 23]], 0, 720, HUGE, f, box_line=2, center=True)
        return img
    if f < C2:
        img = Image.new('RGBA', (W, H), NIGHT + (255,))
        word_layer(img, [['Ако', 'нямате', 'сайт', '–'], ['конкурента', 'Ви.']], [[C0 + 2, C0 + 6, C0 + 10, C0 + 13], [C0 + 22, C0 + 28]], 0, 820, BIG, f, box_line=1, center=True)
        return img
    if f < D0:
        img = Image.new('RGBA', (W, H), NIGHT + (255,))
        word_layer(img, [['Ако', 'имате', 'сайт', '–'], ['Вас.']], [[C2 + 2, C2 + 6, C2 + 10, C2 + 13], [C2 + 20]], 0, 820, BIG, f, box_line=1, center=True)
        return img
    if f < E0:
        img = BG.copy()
        word_layer(img, [['Ето', 'как', 'става:']], [[D0 + 4, D0 + 8, D0 + 12]], 0, 230, F('InterDisplay-ExtraBold.otf', 84), f, center=True, color=GOLD)
        fade_text(img, 'Пример: Renova, Пловдив · наша изработка', F('Inter-SemiBold.otf', 34), 0, 336, f, D0 + 14, color=(220, 214, 204), center=True)
        p = ease_back((f - D0) / 18)
        py = int(PY_FINAL + (1 - p) * 1500)
        if py < H:
            place_phone(img, site_screen(f), py)
            if T_TAP <= f < T_TAP + 24:
                t = (f - T_TAP) / 24
                cx = PX + 16 + 195 * SCW / 390; cy = py + 16 + SB + TAP_Y * SCW / 390
                rl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rl)
                r = 18 + 80 * ease_out(t); al = int(220 * (1 - t))
                rd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD + (al,), width=7)
                r2 = 24 * (1 - t * 0.5); rd.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=(255, 255, 255, int(160 * (1 - t))))
                img.alpha_composite(rl)
        # chips sit over the top of the phone, never over the form button
        CHIP_Y = PY_FINAL + 96
        for i, (t0, txt) in enumerate(T_CHIPS):
            t1 = T_CHIPS[i + 1][0] if i + 1 < len(T_CHIPS) else 10 ** 6
            if t0 <= f < t1:
                chip(img, txt, f - t0, CHIP_Y, left=t1 - f)
        # sent toast over the phone
        if f >= T_SENT + 4:
            t = f - T_SENT - 4; pb = ease_back(t / 12)
            L = Image.new('RGBA', (440, 300), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
            sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 40, 410, 280), 40, fill=(0, 0, 0, 120))
            L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); ld = ImageDraw.Draw(L)
            ld.rounded_rectangle((20, 20, 420, 270), 40, fill=(250, 247, 242))
            ld.ellipse((180, 46, 260, 126), fill=GOLD)
            ld.line((198, 86, 214, 102, 242, 70), fill=DARK, width=9, joint='curve')
            ft = F('InterDisplay-Bold.otf', 46); tw = ld.textlength('Изпратено', font=ft)
            ld.text((220 - tw / 2, 150), 'Изпратено', font=ft, fill=DARK)
            ft2 = F('Inter-Medium.otf', 28); tw2 = ld.textlength('22:16', font=ft2)
            ld.text((220 - tw2 / 2, 214), '22:16', font=ft2, fill=(110, 100, 88))
            L = L.resize((max(1, int(L.width * pb)), max(1, int(L.height * pb))), Image.BILINEAR)
            img.alpha_composite(L, (int(W / 2 - L.width / 2), int(1000 - L.height / 2)))
        if f >= E0 - 10:
            img.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (f - (E0 - 10)) / 10))))
        return img
    if f < F0:
        return scene_e(f)
    # scene F: gold circle wipes over the last morning frame
    img = scene_e(F0 - 1)
    p = ease_io((f - F0) / 18)
    R = int(2300 * p)
    if R > 0:
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W / 2 - R, 960 - R, W / 2 + R, 960 + R), fill=255)
        img.paste(Image.new('RGBA', (W, H), GOLD + (255,)), (0, 0), m)
    if f >= F0 + 14:
        word_layer(img, [['Имате', 'ли', 'фирма?']], [[F0 + 16, F0 + 20, F0 + 24]], 0, 570, F('InterDisplay-ExtraBold.otf', 90), f, center=True, color=DARK)
        fade_text(img, 'Първо виждате безплатно демо', F('Inter-SemiBold.otf', 44), 0, 730, f, F0 + 34, color=(40, 28, 14), center=True)
        fade_text(img, 'на сайта си. После решавате.', F('Inter-SemiBold.otf', 44), 0, 792, f, F0 + 37, color=(40, 28, 14), center=True)
        if f >= F0 + 62:
            pb = ease_back((f - F0 - 62) / 10)
            fp = F('InterDisplay-Bold.otf', 40); t1, t2 = 'Нямате? Пратете видеото', 'на познат с фирма.'
            dr = ImageDraw.Draw(img); tw = max(dr.textlength(t1, font=fp), dr.textlength(t2, font=fp)); w = int(tw + 110); h = 150
            L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
            ld.rounded_rectangle((0, 0, w - 1, h - 1), 48, fill=DARK)
            for k, tx in enumerate((t1, t2)):
                ld.text(((w - ld.textlength(tx, font=fp)) / 2, 24 + k * 54), tx, font=fp, fill=WHITE)
            L = L.resize((max(1, int(w * pb)), max(1, int(h * pb))))
            img.alpha_composite(L, (int(W / 2 - L.width / 2), int(1012 - L.height / 2)))
        tiny_brand(img, f, F0 + 80, dark=True)
    return img

TAP_Y = float(os.environ.get('TAP_Y', '624'))
_render = render
def render(f):
    img = _render(f)
    for b in (C0, C2, D0):
        k = 0
        if b - 6 <= f < b: k = (f - (b - 6) + 1) / 7
        elif b <= f < b + 4: k = 1 - (f - b + 1) / 5
        if k > 0: img.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * k))))
    return img
if __name__ == '__main__':
    json.dump(timing, open('timing.json', 'w'))
    if sys.argv[1] == 'still':
        for f in map(int, sys.argv[2:]):
            render(f).convert('RGB').save(f'/tmp/q/s{f:04d}.jpg', quality=90)
    else:
        a, b = int(sys.argv[1]), int(sys.argv[2])
        for f in range(a, b):
            render(f).convert('RGB').save(f'{OUT}/{f:04d}.jpg', quality=92)

import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, N = 1080, 1920, 30, 900
OUT = 'frames'; os.makedirs(OUT, exist_ok=True)
GOLD = (226, 168, 92); WHITE = (245, 240, 232); DARK = (14, 14, 16); MUTED = (176, 170, 158)
FD = '/usr/share/fonts/opentype/inter/'
_fc = {}
def F(name, size):
    k = (name, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + name, size)
    return _fc[k]
BIGN = 'InterDisplay-ExtraBold.otf'

def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def ease_back(t):
    t = min(max(t, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def ease_io(t): t = min(max(t, 0), 1); return 0.5 - 0.5 * math.cos(math.pi * t)

# ---------------- timeline ----------------
RM = json.load(open('renova/meta.json')); VM = json.load(open('vesdi/meta.json'))
R0, R_END = 126, 222          # renova: video frame start, last capture idx used
V0, V_END = 354, 290          # vesdi
TR0, TR1 = 340, 362           # phone swap
DUO0 = 646                    # both phones
REV = 774                     # CTA reveal
CHIPS = [
    (R0 + RM['marks']['uslugi'] - 4, R0 + RM['marks']['proekti'] - 6, 'Отделна страница за всяка услуга'),
    (R0 + RM['marks']['proekti'] + 2, TR0, 'Галерия с реални обекти'),
    (V0 + VM['marks']['what'] - 4, V0 + VM['marks']['calc'] - 6, 'Бутон „Обадете се“ винаги под ръка'),
    (V0 + VM['marks']['calc'] + 2, V0 + VM['marks']['result'] - 6, 'Калкулатор: колко материал Ви трябва'),
    (V0 + VM['marks']['result'] - 2, DUO0, 'Заявка с всички данни наведнъж'),
]
json.dump({'chips': [c[0] for c in CHIPS], 'swap': TR0, 'duo': DUO0, 'reveal': REV, 'r0': R0, 'v0': V0,
           'rcut': R0 + RM['cuts'][0], 'vcut': V0 + VM['cuts'][0],
           'typing': [V0 + 166 + i * 6 for i in range(5)], 'items': [DUO0 + 46 + i * 14 for i in range(4)]}, open('timing.json', 'w'))

# ---------------- assets ----------------
def cover(path, w, h, fy=0.5):
    im = Image.open(path).convert('RGB'); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))
PROJ = '/home/claude/renova/public/images/projects/'
PA = cover(PROJ + 'izgrazhdane-na-metalna-konstruktsiya/6.jpg', int(W * 1.12), int(H * 1.12), 0.5)
PB = cover('/home/claude/veesdi/asset/media/banner4.jpg', int(W * 1.12), int(H * 1.12), 0.6)
ys = np.linspace(0, 1, H)[:, None, None]
grad = (0.12 + 0.72 * np.clip((0.62 - ys) / 0.5, 0, 1) + 0.45 * np.clip((ys - 0.72) / 0.28, 0, 1)).astype(np.float32)
def kenburns(ph, t):
    s = 1.0 + 0.10 * t
    cw, ch = int(ph.width / s), int(ph.height / s)
    x = (ph.width - cw) // 2; y = (ph.height - ch) // 2
    im = ph.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)
    return Image.fromarray((np.asarray(im).astype(np.float32) * (1 - grad)).astype(np.uint8))

yy, xx = np.mgrid[0:H, 0:W]
bg = np.zeros((H, W, 3), np.float32) + np.array(DARK, np.float32)
d = np.sqrt(((xx - W / 2) / 950) ** 2 + ((yy - 980) / 1050) ** 2)
bg += (np.clip(1 - d, 0, 1) ** 2 * 0.2)[..., None] * np.array(GOLD, np.float32)
bg += (((xx % 60 == 0) | (yy % 60 == 0)) * 6.0)[..., None]
BG = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

def logo(draw, x, y, dark_on_gold=False):
    bx, tx, sub = (DARK, GOLD, (70, 50, 25)) if dark_on_gold else (GOLD, DARK, (190, 184, 172))
    name = DARK if dark_on_gold else WHITE
    draw.rounded_rectangle((x, y, x + 64, y + 64), 16, fill=bx)
    f = F('InterDisplay-Black.otf', 26); tw = draw.textlength('C&D', font=f)
    draw.text((x + 32 - tw / 2, y + 17), 'C&D', font=f, fill=tx)
    draw.text((x + 82, y + 6), 'CRAFT & DEPLOY', font=F(BIGN, 26), fill=name)
    draw.text((x + 82, y + 38), 'Сайтове · Пловдив', font=F('Inter-Medium.otf', 21), fill=sub)
LOGO_Y = 150
def logo_layer(gold=False):
    L = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); logo(ImageDraw.Draw(L), 60, LOGO_Y, gold); return L
LOGO_DARK = logo_layer(False); LOGO_GOLD = logo_layer(True)

def client_head(num, name, line):
    L = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((60, 0), num, font=F(BIGN, 64), fill=GOLD)
    d.text((60 + d.textlength(num, font=F(BIGN, 64)) + 22, 4), name, font=F('InterDisplay-Bold.otf', 58), fill=WHITE)
    d.text((62, 84), line, font=F('Inter-SemiBold.otf', 30), fill=MUTED)
    return L
HEAD_R = client_head('01', 'Renova', 'Ремонти до ключ · renovaplovdiv.com')
HEAD_V = client_head('02', 'Ви Ес Ди', 'Пясък, чакъл, транспорт · viesdi.com')
HEAD_Y = 250

# phone
SCW = 540; SCH = int(844 * SCW / 390); SB = 42; BZ = 16
PW, PHH = SCW + 2 * BZ, SCH + SB + 2 * BZ
PY = 400
def make_phone():
    S = 2
    im = Image.new('RGBA', (PW * S, PHH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, PW * S - 1, PHH * S - 1), 84 * S, fill=(28, 28, 32))
    d.rounded_rectangle((4 * S, 4 * S, PW * S - 5 * S, PHH * S - 5 * S), 80 * S, outline=(72, 70, 68), width=2 * S)
    m = Image.new('L', (PW * S, PHH * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((BZ * S, BZ * S, (BZ + SCW) * S, (BZ + SCH + SB) * S), 68 * S, fill=255)
    return im.resize((PW, PHH), Image.LANCZOS), m.resize((PW, PHH), Image.LANCZOS).crop((BZ, BZ, BZ + SCW, BZ + SCH + SB))
PHONE, SMASK = make_phone()
SH = Image.new('L', (PW + 160, PHH + 160), 0)
ImageDraw.Draw(SH).rounded_rectangle((80, 100, PW + 80, PHH + 90), 84, fill=150)
SH = SH.filter(ImageFilter.GaussianBlur(40)); SHADOW = Image.new('RGBA', SH.size, (0, 0, 0, 255)); SHADOW.putalpha(SH)
def status(bgc, fg):
    s = Image.new('RGB', (SCW, SB), bgc); d = ImageDraw.Draw(s)
    d.text((46, 9), '9:41', font=F('Inter-SemiBold.otf', 22), fill=fg)
    d.rounded_rectangle((SCW // 2 - 64, 7, SCW // 2 + 64, 37), 15, fill=(0, 0, 0))
    for i in range(4): d.rectangle((SCW - 112 + i * 8, 28 - i * 5, SCW - 107 + i * 8, 30), fill=fg)
    d.rounded_rectangle((SCW - 70, 14, SCW - 38, 29), 4, outline=fg, width=2); d.rectangle((SCW - 67, 17, SCW - 47, 26), fill=fg)
    return s
ST_R = status((248, 250, 250), (10, 10, 10)); ST_V = status((16, 26, 44), (240, 240, 240))

_cache = {}
def cap(site, i):
    k = (site, i)
    if k not in _cache:
        if len(_cache) > 40: _cache.clear()
        _cache[k] = Image.open(f'{site}/{i:04d}.jpg').resize((SCW, SCH), Image.LANCZOS)
    return _cache[k]
def screen(site, k, meta, last):
    k = int(min(max(k, 0), last))
    im = cap(site, k)
    c = meta['cuts'][0]
    if c <= k < c + 7 and c > 0:
        im = Image.blend(cap(site, c - 1), im, ease_io((k - c) / 7))
    s = Image.new('RGB', (SCW, SCH + SB)); s.paste(ST_R if site == 'renova' else ST_V, (0, 0)); s.paste(im, (0, SB))
    return s
def put_phone(img, scr, x, y, scale=1.0):
    ph = Image.new('RGBA', (PW, PHH), (0, 0, 0, 0)); ph.alpha_composite(PHONE)
    ph.paste(scr.convert('RGBA'), (BZ, BZ), SMASK)
    if scale != 1.0:
        ph = ph.resize((int(PW * scale), int(PHH * scale)), Image.LANCZOS)
        sh = SHADOW.resize((int(SHADOW.width * scale), int(SHADOW.height * scale)))
    else:
        sh = SHADOW
    img.alpha_composite(sh, (int(x - 80 * scale), int(y - 60 * scale)))
    img.alpha_composite(ph, (int(x), int(y)))

def fade(L, a):
    if a >= 1: return L
    al = np.asarray(L).copy(); al[..., 3] = (al[..., 3] * max(a, 0)).astype(np.uint8); return Image.fromarray(al)

def words(img, lines, x, y, size, f, box=None, color=WHITE, boxcol=GOLD, boxtext=DARK, lh=1.08, center=False):
    font = F(BIGN, size); d = ImageDraw.Draw(img)
    for li, (ws, starts) in enumerate(lines):
        ly = y + li * int(size * lh)
        sp = d.textlength(' ', font=font)
        tw = sum(d.textlength(w, font=font) for w in ws) + sp * (len(ws) - 1)
        cx = (W - tw) / 2 if center else x
        if box == li and f >= starts[0]:
            p = ease_out((f - starts[0]) / 8)
            d.rounded_rectangle((cx - 16, ly + 4, cx - 16 + (tw + 32) * p, ly + size + 18), 14, fill=boxcol)
        for w, st in zip(ws, starts):
            ww = d.textlength(w, font=font)
            if f >= st:
                p = ease_back((f - st) / 9); sz = max(4, int(size * (0.55 + 0.45 * p)))
                a = int(255 * min(1, (f - st) / 4))
                col = boxtext if box == li else color
                tl = Image.new('RGBA', (int(ww) + 60, size + 50), (0, 0, 0, 0))
                ImageDraw.Draw(tl).text((0, 0), w, font=F(BIGN, sz), fill=col + (a,))
                img.alpha_composite(tl, (int(cx), int(ly + (size - sz) * 0.7)))
            cx += ww + sp

def chip(img, text, t, t_out, y):
    if t < 0: return
    d = ImageDraw.Draw(img); fnt = F('Inter-SemiBold.otf', 34)
    tw = d.textlength(text, font=fnt); w = int(tw + 112); h = 80
    p = ease_back(t / 10); a = min(1, t / 5)
    if t_out is not None and t_out < 8:
        a = min(a, t_out / 8)
    L = Image.new('RGBA', (w + 4, h + 4), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    ld.rounded_rectangle((0, 0, w, h), 40, fill=WHITE)
    ld.ellipse((12, 12, 68, 68), fill=GOLD)
    ld.line((26, 41, 37, 52), fill=DARK, width=7); ld.line((36, 52, 55, 29), fill=DARK, width=7)
    ld.text((86, 20), text, font=fnt, fill=DARK)
    s = max(0.05, p)
    L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.LANCZOS)
    img.alpha_composite(fade(L, a), (int(W / 2 - L.width / 2), int(y + h / 2 - L.height / 2)))

def label_chip(img, text, a, y):
    d = ImageDraw.Draw(img); fnt = F('Inter-SemiBold.otf', 32); tw = d.textlength(text, font=fnt)
    L = Image.new('RGBA', (int(tw) + 60, 64), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    ld.rounded_rectangle((0, 0, tw + 56, 62), 31, fill=(20, 20, 22, 200), outline=GOLD + (255,), width=2)
    ld.text((28, 13), text, font=fnt, fill=WHITE)
    img.alpha_composite(fade(L, a), (60, y))

PX = (W - PW) // 2
ITEMS = ['Сайт за Вашата фирма', 'Да Ви намират в Google', 'Профил в Google Карти', 'Реклами във Facebook и Instagram']
def render(f):
    # ---------- hook ----------
    if f < 128:
        img = kenburns(PA if f < 56 else PB, (f if f < 56 else f - 56) / 72).convert('RGBA')
        img.alpha_composite(LOGO_DARK)
        words(img, [(['Две', 'фирми'], [6, 11]), (['от', 'Пловдив.'], [16, 21]), (['Два', 'нови', 'сайта.'], [62, 67, 72])],
              60, 330, 108, f, box=2)
        if f >= 8:
            txt = 'Ремонти · Renova' if f < 56 else 'Пясък и чакъл · Ви Ес Ди'
            a = min(1, ((f - 8) if f < 56 else (f - 56)) / 8)
            label_chip(img, txt, a, 1500)
        if f < 106: return img
        hook = img
    base = BG.copy()
    if f < 128:
        p = ease_io((f - 106) / 22); cut = int(H * (1 - p))
        fr = hook.copy(); fr.paste(base.crop((0, cut, W, H)), (0, cut))
        ImageDraw.Draw(fr).rectangle((0, cut - 6, W, cut), fill=GOLD + (255,))
        return fr
    img = base
    if f < REV + 20:
        img.alpha_composite(LOGO_DARK)
    # ---------- client segments ----------
    if f < DUO0:
        # headers
        if f < TR0 + 10:
            a = min(1, (f - 120) / 12) * (1 - max(0, min(1, (f - TR0 + 8) / 10)))
            img.alpha_composite(fade(HEAD_R, a), (0, HEAD_Y))
        if f >= TR0 + 6:
            a = min(1, (f - TR0 - 6) / 12)
            img.alpha_composite(fade(HEAD_V, a), (0, HEAD_Y))
        # renova phone
        if f < TR1:
            p = ease_back((f - 120) / 18); y = PY + (1 - p) * 1400
            x = PX - ease_io((f - TR0) / (TR1 - TR0)) * 1100 if f >= TR0 else PX
            put_phone(img, screen('renova', f - R0, RM, R_END), x, y)
        if f >= TR0:
            x = PX + (1 - ease_out((f - TR0) / (TR1 - TR0 + 4))) * 1100
            put_phone(img, screen('vesdi', f - V0, VM, V_END), x, PY)
        for (t0, t1, txt) in CHIPS:
            if t0 <= f < t1:
                chip(img, txt, f - t0, t1 - f, 1626)
        return img
    # ---------- what we can do ----------
    if f < REV + 24:
        p = ease_io((f - DUO0) / 20); sc = 1 - 0.5 * p
        w = PW * sc
        xr = -PW + (150 + PW) * ease_out((f - DUO0) / 22)
        xv = PX + (W - 150 - w - PX) * p
        y = PY + (1080 - PY) * p
        put_phone(img, screen('renova', 0, RM, R_END), xr, y, sc)
        put_phone(img, screen('vesdi', 0, VM, V_END), xv, y, sc)
        words(img, [(['Какво', 'можем'], [DUO0 + 10, DUO0 + 15]), (['да', 'направим'], [DUO0 + 20, DUO0 + 25]), (['за', 'Вас?'], [DUO0 + 30, DUO0 + 35])],
              60, 270, 92, f, box=2)
        d = ImageDraw.Draw(img); fi = F('Inter-SemiBold.otf', 46)
        for i, txt in enumerate(ITEMS):
            st = DUO0 + 46 + i * 14
            if f >= st:
                pp = ease_back((f - st) / 9); a = min(1, (f - st) / 5)
                L = Image.new('RGBA', (W, 90), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
                ld.ellipse((60, 8, 120, 68), fill=GOLD)
                ld.line((75, 38, 87, 50), fill=DARK, width=7); ld.line((86, 50, 106, 26), fill=DARK, width=7)
                ld.text((142, 9), txt, font=fi, fill=WHITE)
                img.alpha_composite(fade(L, a), (int((1 - pp) * -120), 600 + i * 104))
    # ---------- CTA ----------
    if f >= REV:
        p = ease_io((f - REV) / 20); R = int(2300 * p)
        if R > 0:
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W / 2 - R, 980 - R, W / 2 + R, 980 + R), fill=255)
            img.paste(Image.new('RGBA', (W, H), GOLD + (255,)), (0, 0), m)
        if f >= REV + 18:
            img.alpha_composite(LOGO_GOLD)
            words(img, [(['Да', 'помогнем'], [REV + 20, REV + 25]), (['и', 'на', 'Вашата'], [REV + 32, REV + 35, REV + 38]), (['фирма?'], [REV + 46])],
                  80, 480, 112, f, box=2, color=DARK, boxcol=DARK, boxtext=GOLD)
            if f >= REV + 58:
                a = int(255 * min(1, (f - REV - 58) / 10))
                L = Image.new('RGBA', (W, 120), (0, 0, 0, 0)); ld = ImageDraw.Draw(L); ft = F('Inter-SemiBold.otf', 40)
                ld.text((80, 0), 'Правим Ви демо безплатно,', font=ft, fill=(40, 28, 14, a))
                ld.text((80, 54), 'преди да платите.', font=ft, fill=(40, 28, 14, a))
                img.alpha_composite(L, (0, 880))
            if f >= REV + 72:
                pb = ease_back((f - REV - 72) / 10); fp = F('InterDisplay-Bold.otf', 46); txt = 'Пишете ни на лично'
                tw = ImageDraw.Draw(img).textlength(txt, font=fp); w = int(tw + 116); h = 116
                L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
                ld.rounded_rectangle((0, 0, w - 1, h - 1), 58, fill=DARK); ld.text((58, 30), txt, font=fp, fill=WHITE)
                L = L.resize((max(1, int(w * pb)), max(1, int(h * pb))))
                img.alpha_composite(L, (80, int(1060 + 58 - L.height / 2)))
            if f >= REV + 84:
                a = int(255 * min(1, (f - REV - 84) / 10))
                L = Image.new('RGBA', (W, 80), (0, 0, 0, 0))
                ImageDraw.Draw(L).text((80, 0), '@craftanddeploy', font=F('InterDisplay-Bold.otf', 48), fill=DARK + (a,))
                img.alpha_composite(L, (0, 1230))
    return img

if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for f in range(a, b):
        render(f).convert('RGB').save(f'{OUT}/{f:04d}.jpg', quality=92)

import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, N = 1080, 1920, 30, 900
OUT = 'frames'; os.makedirs(OUT, exist_ok=True)
GOLD = (226, 168, 92); WHITE = (245, 240, 232); DARK = (14, 14, 16)
FD = '/usr/share/fonts/opentype/inter/'
def F(name, size): return ImageFont.truetype(FD + name, size)
BIG = F('InterDisplay-ExtraBold.otf', 104)
MID = F('InterDisplay-Bold.otf', 46)
SM = F('Inter-SemiBold.otf', 30)
CHIP = F('Inter-SemiBold.otf', 36)
CHIPN = F('InterDisplay-ExtraBold.otf', 34)
PROJ = '/home/claude/renova/public/images/projects/'

plan = json.load(open('scroll/plan.json'))
idx = [i for i in range(len(plan['ys'])) if not (162 <= i < 186)]  # drop one hold
SCROLL_START = 150
def scroll_frame(f):
    k = min(max(f - SCROLL_START, 0), len(idx) - 1)
    return f'scroll/{idx[k]:04d}.jpg'
def sf(i): return SCROLL_START + i  # scroll index -> video frame
T_CHIPS = [(sf(66) - 6, 'Вижда всички Ваши услуги'),
           (sf(319) - 6, 'Разбира, че огледът е безплатен'),
           (sf(383) - 6, 'Разглежда реални обекти'),
           (sf(565) - 6, 'Звъни с едно докосване')]
T_TAP = sf(578); T_RING = T_TAP + 8
T_REVEAL = 790
json.dump({'chips': [c[0] for c in T_CHIPS], 'tap': T_TAP, 'ring': T_RING, 'reveal': T_REVEAL}, open('timing.json', 'w'))

def ease_out(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def ease_back(t):
    t = min(max(t, 0), 1); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def ease_io(t): t = min(max(t, 0), 1); return 0.5 - 0.5 * math.cos(math.pi * t)

# ---------- static layers ----------
def cover(path, w, h, fy=0.5):
    im = Image.open(path).convert('RGB'); r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))
PH1 = cover(PROJ + 'izgrazhdane-na-metalna-konstruktsiya/6.jpg', int(W * 1.12), int(H * 1.12), 0.5)
PH2 = cover(PROJ + 'nova-kuhnya-s-individualen-3d-proekt/1.jpg', int(W * 1.12), int(H * 1.12))
grad = np.zeros((H, W, 1), np.float32)
ys = np.linspace(0, 1, H)[:, None, None]
grad = (0.15 + 0.7 * np.clip((0.55 - ys) / 0.45, 0, 1) + 0.35*np.clip((ys-0.8)/0.2,0,1)).astype(np.float32)
def kenburns(ph, t):
    s = 1.0 + 0.10 * t
    cw, ch = int(PH1.width / s), int(PH1.height / s)
    x = (ph.width - cw) // 2; y = (ph.height - ch) // 2
    im = ph.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32) * (1 - grad)
    return Image.fromarray(a.astype(np.uint8))

# dark background with soft gold glow + fine grid
bg = np.zeros((H, W, 3), np.float32) + np.array(DARK, np.float32)
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - 1000) / 1000) ** 2)
glow = np.clip(1 - d, 0, 1) ** 2 * 0.22
bg += glow[..., None] * np.array(GOLD, np.float32)
grid = ((xx % 60 == 0) | (yy % 60 == 0)) * 6.0
bg += grid[..., None]
BG = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))

# header
def logo(draw, x, y):
    draw.rounded_rectangle((x, y, x + 64, y + 64), 16, fill=GOLD)
    f = F('InterDisplay-Black.otf', 26); tw = draw.textlength('C&D', font=f)
    draw.text((x + 32 - tw / 2, y + 17), 'C&D', font=f, fill=DARK)
    draw.text((x + 82, y + 6), 'CRAFT & DEPLOY', font=F('InterDisplay-ExtraBold.otf', 26), fill=WHITE)
    draw.text((x + 82, y + 38), 'Сайтове · Пловдив', font=F('Inter-Medium.otf', 21), fill=(190, 184, 172))
HEAD = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); hd = ImageDraw.Draw(HEAD)
logo(hd, 60, 64)
hd.text((60, 170), 'Renova', font=MID, fill=WHITE)
hd.text((60, 226), 'renovaplovdiv.com', font=F('Inter-SemiBold.otf', 32), fill=GOLD)
hd.text((W - 60 - hd.textlength('Ремонти до ключ', font=SM), 236), 'Ремонти до ключ', font=SM, fill=(170, 164, 152))

# phone
SCW, SCH = 600, 1298; SB = 46
PW, PHH = SCW + 36, SCH + SB + 36
PX, PY_FINAL = (W - PW) // 2, 330
def make_phone():
    S = 2
    im = Image.new('RGBA', (PW * S, PHH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, PW * S - 1, PHH * S - 1), 92 * S, fill=(28, 28, 32))
    d.rounded_rectangle((4 * S, 4 * S, PW * S - 5 * S, PHH * S - 5 * S), 88 * S, outline=(70, 68, 66), width=2 * S)
    mask = Image.new('L', (PW * S, PHH * S), 0); md = ImageDraw.Draw(mask)
    md.rounded_rectangle((18 * S, 18 * S, (18 + SCW) * S, (18 + SCH + SB) * S), 74 * S, fill=255)
    return im.resize((PW, PHH), Image.LANCZOS), mask.resize((PW, PHH), Image.LANCZOS)
PHONE, SMASK = make_phone()
SHADOW = Image.new('L', (PW + 160, PHH + 160), 0)
ImageDraw.Draw(SHADOW).rounded_rectangle((80, 100, PW + 80, PHH + 90), 92, fill=150)
SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(40))
STATUS = Image.new('RGB', (SCW, SB), (248, 250, 250)); sd = ImageDraw.Draw(STATUS)
sd.text((52, 10), '9:41', font=F('Inter-SemiBold.otf', 24), fill=(10, 10, 10))
sd.rounded_rectangle((SCW // 2 - 70, 8, SCW // 2 + 70, 40), 16, fill=(0, 0, 0))
for i in range(4): sd.rectangle((SCW - 120 + i * 9, 30 - i * 5, SCW - 114 + i * 9, 32), fill=(10, 10, 10))
sd.rounded_rectangle((SCW - 76, 16, SCW - 40, 32), 4, outline=(10, 10, 10), width=2)
sd.rectangle((SCW - 73, 19, SCW - 50, 29), fill=(10, 10, 10))

def screen(f):
    s = Image.new('RGB', (SCW, SCH + SB))
    s.paste(STATUS, (0, 0))
    s.paste(Image.open(scroll_frame(f)).resize((SCW, SCH), Image.LANCZOS), (0, SB))
    return s

# words
def word_layer(img, lines, f0s, x, y, font, f, box_line=None, color=WHITE, lh=1.06):
    d = ImageDraw.Draw(img)
    for li, (words, starts) in enumerate(zip(lines, f0s)):
        cx = x; ly = y + li * int(font.size * lh)
        boxed = (box_line == li)
        if boxed:
            first = starts[0]
            if f >= first:
                tw = sum(d.textlength(w + ' ', font=font) for w in words) - d.textlength(' ', font=font)
                p = ease_out((f - first) / 8)
                d.rounded_rectangle((cx - 16, ly + 6, cx - 16 + (tw + 32) * p, ly + font.size + 18), 14, fill=GOLD)
        for w, st in zip(words, starts):
            ww = d.textlength(w + ' ', font=font)
            if f >= st:
                p = ease_back((f - st) / 9)
                sz = max(4, int(font.size * (0.55 + 0.45 * p)))
                fn = ImageFont.truetype(font.path, sz)
                a = int(255 * min(1, (f - st) / 4))
                col = DARK if boxed else color
                tl = Image.new('RGBA', (int(ww) + 40, font.size + 40), (0, 0, 0, 0))
                ImageDraw.Draw(tl).text((0, 0), w, font=fn, fill=col + (a,))
                oy = (font.size - sz) * 0.7
                img.alpha_composite(tl, (int(cx), int(ly + oy)))
            cx += ww

def chip(img, text, n, t, y):
    d = ImageDraw.Draw(img)
    tw = d.textlength(text, font=CHIP)
    w = int(tw + 130); h = 84
    p = ease_back(t / 10)
    if p <= 0: return
    x = (W - w) // 2
    L = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    ld.rounded_rectangle((0, 0, w, h), 42, fill=WHITE)
    ld.ellipse((12, 12, 72, 72), fill=GOLD)
    nt = str(n); nw = ld.textlength(nt, font=CHIPN)
    ld.text((42 - nw / 2, 22), nt, font=CHIPN, fill=DARK)
    ld.text((92, 22), text, font=CHIP, fill=DARK)
    s = max(0.05, p)
    L2 = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.LANCZOS)
    a = min(1, t / 5)
    if a < 1:
        al = np.asarray(L2).copy(); al[..., 3] = (al[..., 3] * a).astype(np.uint8); L2 = Image.fromarray(al)
    img.alpha_composite(L2, (int(W / 2 - L2.width / 2 + 10 * s), int(y + h / 2 - L2.height / 2)))

def render(f):
    img = None
    if f < 146:
        ph = PH1 if f < 60 else PH2
        t = (f if f < 60 else f - 60) / 72
        img = kenburns(ph, t).convert('RGBA')
        if f < 60:
            word_layer(img, [['Някой', 'търси'], ['„ремонт', 'Пловдив“']], [[6, 12], [22, 28]], 70, 300, BIG, f, box_line=1)
        else:
            g = f
            word_layer(img, [['Какво', 'вижда'], ['за', '30', 'секунди?']], [[64, 70], [80, 84, 88]], 70, 300, BIG, g, box_line=1)
        if f >= 6:
            d = ImageDraw.Draw(img); a = int(255 * min(1, (f - 6) / 10))
            tl = Image.new('RGBA', (W, 60), (0, 0, 0, 0))
            ImageDraw.Draw(tl).text((70, 0), 'Истински клиент · Renova, Пловдив', font=SM, fill=WHITE + (a,))
            img.alpha_composite(tl, (0, 580))
        # small header on hook too
        hl = Image.new('RGBA', (W, 160), (0, 0, 0, 0)); logo(ImageDraw.Draw(hl), 60, 64); img.alpha_composite(hl, (0, 0))
    if f >= 124:
        base = BG.convert('RGBA')
        # wipe up
        if f < 146:
            p = ease_io((f - 124) / 22)
            hook = img
            cut = int(H * (1 - p))
            base = base.copy()
            frame = hook.copy(); frame.paste(base.crop((0, cut, W, H)), (0, cut))
            ImageDraw.Draw(frame).rectangle((0, cut - 6, W, cut), fill=GOLD + (255,))
            img = frame
            if f < 138: return img
        else:
            img = base.copy()
        # header fade
        ha = min(1, (f - 138) / 12)
        if ha > 0:
            hh = np.asarray(HEAD).copy(); hh[..., 3] = (hh[..., 3] * ha).astype(np.uint8)
            img.alpha_composite(Image.fromarray(hh))
        # phone rise
        p = ease_back((f - 138) / 18)
        py = int(PY_FINAL + (1 - p) * 1400)
        if py < H:
            sh = Image.new('RGBA', SHADOW.size, (0, 0, 0, 255)); sh.putalpha(SHADOW)
            img.alpha_composite(sh, (PX - 80, py - 60))
            img.alpha_composite(PHONE, (PX, py))
            sc = screen(f).convert('RGBA')
            m = SMASK.crop((18, 18, 18 + SCW, 18 + SCH + SB))
            # dim at ring
            if f >= T_RING:
                k = min(1, (f - T_RING) / 8) * 0.78
                sc = Image.blend(sc, Image.new('RGBA', sc.size, (0, 0, 0, 255)), k)
            img.paste(sc, (PX + 18, py + 18), m)
            # tap ripple
            if T_TAP <= f < T_TAP + 22:
                t = (f - T_TAP) / 22
                cx = PX + 18 + 143 * SCW / 390; cy = py + 18 + SB + 285 * SCW / 390
                rl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rl)
                r = 20 + 70 * ease_out(t); a = int(200 * (1 - t))
                rd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD + (a,), width=6)
                r2 = 26 * (1 - t * 0.5); rd.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=(255, 255, 255, int(150 * (1 - t))))
                img.alpha_composite(rl)
            # ringing
            if f >= T_RING:
                t = f - T_RING
                rl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rl)
                cx, cy = W / 2, py + 560
                for k in range(3):
                    ph_ = ((t + k * 10) % 30) / 30
                    r = 90 + 220 * ph_; a = int(160 * (1 - ph_) * min(1, t / 6))
                    rd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD + (a,), width=5)
                pa = ease_back(t / 10)
                R = 90 * pa
                rd.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GOLD + (255,))
                # handset glyph
                if pa > 0.3:
                    wob = math.sin(t * 1.6) * 10 if t < 40 else 0
                    hs = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); hd2 = ImageDraw.Draw(hs)
                    hd2.rounded_rectangle((48, 18, 112, 142), 14, fill=DARK)
                    hd2.rounded_rectangle((55, 32, 105, 122), 6, fill=GOLD)
                    hd2.rounded_rectangle((70, 24, 90, 28), 2, fill=GOLD)
                    hd2.ellipse((75, 127, 85, 137), fill=GOLD)
                    hs = hs.rotate(wob, resample=Image.BICUBIC).resize((int(150 * pa), int(150 * pa)))
                    rl.alpha_composite(hs, (int(cx - hs.width / 2), int(cy - hs.height / 2)))
                img.alpha_composite(rl)
                word_layer(img, [['Звънят', 'Ви.']], [[T_RING + 10, T_RING + 16]], 0, 0, BIG, f) if False else None
                # centered big text
                d = ImageDraw.Draw(img)
                if t >= 10:
                    txt = 'Звънят Ви.'; fb = F('InterDisplay-ExtraBold.otf', 112)
                    tw = d.textlength(txt, font=fb); pb = ease_back((t - 10) / 10)
                    L = Image.new('RGBA', (int(tw) + 80, 170), (0, 0, 0, 0))
                    ImageDraw.Draw(L).text((40, 10), txt, font=fb, fill=WHITE)
                    L = L.resize((max(1, int(L.width * pb)), max(1, int(L.height * pb))))
                    img.alpha_composite(L, (int(W / 2 - L.width / 2), int(py + 860 - L.height / 2)))
        # chips
        for i, (t0, txt) in enumerate(T_CHIPS):
            t1 = T_CHIPS[i + 1][0] if i + 1 < len(T_CHIPS) else T_RING
            if t0 <= f < t1:
                chip(img, txt, i + 1, f - t0, 1745)
        # CTA reveal
        if f >= T_REVEAL - 2:
            p = ease_io((f - T_REVEAL) / 20)
            R = int(2300 * p)
            if R > 0:
                m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W / 2 - R, 1000 - R, W / 2 + R, 1000 + R), fill=255)
                cta = Image.new('RGBA', (W, H), GOLD + (255,))
                img.paste(cta, (0, 0), m)
            if f >= T_REVEAL + 18:
                d = ImageDraw.Draw(img)
                hl = Image.new('RGBA', (W, 160), (0, 0, 0, 0)); hd3 = ImageDraw.Draw(hl)
                hd3.rounded_rectangle((60, 64, 124, 128), 16, fill=DARK)
                fC = F('InterDisplay-Black.otf', 26); hd3.text((92 - hd3.textlength('C&D', font=fC) / 2, 81), 'C&D', font=fC, fill=GOLD)
                hd3.text((142, 70), 'CRAFT & DEPLOY', font=F('InterDisplay-ExtraBold.otf', 26), fill=DARK)
                hd3.text((142, 102), 'Сайтове · Пловдив', font=F('Inter-Medium.otf', 21), fill=(70, 50, 25))
                img.alpha_composite(hl)
                word_layer(img, [['Искате', 'ли'], ['и', 'Вие', 'такъв?']], [[T_REVEAL + 20, T_REVEAL + 26], [T_REVEAL + 34, T_REVEAL + 38, T_REVEAL + 42]], 80, 720, F('InterDisplay-ExtraBold.otf', 112), f, color=DARK)
                if f >= T_REVEAL + 54:
                    a = int(255 * min(1, (f - T_REVEAL - 54) / 10))
                    L = Image.new('RGBA', (W, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
                    ft = F('Inter-SemiBold.otf', 38)
                    ld.text((80, 0), 'Правим Ви демо безплатно,', font=ft, fill=(40, 28, 14, a))
                    ld.text((80, 52), 'преди да платите.', font=ft, fill=(40, 28, 14, a))
                    img.alpha_composite(L, (0, 1000))
                if f >= T_REVEAL + 68:
                    pb = ease_back((f - T_REVEAL - 68) / 10)
                    fp = F('InterDisplay-Bold.otf', 44); txt = 'Пишете ни на лично'
                    tw = d.textlength(txt, font=fp); w = int(tw + 110); h = 110
                    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
                    ld.rounded_rectangle((0, 0, w - 1, h - 1), 55, fill=DARK)
                    ld.text((55, 28), txt, font=fp, fill=WHITE)
                    L = L.resize((max(1, int(w * pb)), max(1, int(h * pb))))
                    img.alpha_composite(L, (80, int(1180 + 55 - L.height / 2)))
                if f >= T_REVEAL + 80:
                    a = int(255 * min(1, (f - T_REVEAL - 80) / 10))
                    L = Image.new('RGBA', (W, 80), (0, 0, 0, 0))
                    ImageDraw.Draw(L).text((80, 0), '@craftanddeploy', font=F('InterDisplay-Bold.otf', 46), fill=DARK + (a,))
                    img.alpha_composite(L, (0, 1350))
    return img

if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for f in range(a, b):
        render(f).convert('RGB').save(f'{OUT}/{f:04d}.jpg', quality=92)

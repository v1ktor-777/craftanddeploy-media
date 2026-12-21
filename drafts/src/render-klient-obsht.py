"""General reel: „Колко клиенти изпуснахте снощи?“ — any small business."""
import os, sys, json, math
exec(open('/home/user/reelg/base.py').read())
VCAP = '/home/user/reelg/vesdi/'
vmeta = json.load(open(VCAP + 'meta.json'))

# neutral night background (any business): navy radial glow + faint grid
_d = np.sqrt(((xx - W / 2) / 1000) ** 2 + ((yy - 760) / 1100) ** 2)
_nb = np.zeros((H, W, 3), np.float32) + np.array([7, 10, 20], np.float32)
_nb += (np.clip(1 - _d, 0, 1) ** 2)[..., None] * np.array([30, 44, 86], np.float32)
_nb += (((xx % 60 == 0) | (yy % 60 == 0)) * 4.0)[..., None]
NIGHT_G = Image.fromarray(np.clip(_nb, 0, 255).astype(np.uint8)).convert('RGBA')
def night_bg(f): return NIGHT_G.copy()

# ---------------- timeline ----------------
A0 = 0
B0 = 72                                    # searches montage
SEARCHES = [('21:47', 'фризьор Пловдив'),
            ('22:30', 'зъболекар спешно'),
            ('23:14', 'ВиК майстор Пловдив'),
            ('00:05', 'ресторант за събота')]
SEG = 62
C0 = B0 + SEG * len(SEARCHES)              # truth cards
CARD = 72
C1, C2, C3 = C0, C0 + CARD, C0 + CARD + 92
D0 = C3 + 80                               # proof: two real sites
DLEN = 250
PROOF_CHIPS = [(D0 + 20, 'Показва услугите Ви'), (D0 + 72, 'Удобен на телефона'), (D0 + 124, 'Приема запитвания'), (D0 + 176, 'Важи и за салон, кабинет, ресторант')]
E0 = D0 + DLEN
NOTIFS = [(E0 + 28, 'Мария', '21:49', 'Имате ли свободен час утре?'),
          (E0 + 44, 'Георги', '23:16', 'Може ли оферта?'),
          (E0 + 60, 'Иван', '00:07', 'Имате ли маса за 6 в събота?')]
T_SLEPT = E0 + 84
F0 = T_SLEPT + 17 + 60
N = F0 + 210
timing = dict(B0=B0, SEG=SEG, C1=C1, C2=C2, C3=C3, D0=D0, E0=E0, F0=F0, N=N, slept=T_SLEPT,
              chips=[c[0] for c in PROOF_CHIPS], notifs=[n[0] for n in NOTIFS],
              queries=[len(q) for _, q in SEARCHES])

# ---------------- search phone ----------------
def sb_dark(t): return status_bar(t, False)
SBD = {t: sb_dark(t) for t, _ in SEARCHES}
def search_screen_g(f):
    i = min(len(SEARCHES) - 1, (f - B0) // SEG); tloc = f - B0 - i * SEG
    tm_, q = SEARCHES[i]
    s = Image.new('RGB', (SCW, SCH + SB), (16, 18, 24)); sd = ImageDraw.Draw(s)
    s.paste(SBD[tm_], (0, 0))
    y0 = SB + 70
    sd.rounded_rectangle((28, y0, SCW - 28, y0 + 84), 42, fill=(38, 41, 50))
    sd.ellipse((56, y0 + 24, 86, y0 + 54), outline=(170, 172, 180), width=4)
    sd.line((82, y0 + 50, 96, y0 + 64), fill=(170, 172, 180), width=5)
    n = max(0, min(len(q), tloc - 4)) if tloc >= 4 else 0
    ft = F('Inter-Medium.otf', 29)
    sd.text((114, y0 + 24), q[:n] if n else 'Търсене…', font=ft, fill=(240, 240, 240) if n else (120, 122, 130))
    tr = 4 + len(q) + 4
    if tloc < tr and (tloc // 6) % 2 == 0:
        cx = 114 + sd.textlength(q[:n], font=ft) + 3 if n else 112
        sd.rectangle((cx, y0 + 22, cx + 3, y0 + 62), fill=GOLD)
    for k in range(4):
        t = tloc - tr - k * 3
        if t < 0: continue
        p = ease_out(t / 8)
        yk = y0 + 140 + k * 230 + int((1 - p) * 50); c = int(255 * p)
        L = Image.new('RGBA', (SCW, 220), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
        ld.rounded_rectangle((28, 0, SCW - 28, 200), 26, fill=(30, 33, 42, c))
        ld.rounded_rectangle((56, 32, 280, 52), 10, fill=(80, 86, 100, c))
        ld.rounded_rectangle((56, 74, SCW - 70, 92), 9, fill=(58, 62, 74, c))
        ld.rounded_rectangle((56, 106, SCW - 130, 124), 9, fill=(58, 62, 74, c))
        ld.rounded_rectangle((56, 148, 190, 174), 13, fill=(52, 56, 68, c))
        s.paste(L, (0, yk), L)
    return s

# ---------------- small phones for proof ----------------
S_SCW = 400; S_SCH = int(S_SCW * 844 / 390); S_SB = 32
S_PW, S_PH = S_SCW + 24, S_SCH + S_SB + 24
def make_small_phone():
    S = 2
    im = Image.new('RGBA', (S_PW * S, S_PH * S), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, S_PW * S - 1, S_PH * S - 1), 62 * S, fill=(28, 28, 32))
    dd.rounded_rectangle((3 * S, 3 * S, S_PW * S - 4 * S, S_PH * S - 4 * S), 59 * S, outline=(70, 68, 66), width=2 * S)
    m = Image.new('L', (S_PW * S, S_PH * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((12 * S, 12 * S, (12 + S_SCW) * S, (12 + S_SCH + S_SB) * S), 50 * S, fill=255)
    return im.resize((S_PW, S_PH), Image.LANCZOS), m.resize((S_PW, S_PH), Image.LANCZOS).crop((12, 12, 12 + S_SCW, 12 + S_SCH + S_SB))
SPHONE, SMASK2 = make_small_phone()
SSH = Image.new('L', (S_PW + 120, S_PH + 120), 0)
ImageDraw.Draw(SSH).rounded_rectangle((60, 76, S_PW + 60, S_PH + 66), 62, fill=140)
SSH = SSH.filter(ImageFilter.GaussianBlur(30)); SSHR = Image.new('RGBA', SSH.size, (0, 0, 0, 255)); SSHR.putalpha(SSH)
def small_status(bgc, fg):
    s = Image.new('RGB', (S_SCW, S_SB), bgc); sd = ImageDraw.Draw(s)
    sd.text((34, 5), '23:16', font=F('Inter-SemiBold.otf', 17), fill=fg)
    sd.rounded_rectangle((S_SCW // 2 - 46, 5, S_SCW // 2 + 46, 27), 11, fill=(0, 0, 0))
    sd.rounded_rectangle((S_SCW - 52, 10, S_SCW - 26, 22), 3, outline=fg, width=2)
    return s
SS_R = small_status((248, 250, 250), (10, 10, 10)); SS_V = small_status((17, 34, 64), (240, 240, 240))
def small_screen(path, sbar):
    s = Image.new('RGB', (S_SCW, S_SCH + S_SB)); s.paste(sbar, (0, 0))
    s.paste(Image.open(path).resize((S_SCW, S_SCH), Image.BILINEAR), (0, S_SB)); return s
GAP = 30
SPX1 = (W - 2 * S_PW - GAP) // 2; SPX2 = SPX1 + S_PW + GAP; SPY = 470

def notif(img, t, y, name, tm_, msg):
    p = ease_back(t / 12)
    if t < 0: return
    cw, chh = 800, 176; x = (W - cw) // 2; yy_ = int(y - (1 - p) * 120)
    L = Image.new('RGBA', (cw + 60, chh + 70), (0, 0, 0, 0))
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((14, 20, cw + 14, chh + 20), 40, fill=(0, 0, 0, 90))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); ld = ImageDraw.Draw(L)
    ld.rounded_rectangle((0, 0, cw, chh), 40, fill=(250, 247, 242, 246))
    ld.rounded_rectangle((30, 34, 100, 104), 18, fill=GOLD)
    ld.rectangle((47, 53, 83, 81), outline=DARK, width=4); ld.line((47, 53, 65, 70, 83, 53), fill=DARK, width=4)
    ld.text((124, 22), f'{tm_} · Имейл', font=F('InterDisplay-Bold.otf', 29), fill=DARK)
    ld.text((124, 60), f'Запитване от {name}', font=F('InterDisplay-Bold.otf', 38), fill=DARK)
    ld.text((124, 112), msg, font=F('Inter-Regular.otf', 31), fill=(60, 54, 46))
    al = min(1, t / 5)
    la = np.asarray(L).copy(); la[..., 3] = (la[..., 3] * al).astype(np.uint8)
    img.alpha_composite(Image.fromarray(la), (x, yy_))

# ---------------- scenes ----------------
def scene_e(f):
    p = min(1, (f - E0) / 30)
    img = DAWN[int(round(p * 20))].copy()
    a = min(1, (f - E0) / 10)
    clock(img, '08:00', W / 2, 500, 230, alpha=a, blink=False)
    fade_text(img, 'На сутринта', F('InterDisplay-Bold.otf', 50), 0, 290, f, E0 + 6, center=True, color=(220, 214, 204))
    for k, (t0, name, tm_, msg) in enumerate(NOTIFS):
        notif(img, f - t0, 670 + k * 200, name, tm_, msg)
    word_layer(img, [['Сайтът', 'работи,'], ['докато', 'спите.']], [[T_SLEPT, T_SLEPT + 5], [T_SLEPT + 12, T_SLEPT + 17]], 0, 1290,
               F('InterDisplay-ExtraBold.otf', 92), f, box_line=1, center=True, color=WHITE, box_color=DARK, box_text=GOLD)
    return img

def card(lines, starts, f, y=800, box_line=None):
    img = Image.new('RGBA', (W, H), NIGHT + (255,))
    word_layer(img, lines, starts, 0, y, BIG, f, box_line=box_line, center=True)
    return img

def render0(f):
    if f < B0:
        img = night_bg(f)
        word_layer(img, [['Колко', 'клиенти'], ['изпуснахте'], ['снощи?']], [[-20, -20], [6], [14]], 0, 700, F('InterDisplay-ExtraBold.otf', 112), f, box_line=2, center=True)
        return img
    if f < C0:
        img = night_bg(f)
        i = min(len(SEARCHES) - 1, (f - B0) // SEG); tloc = f - B0 - i * SEG
        fade_text(img, 'Всяка вечер в Пловдив хората търсят:', F('InterDisplay-Bold.otf', 46), 0, 280, f, B0 + 4, center=True, color=(220, 214, 204))
        # big time above phone, re-pops on each search
        pb = ease_back(tloc / 8)
        L = Image.new('RGBA', (W, 200), (0, 0, 0, 0))
        clock(L, SEARCHES[i][0], W / 2, 100, int(120 * (0.7 + 0.3 * pb)), blink=False, color=GOLD)
        img.alpha_composite(L, (0, 330))
        qf = F('InterDisplay-Bold.otf', 56); q = '„' + SEARCHES[i][1] + '“'
        if tloc >= 5:
            n = min(len(SEARCHES[i][1]), tloc - 4)
            qq = '„' + SEARCHES[i][1][:n] + ('“' if n >= len(SEARCHES[i][1]) else '')
            tw = ImageDraw.Draw(img).textlength(q, font=qf)
            Lq = Image.new('RGBA', (W, 90), (0, 0, 0, 0)); ImageDraw.Draw(Lq).text(((W - tw) / 2, 0), qq, font=qf, fill=WHITE)
            img.alpha_composite(Lq, (0, 510))
        p = ease_back((f - B0) / 16)
        py = int(620 + (1 - p) * 1500)
        if py < H:
            img.alpha_composite(SHADOW_RGBA, (PX - 80, py - 60)); img.alpha_composite(PHONE, (PX, py))
            img.paste(search_screen_g(f), (PX + 16, py + 16), SMASK_IN)
        return img
    if f < C2:
        return card([['Всяко', 'търсене'], ['е', 'нечий', 'клиент.']], [[C1 + 2, C1 + 6], [C1 + 14, C1 + 18, C1 + 22]], f, box_line=1)
    if f < C3:
        return card([['Без', 'сайт', '–'], ['клиентът', 'намира'], ['конкурента', 'Ви.']], [[C2 + 2, C2 + 6, C2 + 9], [C2 + 14, C2 + 18], [C2 + 26, C2 + 32]], f, y=720, box_line=2)
    if f < D0:
        return card([['Със', 'сайт', '–'], ['може', 'да'], ['намери', 'Вас.']], [[C3 + 2, C3 + 6, C3 + 9], [C3 + 14, C3 + 17], [C3 + 22, C3 + 28]], f, y=720, box_line=2)
    if f < E0:
        img = BG.copy()
        word_layer(img, [['Наши', 'сайтове:']], [[D0 + 2, D0 + 6]], 0, 280, F('InterDisplay-ExtraBold.otf', 72), f, center=True, color=GOLD)
        lab = F('Inter-SemiBold.otf', 32)
        fade_text(img, 'Renova · ремонти', lab, SPX1 + (S_PW - ImageDraw.Draw(img).textlength('Renova · ремонти', font=lab)) / 2, 400, f, D0 + 14, color=(220, 214, 204))
        fade_text(img, 'Ви Ес Ди · транспорт', lab, SPX2 + (S_PW - ImageDraw.Draw(img).textlength('Ви Ес Ди · транспорт', font=lab)) / 2, 400, f, D0 + 16, color=(220, 214, 204))
        k = f - D0
        for j, (x, path, sbar, d) in enumerate([(SPX1, f'{CAP}{min(meta["n"] - 1, 30 + k):04d}.jpg', SS_R, 0),
                                               (SPX2, f'{VCAP}{min(vmeta["n"] - 1, 8 + k):04d}.jpg', SS_V, 5)]):
            p = ease_back((k - d) / 18)
            if p <= 0: continue
            py = int(SPY + (1 - p) * 1500)
            img.alpha_composite(SSHR, (x - 60, py - 50)); img.alpha_composite(SPHONE, (x, py))
            img.paste(small_screen(path, sbar), (x + 12, py + 12), SMASK2)
        for i, (t0, txt) in enumerate(PROOF_CHIPS):
            t1 = PROOF_CHIPS[i + 1][0] if i + 1 < len(PROOF_CHIPS) else E0 - 6
            if t0 <= f < t1:
                chip(img, txt, f - t0, 1452, left=t1 - f)
        if f >= E0 - 8:
            img.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * (f - (E0 - 8)) / 8))))
        return img
    if f < F0:
        return scene_e(f)
    img = scene_e(F0 - 1)
    p = ease_io((f - F0) / 18); R = int(2300 * p)
    if R > 0:
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W / 2 - R, 960 - R, W / 2 + R, 960 + R), fill=255)
        img.paste(Image.new('RGBA', (W, H), GOLD + (255,)), (0, 0), m)
    if f >= F0 + 14:
        word_layer(img, [['Имате', 'ли', 'бизнес?']], [[F0 + 16, F0 + 20, F0 + 24]], 0, 540, F('InterDisplay-ExtraBold.otf', 90), f, center=True, color=DARK)
        fade_text(img, 'Първо виждате безплатно демо', F('Inter-SemiBold.otf', 44), 0, 700, f, F0 + 34, color=(40, 28, 14), center=True)
        fade_text(img, 'на сайта си. После решавате.', F('Inter-SemiBold.otf', 44), 0, 762, f, F0 + 37, color=(40, 28, 14), center=True)
        fade_text(img, 'Пишете ни: @craftanddeploy', F('InterDisplay-ExtraBold.otf', 56), 0, 870, f, F0 + 46, color=DARK, center=True)
        if f >= F0 + 60:
            pb = ease_back((f - F0 - 60) / 10)
            fp = F('InterDisplay-Bold.otf', 40); t1, t2 = 'Нямате? Пратете видеото', 'на познат с бизнес.'
            dr = ImageDraw.Draw(img); tw = max(dr.textlength(t1, font=fp), dr.textlength(t2, font=fp)); w = int(tw + 110); h = 150
            L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
            ld.rounded_rectangle((0, 0, w - 1, h - 1), 48, fill=DARK)
            for kk, tx in enumerate((t1, t2)):
                ld.text(((w - ld.textlength(tx, font=fp)) / 2, 24 + kk * 54), tx, font=fp, fill=WHITE)
            L = L.resize((max(1, int(w * pb)), max(1, int(h * pb))))
            img.alpha_composite(L, (int(W / 2 - L.width / 2), int(1180 - L.height / 2)))
    return img

BOUNDS = (C0, D0)
def render(f):
    img = render0(f)
    for b in BOUNDS:
        k = 0
        if b - 6 <= f < b: k = (f - (b - 6) + 1) / 7
        elif b <= f < b + 4: k = 1 - (f - b + 1) / 5
        if k > 0: img.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * k))))
    return img

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    json.dump(timing, open('/home/user/reelg/timing.json', 'w'))
    if sys.argv[1] == 'still':
        for f in map(int, sys.argv[2:]):
            render(f).convert('RGB').save(f'/tmp/q/g{f:04d}.jpg', quality=90)
    else:
        for f in range(int(sys.argv[1]), int(sys.argv[2])):
            render(f).convert('RGB').save(f'{OUT}/{f:04d}.jpg', quality=92)

import numpy as np, json, wave
SR = 48000; DUR = 30.0; n = int(SR * DUR)
L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(7)
tm = json.load(open('timing.json'))
def fr(f): return f / 30.0
def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); j = min(n, i + len(sig))
    if i >= n: return
    s = sig[:j - i] * gain
    L[i:j] += s * (1 - max(pan, 0)); R[i:j] += s * (1 + min(pan, 0))
def env(d, a=0.005, rel=None):
    m = int(d * SR); e = np.ones(m)
    ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    rr = np.linspace(0, 1, m); e *= np.exp(-rr * (rel if rel else 5))
    return e
def sine(f, d): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t)
def bandnoise(d, lo, hi):
    m = int(d * SR); x = rng.standard_normal(m)
    X = np.fft.rfft(x); fq = np.fft.rfftfreq(m, 1 / SR)
    X[(fq < lo) | (fq > hi)] = 0
    y = np.fft.irfft(X, m); return y / (np.abs(y).max() + 1e-9)

def pop(t, g=0.35):
    d = 0.09; tt = np.arange(int(d * SR)) / SR
    f = 900 * np.exp(-tt * 30) + 380
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.002, 9)
    add(s, t, g)
def whoosh(t, d=0.55, g=0.3, lo=300, hi=3500):
    s = bandnoise(d, lo, hi); e = np.sin(np.linspace(0, np.pi, len(s))) ** 2
    add(s * e, t - d * 0.6, g)
def thud(t, g=0.7):
    d = 0.35; tt = np.arange(int(d * SR)) / SR
    f = 110 * np.exp(-tt * 12) + 45
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.002, 7)
    add(s, t, g); add(bandnoise(0.06, 200, 1200) * env(0.06, 0.001, 8), t, 0.15)
def chime(t, g=0.22, base=1046.5):
    d = 0.9
    s = sum(sine(base * k, d) * a for k, a in [(1, 1), (2, 0.35), (3, 0.12)]) * env(d, 0.003, 6)
    add(s, t, g, 0.2); add(sine(base * 1.5, d) * env(d, 0.003, 7), t + 0.07, g * 0.6, -0.2)
def click(t, g=0.4):
    add(bandnoise(0.025, 1500, 6000) * env(0.025, 0.0005, 10), t, g)
    add(sine(1800, 0.03) * env(0.03, 0.001, 12), t, g * 0.5)
def ring(t, g=0.28):
    # marimba-like two-note trill, phone ringing
    for k in range(8):
        tt = t + k * 0.09
        f = 1318.5 if k % 2 == 0 else 1568.0
        s = (sine(f, 0.25) + 0.3 * sine(f * 4, 0.25)) * env(0.25, 0.002, 10)
        add(s, tt, g, 0.15 if k % 2 else -0.15)
def riser(t_end, d=1.0, g=0.25):
    m = int(d * SR); tt = np.arange(m) / SR
    s = bandnoise(d, 800, 3500) * (tt / d) ** 3
    f = 200 + 600 * (tt / d) ** 2; s2 = np.sin(2 * np.pi * np.cumsum(f) / SR) * (tt / d) ** 2 * 0.4
    add(s * 0.2 + s2, t_end - d, g)
def boom(t, g=0.9):
    d = 1.4; tt = np.arange(int(d * SR)) / SR
    f = 70 * np.exp(-tt * 3) + 38
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.003, 4)
    add(s, t, g); add(bandnoise(0.4, 100, 2500) * env(0.4, 0.002, 6), t, 0.25)

# ---- music: calm beat, 120 bpm, aligned to CTA reveal ----
T_BOOM = fr(tm['reveal'])
beat = 0.5; off = T_BOOM % beat
music = np.zeros(n)
duck = np.ones(n)
def kick(t):
    d = 0.3; tt = np.arange(int(d * SR)) / SR
    f = 120 * np.exp(-tt * 25) + 48
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.002, 8)
    i = int(t * SR); j = min(n, i + len(s)); music[i:j] += s[:j - i] * 0.55
    k = int(0.25 * SR); dj = min(n, i + k); duck[i:dj] = np.minimum(duck[i:dj], 0.45 + 0.55 * np.linspace(0, 1, dj - i))
def hat(t):
    s = bandnoise(0.05, 6000, 12000) * env(0.05, 0.001, 10)
    i = int(t * SR); j = min(n, i + len(s)); music[i:j] += s[:j - i] * 0.035
bt = off; b = 0
while bt < DUR:
    if bt > 0.15:
        quiet = T_BOOM - 1.2 < bt < T_BOOM - 0.05
        if not quiet and (bt < 3.4 or bt > 3.9):
            kick(bt)
        if not quiet: hat(bt + beat / 2)
    bt += beat; b += 1
# pad chords (Am - F - C - G), 4 beats each
chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [261.6, 329.6, 392], [196, 246.9, 293.7]]
pad = np.zeros(n); t = np.arange(n) / SR
bar = beat * 4
for ci in range(int(DUR / bar) + 2):
    st = off + (ci - 1) * bar
    ch = chords[ci % 4]
    i0 = max(0, int(st * SR)); i1 = min(n, int((st + bar) * SR))
    if i1 <= i0: continue
    seg = t[i0:i1]
    x = sum(np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * f * 2.003 * seg) for f in ch)
    e = np.ones(i1 - i0); a = min(len(e), int(0.3 * SR)); e[:a] = np.linspace(0, 1, a); e[-a:] *= np.linspace(1, 0, a)
    pad[i0:i1] += x * e * 0.05
music += pad * duck
# fade music in, keep it under ring, swell after boom
mg = np.clip(t / 1.0, 0, 1)
r0, r1 = T_BOOM - 1.2, T_BOOM
mg = np.where((t > r0) & (t < r1), 0.5, mg)
mg *= np.clip((DUR - t) / 1.5, 0, 1)
music *= mg
L += music * 0.8; R += music * 0.8

# ---- effects ----
for f in [6, 11, 16, 21]: pop(fr(f))
for f in [62, 67, 72]: pop(fr(f), 0.38)
whoosh(fr(56), 0.45, 0.22)
whoosh(fr(110), 0.7, 0.3, 250, 3000)
thud(fr(133))
for c in tm['chips']: pop(fr(c), 0.3); chime(fr(c) + 0.08, 0.15)
whoosh(fr(tm['rcut']), 0.35, 0.12, 500, 3000)
whoosh(fr(tm['vcut']), 0.35, 0.12, 500, 3000)
whoosh(fr(tm['swap'] + 8), 0.6, 0.28, 250, 3200)
click(fr(tm['v0'] + 166), 0.35)
for k in [176, 182, 188, 194, 200]: click(fr(tm['v0'] + k), 0.22)
whoosh(fr(tm['duo'] + 6), 0.5, 0.2, 300, 3000)
for f in [10, 15, 20, 25, 30, 35]: pop(fr(tm['duo'] + f), 0.28)
for i, it in enumerate(tm['items']): pop(fr(it), 0.25); chime(fr(it) + 0.05, 0.13, [880, 987.8, 1108.7, 1318.5][i])
riser(T_BOOM, 1.1, 0.22); boom(T_BOOM)
rv = tm['reveal']
for f in [rv + 20, rv + 25, rv + 32, rv + 35, rv + 38, rv + 46]: pop(fr(f), 0.3)
whoosh(fr(rv + 60), 0.4, 0.1, 600, 4000)
chime(fr(rv + 72), 0.25, 1318.5)
pop(fr(rv + 84), 0.22)

st = np.stack([L, R], 1); st /= np.abs(st).max() * 1.05
with wave.open('sound_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())

import numpy as np, json, wave
SR = 48000; DUR = json.load(open('/home/user/reelg/timing.json'))['N']/30; n = int(SR * DUR)
L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(7)
tm = json.load(open('/home/user/reelg/timing.json'))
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


T_BOOM = fr(tm['F0']); beat = 60/124; off = T_BOOM % beat
music = np.zeros(n); duck = np.ones(n); t = np.arange(n) / SR
def kick(tk, g=0.55):
    d = 0.3; tt = np.arange(int(d * SR)) / SR
    f = 120 * np.exp(-tt * 25) + 48
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.002, 8)
    i = int(tk * SR)
    if i >= n: return
    j = min(n, i + len(s)); music[i:j] += s[:j - i] * g
    k = int(0.25 * SR); dj = min(n, i + k); duck[i:dj] = np.minimum(duck[i:dj], 0.45 + 0.55 * np.linspace(0, 1, dj - i))
def hat(tk, g=0.06):
    s = bandnoise(0.05, 6000, 11000) * env(0.05, 0.001, 10)
    i = int(tk * SR)
    if i >= n: return
    j = min(n, i + len(s)); music[i:j] += s[:j - i] * g
D0 = fr(tm['C3']); C0 = fr(tm['C1']); E0 = fr(tm['E0'])
bt = off
while bt < DUR:
    if D0 - 0.05 < bt < E0 - 0.1 or bt > T_BOOM - 0.05:
        kick(bt); hat(bt + beat / 2)
    elif bt > 0.3 and bt < C0:
        kick(bt, 0.22)            # soft heartbeat in the night scenes
    bt += beat
# pad: night = Am / F minor-ish, low; day after boom = brighter
chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [261.6, 329.6, 392], [196, 246.9, 293.7]]
pad = np.zeros(n); bar = beat * 4
for ci in range(int(DUR / bar) + 3):
    st = off + (ci - 2) * bar
    ch = chords[ci % 4]
    i0 = max(0, int(st * SR)); i1 = min(n, int((st + bar) * SR))
    if i1 <= i0: continue
    seg = t[i0:i1]
    x = sum(np.sin(2 * np.pi * f * seg) + 0.3 * np.sin(2 * np.pi * f * 2.003 * seg) for f in ch)
    e = np.ones(i1 - i0); a = min(len(e) // 2, int(0.3 * SR)); e[:a] = np.linspace(0, 1, a); e[-a:] *= np.linspace(1, 0, a)
    pad[i0:i1] += x * e * 0.05
# low night drone
drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t)) * 0.07 * np.clip((C0 + 0.6 - t) / 0.6, 0, 1)
music += pad * duck + drone
mg = np.clip(t / 0.8, 0, 1) * np.where(t < D0, 0.6, 1.0)
mg = np.where((t > C0) & (t < D0), 0.25, mg)
mg = np.where((t > E0 - 0.3) & (t < T_BOOM), 0.55, mg)
mg *= np.clip((DUR - t) / 0.6, 0, 1)
music *= mg
L += music * 0.8; R += music * 0.8

def tick(tk, g=0.18):
    add(bandnoise(0.02, 2500, 7000) * env(0.02, 0.0005, 12), tk, g)
def key(tk, g=0.12):
    add(bandnoise(0.018, 1800, 5000) * env(0.018, 0.0005, 12), tk, g, 0.1)
def ding(tk, g=0.3):
    for k, fq in enumerate([1568.0, 2093.0]):
        s = (sine(fq, 1.0) + 0.25 * sine(fq * 2, 1.0)) * env(1.0, 0.002, 5)
        add(s, tk + k * 0.12, g)
def hit(tk, g=0.6):
    d = 0.5; tt = np.arange(int(d * SR)) / SR
    f = 90 * np.exp(-tt * 10) + 40
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.002, 6), tk, g)
    add(bandnoise(0.25, 150, 1800) * env(0.25, 0.002, 7), tk, 0.18)


B0 = tm['B0']; SEG = tm['SEG']
for f in [1, 6, 14]: pop(fr(f), 0.3)
thud(fr(1), 0.4)
for i, nq in enumerate(tm['queries']):
    s0 = B0 + i * SEG
    whoosh(fr(s0 + 1), 0.35, 0.14, 500, 3500); pop(fr(s0 + 1), 0.22)
    for k in range(nq): key(fr(s0 + 4 + k), 0.09)
    for k in range(4): pop(fr(s0 + 4 + nq + 4 + 3 * k), 0.08)
thud(fr(B0 + 16), 0.5)
for b, ws in [(tm['C1'], [2, 6, 14, 18, 22]), (tm['C2'], [2, 6, 9, 14, 18, 26, 32]), (tm['C3'], [2, 6, 9, 14, 17, 22, 28])]:
    hit(fr(b), 0.5)
    for w in ws: pop(fr(b + w), 0.28)
chime(fr(tm['C3'] + 29), 0.2, 1046.5)
d0 = tm['D0']; whoosh(fr(d0 + 2), 0.6, 0.28, 250, 3000); thud(fr(d0 + 18), 0.6); thud(fr(d0 + 23), 0.4)
for w in [2, 6, 10]: pop(fr(d0 + w), 0.25)
for c in tm['chips']: pop(fr(c), 0.3); chime(fr(c) + 0.08, 0.15)
e0 = tm['E0']; whoosh(fr(e0 - 6), 0.9, 0.18, 200, 2500)
for k, n0 in enumerate(tm['notifs']): ding(fr(n0), 0.22 - 0.03 * k)
s0 = tm['slept']
for f in [s0, s0 + 5, s0 + 12, s0 + 17]: pop(fr(f), 0.3)
T = fr(tm['F0']); riser(T, 1.1, 0.22); boom(T, 0.85)
F0 = tm['F0']
for f in [F0 + 16, F0 + 20, F0 + 24]: pop(fr(f), 0.3)
whoosh(fr(F0 + 34), 0.35, 0.1, 600, 4000)
pop(fr(F0 + 46), 0.28); chime(fr(F0 + 46), 0.2, 783.99); chime(fr(F0 + 46) + 0.15, 0.16, 1046.5)
pop(fr(F0 + 60), 0.3); chime(fr(F0 + 62), 0.22, 1318.5)

st = np.stack([L, R], 1); st /= np.abs(st).max() * 1.05
with wave.open('sound_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())

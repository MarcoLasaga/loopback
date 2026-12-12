"""Procedural audio for LOOPBACK. Every file is synthesised here with numpy (no samples used).
Music = simple original lo-fi loops (drums, bass, pads, bell arps). SFX/ambience = synth + filtered noise.
Run: python tools/gen_audio.py
"""
import os, wave
import numpy as np

SR = 22050
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio")
rng = np.random.default_rng(47)


def write(rel, x):
    x = np.asarray(x, np.float64)
    x = x / max(1e-9, np.max(np.abs(x))) * 0.85
    path = os.path.join(ROOT, rel)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def t_(n): return np.arange(int(n * SR)) / SR
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, fc, taps=63):
    k = np.sinc(2 * fc / SR * (np.arange(taps) - taps // 2)) * np.hamming(taps)
    return np.convolve(x, k / k.sum(), mode="same")


def hp(x, fc): return x - lp(x, fc)
def env(n, a=0.005, d=0.1, s=0.0, r=0.05):
    e = np.ones(n); na, nd = int(a * SR), int(d * SR)
    e[:na] = np.linspace(0, 1, max(na, 1))
    e[na:na + nd] = np.linspace(1, s, max(nd, 1))[:len(e[na:na + nd])]
    e[na + nd:] = s
    nr = int(r * SR); e[-nr:] *= np.linspace(1, 0, nr) if nr else 1
    return e
def decay(n, tau): return np.exp(-np.arange(n) / SR / tau)
def saw(f, n): return 2 * ((np.arange(n) / SR * f) % 1) - 1
def sine(f, n): return np.sin(2 * np.pi * f * np.arange(n) / SR)
def tri(f, n): return 2 * np.abs(saw(f, n)) - 1
def noise(n): return rng.standard_normal(n)


def place(buf, x, start):
    i = int(start * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i]


def kick(g=1.0):
    n = int(.28 * SR); f = 120 * np.exp(-np.arange(n) / SR * 22) + 42
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * decay(n, .09) * g
def snare(g=.6):
    n = int(.22 * SR); return (hp(noise(n), 1500) * .6 + sine(190, n) * .4) * decay(n, .06) * g
def hat(g=.25, o=False):
    n = int((.16 if o else .05) * SR); return hp(noise(n), 6000) * decay(n, .05 if o else .012) * g
def bass(m, dur, g=.5):
    n = int(dur * SR); f = midi(m); return (sine(f, n) + .3 * sine(2 * f, n)) * env(n, .01, .1, .7, .05) * g
def pad(ms, dur, g=.14, bright=900):
    n = int(dur * SR); y = np.zeros(n)
    for m in ms:
        for det in (-.004, 0, .004): y += saw(midi(m) * (1 + det), n)
    return lp(y, bright) * env(n, .6, .3, .8, .8) * g / len(ms)
def bell(m, dur=1.2, g=.22):
    n = int(dur * SR); f = midi(m)
    return (sine(f, n) + .4 * sine(2 * f, n) * decay(n, .3) + .15 * sine(3.01 * f, n) * decay(n, .15)) * decay(n, dur / 3) * g
def crackle(n, g=.03):
    x = np.zeros(n); idx = rng.integers(0, n, n // 900); x[idx] = rng.standard_normal(len(idx)); return lp(x, 5000) * g * 8


def track(bpm, chords, bars, drums="lofi", arp=None, melody=None, tick=False, swing=.12, bright=900, density=1.0, seed=0):
    r = np.random.default_rng(seed)
    beat = 60 / bpm; total = bars * 4 * beat
    buf = np.zeros(int(total * SR) + SR)
    for bar in range(bars):
        root, quality = chords[bar % len(chords)]
        tones = [root, root + quality[0], root + quality[1], root + quality[2]]
        t0 = bar * 4 * beat
        place(buf, pad([tones[0] + 12, tones[1] + 12, tones[2] + 12, tones[3] + 12][:4], 4 * beat + .6, bright=bright), t0)
        for b in range(4):
            sw = swing * beat if b % 2 else 0
            if drums:
                if b in (0, 2): place(buf, kick(), t0 + b * beat)
                if drums == "break" and b == 3: place(buf, kick(.7), t0 + (b + .5) * beat)
                if b in (1, 3): place(buf, snare(.55), t0 + b * beat + sw)
                for h in range(2):
                    place(buf, hat(.2 if h == 0 else .12), t0 + (b + h * .5) * beat + (swing * beat if h else 0))
            place(buf, bass(root - 12 + (7 if b == 3 and r.random() < .4 else 0), beat * (.9 if b % 2 == 0 else .5)), t0 + b * beat + sw * .5)
        if arp:
            seq = arp[bar % len(arp)]
            for i, off in enumerate(seq):
                if off is None or r.random() > density: continue
                place(buf, bell(tones[off % 4] + 12 * (1 + off // 4)), t0 + i * beat / 2)
        if melody:
            for (pos, off, ln) in melody[bar % len(melody)]:
                n = int(ln * beat * SR); m = tones[off % 4] + 24 + 12 * (off // 4)
                y = (tri(midi(m), n) + .3 * sine(midi(m) * 2, n)) * env(n, .02, .2, .6, .3) * .2
                place(buf, y, t0 + pos * beat)
        if tick:
            for i in range(8):
                n = int(.03 * SR); place(buf, hp(noise(n), 3000) * decay(n, .006) * .35, t0 + i * beat / 2)
    buf = lp(buf, 6000) + crackle(len(buf))
    out = buf[:int(total * SR)]
    # click-free loop: crossfade tail into head
    fade = int(.4 * SR); tail = buf[int(total * SR):int(total * SR) + fade]
    out[:len(tail)] += tail
    return out


MAJ7 = (4, 7, 11); MIN7 = (3, 7, 10); DOM = (4, 7, 10); MIN9 = (3, 7, 14)

def music():
    # Ch1: warm, familiar (F major-ish)
    write("music/ch1.wav", track(78, [(53, MAJ7), (50, MIN7), (55, DOM), (48, MAJ7)], 16, "lofi", arp=[[0, 2, 4, 2, 0, 2, 4, 6], [1, 3, 5, 3, 1, 3, 5, 7]], melody=[[(0, 6, 1.5), (2, 4, 1), (3, 5, 1)], [(0, 5, 2), (3, 4, 1)], [(0, 7, 1), (1.5, 6, 1.5), (3, 4, 1)], [(0, 4, 4)]], seed=1))
    # Ch2: mysterious (D dorian / minor 9)
    write("music/ch2.wav", track(88, [(50, MIN9), (46, MAJ7), (48, DOM), (45, MIN7)], 16, "break", arp=[[0, 3, 2, 5, 4, 3, 2, 1], [2, 4, 6, 4, 2, 1, 0, 1]], density=.8, bright=700, seed=2))
    # Ch3: tense, ticking (C# minor, sparse)
    write("music/ch3.wav", track(96, [(49, MIN7), (49, (3, 6, 10)), (44, MIN7), (46, (3, 6, 9))], 16, "break", arp=[[0, None, 3, None, 2, None, 5, None]], tick=True, density=.7, bright=500, swing=.0, seed=3))
    # Ch4: emotional, climactic (A minor -> C)
    write("music/ch4.wav", track(70, [(57, MIN7), (53, MAJ7), (48, MAJ7), (55, DOM)], 16, "lofi", arp=[[0, 1, 2, 3, 4, 3, 2, 1]], melody=[[(0, 7, 2), (2, 6, 1), (3, 4, 1)], [(0, 5, 3), (3, 6, 1)], [(0, 7, 1.5), (1.5, 8, 2.5)], [(0, 6, 4)]], bright=1100, seed=4))
    # Menu: slow mood
    write("music/menu.wav", track(72, [(46, MIN9), (44, MAJ7), (41, MAJ7), (43, DOM)], 12, None, arp=[[0, 2, 4, 2, 1, 3, 5, 3]], melody=[[(0, 7, 2), (2.5, 6, 1.5)], [(1, 5, 3)]], bright=800, seed=5))
    # Ending theme: quiet
    write("music/ending.wav", track(64, [(57, MIN7), (53, MAJ7), (48, MAJ7), (52, (3, 7, 10))], 8, None, arp=[[0, 2, 4, 6, 4, 2, 0, 2]], melody=[[(0, 7, 3), (3, 6, 1)], [(0, 8, 4)]], bright=1300, seed=6))


def arpeggio(notes, gap, total):
    out = np.zeros(int(total * SR) + SR)
    for i, m in enumerate(notes):
        place(out, bell(m, .7, .3), i * gap)
    return out[:int(total * SR)]


def sfx():
    def S(name, x): write(f"sfx/{name}.wav", x)
    n = int(.22 * SR); f = np.linspace(260, 620, n); S("jump", np.sin(2 * np.pi * np.cumsum(f) / SR) * decay(n, .1) * .6 + lp(noise(n), 1500) * decay(n, .04) * .2)
    n = int(.12 * SR); S("land", lp(noise(n), 700) * decay(n, .04) + sine(70, n) * decay(n, .05))
    n = int(.06 * SR); S("step", lp(noise(n), 1800) * decay(n, .014))
    n = int(.16 * SR); S("interact", (sine(520, n) + sine(780, n)) * env(n, .003, .05, .3, .05) * .5)
    n = int(.5 * SR); f = np.linspace(900, 200, n); S("record_start", np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .01, .3, .1, .1) * .6)
    n = int(.8 * SR); f = np.linspace(200, 1400, n); S("echo_create", (np.sin(2 * np.pi * np.cumsum(f) / SR) * .5 + sine(660, n) * .3) * env(n, .02, .5, .2, .2) + hp(noise(n), 4000) * decay(n, .2) * .15)
    n = int(.5 * SR); S("echo_remove", np.sin(2 * np.pi * np.cumsum(np.linspace(900, 120, n)) / SR) * env(n, .005, .3, .1, .15) * .6)
    n = int(.35 * SR); S("echo_play", lp(noise(n), 2500) * env(n, .12, .15, .1, .08) * .4 + sine(np.linspace(300, 520, n) if False else 420, n) * env(n, .02, .2, .1, .1) * .3)
    n = int(.12 * SR); S("plate_on", (sine(180, n) + sine(360, n)) * decay(n, .05))
    n = int(.1 * SR); S("plate_off", sine(140, n) * decay(n, .04))
    n = int(.2 * SR); S("switch", (sine(330, n) * decay(n, .03) + lp(noise(n), 2500) * decay(n, .01)) * .8)
    n = int(.6 * SR); S("door", lp(noise(n), 500) * env(n, .05, .4, .2, .1) * .7 + saw(60, n) * .2 * env(n, .05, .4, .2, .1))
    n = int(.4 * SR); S("collect", sum(sine(f, n) * env(n, .003, .15, .3, .1) * g for f, g in ((880, .5), (1320, .4), (1760, .3))))
    S("discover", arpeggio((72, 76, 79, 83), .09, .9))
    n = int(.4 * SR); S("hazard", hp(noise(n), 800) * decay(n, .12) + sine(90, n) * decay(n, .2))
    n = int(.08 * SR); S("ui_move", sine(700, n) * decay(n, .03) * .6)
    n = int(.18 * SR); S("ui_select", (sine(500, n) + sine(1000, n) * .5) * env(n, .003, .08, .2, .06))
    n = int(.5 * SR); S("transition", lp(noise(n), 1200) * env(n, .2, .2, .3, .1) * .5 + sine(110, n) * .3 * env(n, .1, .3, .2, .1))
    S("complete", arpeggio((67, 72, 76, 79), .12, .9))
    n = int(.25 * SR); S("error", sine(150, n) * env(n, .003, .1, .4, .05) + sine(140, n) * .5)


def ambient():
    def A(name, x):
        write(f"ambient/{name}.wav", np.array(x))
    n = int(6 * SR); r = hp(lp(noise(n), 7000), 1500) * .5 + lp(noise(n), 300) * .1; A("rain", r)
    n = int(8 * SR); m = 0.5 + 0.5 * sine(.18, n); A("wind", lp(noise(n), 500) * m * 1.2)
    n = int(8 * SR); A("train", lp(noise(n), 200) * (.5 + .5 * sine(1.7, n)) + sine(46, n) * .4)
    n = int(8 * SR); sw = np.abs(np.convolve(rng.standard_normal(n), np.ones(SR) / SR, mode="same")); sw = sw / sw.max()
    A("traffic", lp(noise(n), 380) * (0.35 + sw) + lp(noise(n), 900) * 0.08 * sw)
    n = int(4 * SR); A("hum", sine(50, n) * .5 + sine(100, n) * .3 + sine(150, n) * .15 + noise(n) * .01)
    n = int(6 * SR); x = lp(noise(n), 250) * .3; 
    for i in range(3): place(x, sine(1400, int(.04 * SR)) * decay(int(.04 * SR), .01) * .6, 1 + i * 2 + .3)
    A("drip", x)


if __name__ == "__main__":
    music(); sfx(); ambient(); print("audio generated")

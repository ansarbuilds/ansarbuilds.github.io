"""The whole soundtrack: a score for piano and strings, what you would hear in each place, and the narrator.
film.py OUT.wav ; also writes cues.json, the words and when they are said, for the page's captions."""
import sys, os, json, math, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from band import *; from say import LINES
SCENES = [("s1958", 456, 1958), ("winter", 250, 1974), ("s1997", 324, 1997), ("s2012", 300, 2012), ("s2016", 366, 2016), ("s2020", 250, 2020), ("s2022", 394, 2022), ("s2026", 372, 0), ("apps", 400, 0), ("launch", 218, 0)]
SAID = dict(s1958=(1.2, 3.9, 8.6, 14.0, 15.75), winter=(1.5, 7.0), s1997=(2.4, 9.0), s2012=(1.0, 8.0), s2016=(4.9, 10.4), s2020=(1.0, 5.6), s2022=(1.6, 5.6, 12.6), s2026=(1.6, 7.3, 10.3), apps=(1.2, 5.6, 12.0), launch=(2.2, 6.3))
at = {}; T = 0.
for n, f, _ in SCENES: at[n] = T; T += f / 24
END = T + 1.; N = int(END * R); rng = np.random.default_rng(7); tune = json.load(open(HERE + "/v2/tuning.json")); cache = {}
def raw(ins, f):
    if (ins, f) not in cache: w, r = load(f"{LIB}/{SETS[ins][0]}/{f}"); cache[ins, f] = (w / (np.sqrt((w[: int(1.5 * r)] ** 2).mean()) + 1e-9) * .1, r)
    return cache[ins, f]
HELD = {"cello", "cello+", "viola", "violins", "violins+", "violin", "bass", "horn"}
SIDE = {"piano": -.12, "soft": -.12, "cello": .32, "cello+": .32, "viola": .12, "violins": -.38, "violins+": -.38, "violin": -.15, "bass": .42, "pizz": .28, "bpizz": .40, "harp": -.45, "horn": .22, "glock": .3}
dry, wet = np.zeros((N + 6 * R, 2)), np.zeros((N + 6 * R, 2)); ROOM = {"piano": .30, "soft": .42, "harp": .45, "glock": .5, "pizz": .3, "bpizz": .25}
def play(ins, note, t, length, loud=.5, swell=None, slow=None):
    """One note. A held one breathes in and out; a struck one rings and is let go."""
    if t < 0 or t >= END: return
    fs = tune[ins]["files"]; f = min(fs, key=lambda k: abs(fs[k][0] - note)); m, c = fs[f]; c = c if abs(c) < 18 else 0; w, r = raw(ins, f); step = 2 ** ((note - m - c / 100) / 12) * r / R; held = ins in HELD; tail = .9 if held else 1.1; n = int((length + tail) * R); have = int((len(w) - 2) / step)
    if n > have and held: # long notes: cross from the middle of the bow back to its beginning
        lap = int(.8 * R); body = np.stack([np.interp(np.arange(have) * step, np.arange(len(w)), w[:, k]) for k in (0, 1)], 1)[: int(have * .8)]; start = int(.9 * R); out = body
        while len(out) < n: k = np.linspace(0, 1, lap)[:, None]; out = np.vstack([out[:-lap], out[-lap:] * np.cos(k * np.pi / 2) + body[start:start + lap] * np.sin(k * np.pi / 2), body[start + lap:]])
        y = out[:n].copy()
    else: n = min(n, have); y = np.stack([np.interp(np.arange(n) * step, np.arange(len(w)), w[:, k]) for k in (0, 1)], 1)
    t_ = np.arange(n) / R
    if held: a = slow or .55; e = np.clip(t_ / a, 0, 1) ** 1.2 * np.clip((length + tail - t_) / tail, 0, 1) ** 1.6; e *= np.interp(t_, np.linspace(0, length, len(swell)), swell) if swell else 1
    else: e = np.clip((length + tail - t_) / tail, 0, 1) ** 2
    y *= (e * loud)[:, None]; p = SIDE[ins]; mono = y.mean(1, keepdims=True); y = y * .45 + mono * .55; y = y * np.array([math.cos((p + 1) * math.pi / 4), math.sin((p + 1) * math.pi / 4)]) * 1.414; i = int(t * R) + int(rng.uniform(0, .010) * R); q = min(n, len(dry) - i); k = ROOM.get(ins, .55); dry[i:i + q] += y[:q] * (1 - k * .5); wet[i:i + q] += y[:q] * k
P = lambda s: [dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)[x[0]] + x.count("#") - x[1:].count("b") + 12 * int(x[-1]) + 12 for x in s.split()]
CH = dict(Dm=("D2", "D3 A3", "D4 F4 A4"), Bb=("Bb1", "Bb2 F3", "D4 F4 Bb4"), F=("F2", "F3 C4", "F4 A4 C5"), C=("C2", "C3 G3", "E4 G4 C5"), Gm=("G1", "G2 D3", "D4 G4 Bb4"), A=("A1", "A2 E3", "C#4 E4 A4"), Asus=("A1", "A2 E3", "D4 E4 A4"), D=("D2", "D3 A3", "D4 F#4 A4"), Bbmaj=("Bb1", "Bb2 F3", "D4 F4 A4"), Csus=("C2", "C3 G3", "D4 G4 C5"))
def pad(ch, t, n, loud, high=True, swell=(.6, 1, .75), extra=0):
    b, lo, hi = CH[ch]; play("bass", P(b)[0] + (12 if P(b)[0] < 31 else 0), t, n, loud * .75, swell); [play("cello", x, t, n, loud * .62, swell) for x in P(lo)]
    if high: [play("viola", x, t + .05, n, loud * .42, swell) for x in P(hi)[:2]]; [play("violins", x + 12 * (extra > 0), t + .1, n, loud * (.30 + .2 * extra), swell) for x in P(hi)[1:]]
def roll(ch, t, n, loud, ins="piano", count=8, up=0): # a chord, one note after another
    b, lo, hi = CH[ch]; notes = P(b) + P(lo) + P(hi); order = [0, 1, 2, 3, 4, 5, 4, 3, 2, 3, 4, 5, 4, 3, 2, 1]
    for i in range(count): play(ins, notes[order[i % len(order)] % len(notes)] + up, t + i * n / count + rng.uniform(-.012, .012), n * .8, loud * (1 if i % 4 == 0 else .72) * rng.uniform(.9, 1.08))
def tune_(notes, t, beat, loud, ins="piano", up=0):
    for name, start, long in notes: play(ins, P(name)[0] + up, t + start * beat + rng.uniform(-.014, .014), long * beat, loud * rng.uniform(.93, 1.05), (.55, 1, .8) if ins in HELD else None)
# The tune of it, in beats, four to the bar: it asks, it reaches, it comes back.
THEME = [("A4", 0, 1.9), ("D5", 2, .9), ("E5", 3, .9), ("F5", 4, 2.8), ("E5", 7, .9), ("C5", 8, 1.9), ("D5", 10, .9), ("C5", 11, .9), ("G4", 12, 2.4), ("A4", 14.5, 1.4)]
HOME = [("A4", 0, 1.4), ("D5", 1.5, .9), ("F5", 2.5, 1.4), ("E5", 4, 1.9), ("C5", 6, .9), ("E5", 7, .9), ("F#5", 8, 5.5), ("A5", 10, 5)]

S = at["s1958"]; bar = 3.75 # one piano, in the dark
pad("Dm", S + .2, 7.2, .34, False, (.2, .9, .8)); tune_(THEME[:4], S + .6, bar / 4, .30, "soft"); play("soft", P("D2")[0], S + .6, 5, .30); play("soft", P("D2")[0], S + .6 + bar, 5, .28)
roll("Bb", S + 7.6, bar, .22, "soft"); roll("Csus", S + 7.6 + bar * .96, bar * .62, .24, "soft", 5); pad("Bb", S + 7.5, 3.6, .36, True, (.4, .8, 1)); pad("C", S + 11.1, 2.1, .44, True, (.8, 1.1, 1.3)) # it builds, and then it doesn't
play("soft", P("D2")[0], S + 14.1, 5, .34); play("soft", P("A4")[0], S + 15.6, 3, .20); play("soft", P("F4")[0], S + 16.9, 3, .18); pad("Gm", S + 15.2, 4.2, .26, False, (.2, .8, .5))
S = at["winter"]; bar = 3.45 # a single violin, and then a little warmth
play("violin", P("A4")[0], S + .4, 3.1, .16, (.3, 1, .7), 1.2); play("violin", P("D5")[0], S + 3.6, 1.5, .17, (.6, 1, .8)); play("violin", P("C5")[0], S + 5.2, 2., .16, (.7, 1, .4)); pad("Dm", S + .1, 3.5, .20, False, (.3, .8, .8)); pad("Bb", S + 3.6, 3.3, .24, False)
pad("F", S + 6.9, 3.9, .44, True, (.3, 1, 1.05)); roll("F", S + 7.0, 3.2, .20, "harp", 8); tune_([("A4", 0, 1), ("C5", 1, 1), ("F5", 2, 2)], S + 7.6, .8, .26, "soft")
S = at["s1997"]; bar = 3.375 # quick fingers
for b, ch in enumerate(("Dm", "Bb", "Gm", "Asus")):
    t = S + b * bar; lo, hi = P(CH[ch][1]), P(CH[ch][2]); e = bar / 8; pad(ch, t, bar * .96, .20, b > 1, (.7, 1, .9))
    for i in range(8): play("bpizz" if i % 4 == 0 else "pizz", (lo + hi)[[0, 2, 1, 3, 0, 3, 1, 2][i]], t + i * e, .5, .30 if i % 4 == 0 else .19)
tune_([("D5", 0, .5), ("F5", .5, .5), ("E5", 1, .5), ("D5", 1.5, 1.4), ("D5", 4, .5), ("F5", 4.5, .5), ("A5", 5, 1.8), ("G5", 8, .5), ("F5", 8.5, .5), ("E5", 9, .5), ("D5", 9.5, 1.5), ("E5", 12, 3.4)], S, bar / 4, .24)
S = at["s2012"] # it wakes at 6.7 seconds
for k in range(26): play("cello" if 0 else "pizz", P("D3 A3 D3 F3")[k % 4], S + .1 + k * .26, .3, .10 + .006 * k)
pad("Dm", S, 3.4, .22, False, (.5, .8, 1)); pad("Gm", S + 3.35, 3.2, .34, True, (.4, .8, 1.5)); t = S + 6.65; pad("Bb", t, 2.9, .72, True, (1.1, 1, .8)); pad("C", t + 2.9, 3., .62, True, (.8, 1, .9)); [play("horn", x, t, 2.8, .30, (1, .8, .6)) for x in P("Bb2 F3")]; [play("horn", x, t + 2.9, 2.8, .26, (.7, 1, .7)) for x in P("C3 G3")]; roll("Bb", t, 2.9, .30, "piano", 8, 12); roll("C", t + 2.9, 2.9, .28, "piano", 8, 12); tune_([("F5", 0, 2), ("D5", 2, 1), ("F5", 3, 1), ("G5", 4, 2.4), ("E5", 6.5, 1.5)], t, .725, .30, "violins+")
S = at["s2016"]; pad("Dm", S + .1, 3.0, .16, False, (.4, .8, .15)); play("soft", P("D3")[0], S + 3.55, 5, .32); play("soft", P("A5")[0], S + 3.6, 5, .24) # one stone, and the room goes quiet
pad("Bbmaj", S + 4.4, 4.6, .28, True, (.2, .8, .9)); tune_([("A4", 0, 1.6), ("D5", 2, .9), ("C5", 3, 1.8)], S + 5.6, .85, .22, "soft"); t = S + 9.; pad("F", t, 3.1, .34, True, (.6, 1, .9)); pad("C", t + 3.1, 3.2, .42, True, (.8, 1, 1.1)); roll("F", t, 3.1, .22, "harp", 12, 12); roll("C", t + 3.1, 3.1, .24, "harp", 12, 12); [play("glock", x, t + 1.9 + i * .21, 1.4, .055) for i, x in enumerate(P("C6 F6 A6 C7 A6 F6 G6 C7"))]
S = at["s2020"]; bar = 3.45 # weightless
for b, ch in enumerate(("Bb", "F", "C")): pad(ch, S + b * bar, bar, (.30, .36, .46)[b], True, (.7, 1, .9)); roll(ch, S + b * bar, bar, .24, "harp", 16, 12); roll(ch, S + b * bar, bar, .15, "soft", 8)
tune_([("D5", 0, 2), ("F5", 2, 2), ("A5", 4, 3), ("G5", 7, 1), ("E5", 8, 1.5), ("G5", 9.5, 2.4)], S, bar / 4, .15, "violin"); [play("glock", x, S + 7.1 + i * .13, 1.6, .05) for i, x in enumerate(P("F6 A6 C7 F7"))]
S = at["s2022"]; bar = 4.1 # the whole tune, by everyone
for b, ch in enumerate(("Dm", "Bb", "F", "C")): pad(ch, S + b * bar, bar, (.30, .42, .54, .82)[b], True, (.75, 1, .9), .4 * (b > 1)); roll(ch, S + b * bar, bar, (.22, .24, .27, .30)[b], "piano", 8 if b < 2 else 16)
tune_(THEME[:4], S, bar / 4, .30); tune_(THEME[4:], S, bar / 4, .42, "violins+"); tune_(THEME[4:], S, bar / 4, .24, "violin", 12); [play("horn", x, S + 3 * bar + .1, 3.9, .32, (.8, 1, .9)) for x in P("C3 G3")]
S = at["s2026"]; bar = 3.875 # close, and small again
for b, ch in enumerate(("Bb", "F", "C", "Dm")): roll(ch, S + b * bar, bar, .21, "soft", 8); pad(ch, S + b * bar, bar, (.0001, .14, .22, .32)[b], b > 1, (.6, 1, .9))
tune_([("D5", 1, 1), ("F5", 2, 1.8), ("C5", 5, 1), ("A4", 6, 1.8), ("E5", 9, 1), ("G5", 10, 1.8), ("F5", 13, 1), ("A5", 14, 1.9)], S, bar / 4, .22, "soft")
S = at["apps"]; bar = 4.166 # one thing after another
for b, ch in enumerate(("Bb", "F", "Dm", "C")):
    t = S + b * bar; e = bar / 8; pad(ch, t, bar, (.30, .38, .46, .50)[b], True, (.7, 1, .95), .3 * (b > 2)); roll(ch, t, bar, .25, "piano", 8); lo, hi = P(CH[ch][1]), P(CH[ch][2]); [play("bpizz" if i % 4 == 0 else "pizz", (lo + hi)[[0, 2, 1, 3, 0, 3, 1, 2][i]], t + i * e, .5, .22 if i % 4 == 0 else .15) for i in range(8)]
tune_([(a, b, c) for a, b, c in THEME], S, bar / 4, .22, "violins"); [play("glock", x, S + 13.7 + i * .42, 1.5, .04) for i, x in enumerate(P("G6 C7 E7 G6 C7"))]
S = at["launch"]; b_ = .82; pad("Bb", S, 3.25, .80, True, (.7, 1, 1), .6); pad("C", S + 3.25, 3.2, .92, True, (.9, 1, 1.05), .7); pad("D", S + 6.5, 3.2, .95, True, (1, .85, .3), .7); tune_(HOME, S, b_, .52, "violins+"); tune_(HOME, S, b_, .30, "violin", 12); tune_(HOME, S, b_, .24); [roll(c, S + i * 3.25, 3.25, .28, "piano", 16) for i, c in enumerate(("Bb", "C", "D"))]; [play("horn", x, S + i * 3.25, 3.1, .42, (.8, 1, .8)) for i, c in enumerate(("Bb2 F3", "C3 G3", "D3 A3")) for x in P(c)]; play("piano", P("D2")[0], S + 6.5, 4.4, .42); play("piano", P("D5")[0], S + 8.7, 2.0, .20)
def hit(path, t, loud, start=0., end=None):
    w, r = load(f"{LIB}/{path}"); w = w[int(start * r):int(end * r) if end else None]; n = int(len(w) * R / r); y = np.stack([np.interp(np.arange(n) * r / R, np.arange(len(w)), w[:, k]) for k in (0, 1)], 1); y *= loud / (np.abs(y).max() + 1e-9); i = int(t * R); a = max(0, -i); i = max(0, i); q = min(n - a, len(dry) - i); y = y[a:a + q]; fo = min(len(y), int(.3 * R)); y[-fo:] *= np.linspace(1, 0, fo)[:, None]; dry[i:i + q] += y * .7; wet[i:i + q] += y * .5
def swell_to(t, loud): # a cymbal that arrives exactly on the beat
    w, r = load(f"{LIB}/VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_roll2_cresc.wav"); e = np.convolve((w ** 2).mean(1), np.ones(4000) / 4000, "same"); top = e.argmax() / r; hit("VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_roll2_cresc.wav", t - min(top, 3.2), loud, max(0, top - 3.2))
TIMP = "Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav"; DRUM = "VSCO 1 Percussion/drums/bass/bdrum_mp_1.wav"
swell_to(at["s2012"] + 6.65, .20); hit(DRUM, at["s2012"] + 6.65, .50); hit(DRUM, at["s2016"] + 3.55, .30); swell_to(at["s2022"] + 12.3, .26); hit(DRUM, at["s2022"] + 12.3, .55); swell_to(at["launch"], .22); hit(DRUM, at["launch"], .60); swell_to(at["launch"] + 6.5, .28); hit(DRUM, at["launch"] + 6.5, .70)

# --- the places ---------------------------------------------------------------
t = np.arange(N) / R; F_ = np.fft.rfftfreq(N, 1 / R) + 1e-6; fx = np.zeros((N, 2))
def cut(x, a, b): n = len(x); f = np.fft.rfftfreq(n, 1 / R) + 1e-6; return np.fft.irfft(np.fft.rfft(x) / np.sqrt((1 + (a / f) ** 4) * (1 + (f / b) ** 4)), n)
def noise_(a, b): z = np.stack([cut(rng.standard_normal(N), a, b) for _ in (0, 1)], 1); return z / (z.std() + 1e-9)
def bed(a, b, g, *env): e = np.interp(t, [q[0] for q in env], [q[1] for q in env]); fx[:] += noise_(a, b) * (g * e)[:, None]
def one(at_, length, fn, g, pan=0.):
    n = int(length * R); i = int(at_ * R); u = np.arange(n) / R; y = fn(u) * g; q = min(n, N - i)
    if i >= 0 and q > 0: fx[i:i + q] += y[:q, None] * np.array([1 - max(0, pan), 1 + min(0, pan)])
click = lambda f, k: lambda u: np.exp(-u * k) * (np.sin(2 * np.pi * f * u) + .6 * np.sin(2 * np.pi * f * 2.37 * u) + .3 * np.sin(2 * np.pi * f * .41 * u)); hush = lambda lo, hi, k: lambda u: cut(rng.standard_normal(len(u)), lo, hi) * np.exp(-u * k) * 3
A = lambda n: at[n]; w_ = lambda a, b, n0, n1: ((n0 - .3, 0), (n0 + .3, a), (n1 - .3, b), (n1 + .3, 0))
s, e = A("s1958"), A("winter"); bed(1500, 7000, .006, *w_(1, .8, .4, e)); bed(60, 380, .010, *w_(1, 1.6, .4, e)); [one(s + 13.0 + q, .5, hush(1500, 9000, 9), .05, .2) for q in (0, .11, .32, .40, .62)]; one(s + 13.05, 1.6, lambda u: np.sin(2 * np.pi * (44 * u + 4 * (1 - np.exp(-u * 9)))) * np.exp(-u * 3), .10)
x, d = s + 15.5, 1.0
while x < e: one(x, .7, hush(110, 1300, 8), .05, .4); x += d; d *= .87
s, e = A("winter"), A("s1997"); bed(180, 900, .012, (s - .4, 0), (s + .8, 1), (s + 4, .6), (s + 6, 1), (e - 1, .5), (e, 0)); bed(2500, 9000, .002, *w_(1, 1, s, e)); [one(s + 1.6 + i * .54, .22, hush(900, 5000, 22), .035 * min(1, .25 + i * .07), .5 - i * .03) for i in range(10)]; one(s + 7.75, .5, click(1250, 16), .012); one(s + 7.95, .5, click(1660, 18), .012)
s, e = A("s1997"), A("s2012"); bed(45, 190, .020, *w_(1, 1.3, s, e)); bed(2200, 8000, .0045, *w_(1, .5, s, e)); [one(s + q, .09, click(900, 75), g, .1) for q, g in ((3.9, .050), (8.62, .045), (8.75, .018), (12.1, .035))]; [one(s + q, .35, lambda u: np.sin(2 * np.pi * (190 * u + 110 * u * u)) * np.sin(np.pi * u / .35) ** 2, .006, .1) for q in (1.6, 2.5, 10.2, 11.3)]
s, e = A("s2012"), A("s2016"); bed(40, 240, .024, *w_(1.3, .5, s, e)); [one(s + q + r, .25, hush(70, 900, 24), .035) for q in np.arange(.3, 11, .74) for r in (0, .14)]; one(s + 4.15, .3, click(640, 40), .05); one(s + 4.3, 7.5, lambda u: np.sin(2 * np.pi * (150 * u + 60 * np.minimum(u, 1.6) ** 2 + 192 * np.maximum(u - 1.6, 0))) * np.clip(u, 0, 1) * np.clip((7.5 - u), 0, 1), .0022)
s, e = A("s2016"), A("s2020"); bed(300, 3000, .0045, *w_(1, .8, s, e)); bed(60, 300, .011, *w_(1, 1, s, e)); one(s + 3.53, .16, click(1450, 60), .075); one(s + 13.4, 1.8, lambda u: cut(rng.standard_normal(len(u)), 80, 900) * np.sin(np.pi * u / 1.8) ** 2 * 3, .05, -.3)
s, e = A("s2020"), A("s2022"); bed(30, 130, .022, *w_(1, 1, s, e)); bed(150, 500, .004, *w_(1, 1, s, e)); [one(s + q, .16, lambda u, f=f: np.sin(2 * np.pi * (f * u + f * 2.2 * u * u)) * np.sin(np.pi * u / .16), .008, p) for q, f, p in [(rng.uniform(0, 10), rng.uniform(260, 620), rng.uniform(-.7, .7)) for _ in range(44)]]
s, e = A("s2022"), A("s2026"); bed(60, 700, .014, (s - .3, 0), (s + .4, 1), (s + 12, 1), (s + 12.7, .4), (e - .4, .4), (e, 0)); bed(700, 4000, .006, (s + 12, 0), (s + 12.6, 1.2), (e - .4, .8), (e, 0)); [one(s + 1.75 + i * .14 + rng.uniform(-.02, .02), .06, hush(1200, 5000, 90), .04, -.2) for i in range(17)]
s, e = A("s2026"), A("launch"); bed(70, 400, .004, *w_(1, 1, s, e)); [one(q + rng.uniform(-.02, .02), .06, hush(1200, 5000, 90), .030, -.25) for q in list(s + 7.75 + np.arange(15) * .13) + list(s + 11.2 + np.arange(16) * .14)]; [one(q, 1.4, lambda u: np.exp(-u * 4) * (np.sin(2 * np.pi * 880 * u) + .5 * np.sin(2 * np.pi * 1318.5 * u)), .010) for q in (s + 14.1,)]
s = A("launch"); bed(25, 240, .060, (s - .2, 0), (s + 1.0, .6), (s + 2.6, 1), (s + 3.9, .5), (s + 4.9, .02), (END, 0)); bed(250, 2200, .012, (s, 0), (s + 2.4, 1), (s + 3.6, .5), (s + 4.6, 0), (END, 0)); one(s + 5.6, 3., lambda u: cut(rng.standard_normal(len(u)), 50, 700) * np.sin(np.pi * u / 3) ** 2 * 3, .035, .3)

# --- the narrator ---------------------------------------------------------------
voice = np.zeros(N); cues = []
def spoken(p):
    w, r = sf.read(p); n = len(w); m = int(n * R / r); W = np.fft.rfft(w); Z = np.zeros(m // 2 + 1, complex); Z[:len(W)] = W[:len(Z)]; w = np.fft.irfft(Z, m) * m / n; f = np.fft.rfftfreq(m, 1 / R) + 1e-6; g = 1 / np.sqrt(1 + (75 / f) ** 4) * (1 + .22 * np.exp(-((np.log2(f / 190)) / .8) ** 2)) * (1 - .22 * np.exp(-((np.log2(f / 3100)) / .5) ** 2)) * (1 - .35 * np.exp(-((np.log2(f / 7200)) / .4) ** 2)); w = np.fft.irfft(np.fft.rfft(w) * g, m) # warmer, and less of the s
    lv = np.sqrt(np.convolve(w ** 2, np.ones(4800) / 4800, "same")) + 1e-5; w = w * (np.maximum(lv, .02) / .08) ** -.35; return w / np.sqrt((w[lv > .02] ** 2).mean()) * .115
for n, f, year in SCENES:
    for i, (q, words) in enumerate(zip(SAID[n], LINES[n])): w = spoken(f"{HERE}/v2/{n}-{i}.wav"); a = int((at[n] + q) * R); assert a + len(w) < N; assert not np.abs(voice[a - int(.25 * R):a]).max() > .002, (n, i, "runs into the last line"); voice[a:a + len(w)] += w; cues.append(dict(scene=n, year=year, start=round(at[n] + q, 3), end=round(at[n] + q + len(w) / R, 3), say=words)); assert at[n] + q + len(w) / R < at[n] + f / 24 + .3, (n, i, "runs into the next scene")
json.dump(dict(cues=cues, scenes=[(n, round(at[n], 3), f, y) for n, f, y in SCENES], length=END), open(HERE + "/v2/cues.json", "w"), indent=1)
def room(x, secs, dark, seed): # a hall, made from noise that dies away
    r2 = np.random.default_rng(seed); m = int(secs * 1.6 * R); u = np.arange(m) / R; h = np.stack([cut(r2.standard_normal(m), 180, dark) for _ in (0, 1)], 1) * (np.exp(-u * 6.9 / secs) * np.clip(u / .012, 0, 1))[:, None]; h /= np.sqrt((h ** 2).sum(0)); L = len(x) + m; k = 1 << int(np.ceil(np.log2(L))); return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], k) * np.fft.rfft(h[:, c], k), k)[:len(x)] for c in (0, 1)], 1)
# her s sounds, held down only where they are sharp
ess = cut(voice, 4800, 11500); lvl = lambda x, s: np.sqrt(np.convolve(x ** 2, np.ones(int(s * R)) / int(s * R), "same")) + 1e-6
top = lvl(ess, .006); lim = .028; gain = np.convolve(np.minimum(1, lim / top) ** .8, np.hanning(240) / np.hanning(240).sum(), "same"); voice = voice - ess * (1 - gain)
music = dry[:N] + room(wet, 2.6, 5200, 3)[:N] * .85; v2 = np.stack([voice, voice], 1); v2 = v2 + room(v2, .9, 4200, 9) * .10; fx = fx + room(fx, 1.2, 4000, 5) * .18
env = np.convolve((np.abs(voice) > .012).astype(float), np.ones(int(.35 * R)) / int(.35 * R), "same"); env = np.convolve(np.clip(env * 2.2, 0, 1), np.hanning(int(.7 * R)) / np.hanning(int(.7 * R)).sum(), "same"); duck = (1 - .42 * env)[:, None]
slow = np.sqrt(np.convolve((music ** 2).mean(1), np.hanning(4 * R) / np.hanning(4 * R).sum(), "same")) + 1e-6 if 0 else np.sqrt(np.interp(np.arange(N), np.arange(0, N, 480), np.convolve((music ** 2).mean(1)[::480], np.hanning(400) / np.hanning(400).sum(), "same"))) + 1e-6; music = music * ((np.maximum(slow, .25 * slow.mean()) / slow.mean()) ** -.35)[:, None] # the quiet parts are still there to be heard
mus = music / np.sqrt((music ** 2).mean()) * .068; print("music peak", round(np.abs(mus).max(), 2)); mix = v2 + mus * duck + fx * (1 - .35 * env)[:, None]
fade = np.interp(t, (0, .3, END - 1.3, END - .05, END), (0, 1, 1, 0, 0))[:, None]; mix *= fade; pk = np.abs(mix).max(); mix = np.tanh(mix * 1.55) * .86; out = sys.argv[1]; sf.write(out, mix, R); [sf.write(out[:-4] + "-" + n + ".wav", x * fade * .8, R) for n, x in (("music", mus * duck), ("voice", v2), ("fx", fx))]
on = np.abs(voice) > .012; db = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("length", round(END, 2), "while she speaks: voice", db(v2[on]), "music", db((mus * duck)[on]), "effects", db(fx[on]), "| between: music", db(mus[~on]))
for n, f, _ in SCENES: a, b = int(at[n] * R), int((at[n] + f / 24) * R); print(n, round(at[n], 2), "music", db((mus * duck)[a:b]), "fx", db(fx[a:b]))

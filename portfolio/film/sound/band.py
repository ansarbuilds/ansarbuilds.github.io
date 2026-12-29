"""A small orchestra: real recordings of real instruments (VSCO 2 Community Edition, public domain), played by a list of notes."""
import os, re, json, numpy as np, soundfile as sf
HERE = os.path.join(os.environ["LAB"], "sound"); LIB = os.path.join(HERE, "..", "samples"); R = 48000
SETS = {"piano": ("Keys/Upright Piano", r"dyn2_"), "soft": ("Keys/Upright Piano", r"dyn1_"), "cello": ("Strings/Cello Section/susvib", r"_v1_1"), "cello+": ("Strings/Cello Section/susvib", r"_v3_"), "viola": ("Strings/Viola Section/susvib", r"_v1_"), "violins": ("Strings/Violin Section/susVib", r"_v1"), "violins+": ("Strings/Violin Section/susVib", r"_v2"), "violin": ("Strings/Solo Violin/Arco Vib", r"_p"), "bass": ("Strings/Solo Contrabass/SusVib", r"_v1_"), "pizz": ("Strings/Cello Section/pizzT", r"_v1_RR1"), "bpizz": ("Strings/Solo Contrabass/Pizz", r"_v1_rr1"), "harp": ("Strings/Harp", r"_"), "horn": ("Brass/F Horn/sus", r"_v2_"), "glock": ("Percussion/Glock", r"_")}
NAMES = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def load(p):
    w, r = sf.read(p, always_2d=True); w = w[:, :2] if w.shape[1] > 1 else np.repeat(w, 2, 1); on = np.flatnonzero(np.abs(w).max(1) > .02 * np.abs(w).max()); return w[max(0, on[0] - 200):], r
def named(f):
    if "Player_dyn" in f: k = int(f[-7:-4]); return 21 + 2 * k if k < 44 else 108
    m = re.search(r"_([A-G])(#?)(\d)[_.]", f); return NAMES[m[1]] + (m[2] == "#") + 12 * int(m[3]) + 12 # C4 = 60
def hears(w, r, guess):
    """Which octave it really is, and how far out of tune."""
    x = w[int(.25 * r):int(.25 * r) + 32768].mean(1); x = x * np.hanning(len(x)); S = np.abs(np.fft.rfft(x, 1 << 18)); fr = r / (1 << 18); best = None
    for o in (-12, 0, 12, 24):
        f0 = 440 * 2 ** ((guess + o - 69) / 12)
        if f0 < 26 or f0 > 5000: continue
        def peak(f): a, b = int(f * .975 / fr), int(f * 1.025 / fr) + 2; i = a + S[a:b].argmax(); return S[i], i * fr
        odd = sum(np.log(1e-9 + peak(f0 * h)[0]) for h in (1, 2, 3, 4)) / 4; half = max(peak(f0 * h / 2)[0] for h in (1, 3, 5)); c = odd - .55 * np.log(1e-9 + half) ; best = max(best or (-1e9, 0, 0), (c, o, 1200 * np.log2(peak(f0)[1] / f0)))
    return guess + best[1], best[2]
def survey():
    out = {}
    for n, (d, pat) in SETS.items():
        fs = [f for f in sorted(os.listdir(f"{LIB}/{d}")) if f.endswith(".wav") and re.search(pat, f)]; rows = [(f, named(f), *hears(*load(f"{LIB}/{d}/{f}"), named(f))) for f in fs]; votes = [b - a for _, a, b, _ in rows]; shift = max(set(votes), key=votes.count); out[n] = dict(shift=int(shift), files={f: [int(a + shift), round(float(c), 1) if b - a == shift else 0.] for f, a, b, c in rows}); print(n, len(fs), "octave shift", shift, "agree", votes.count(shift), "range", min(v[0] for v in out[n]["files"].values()), max(v[0] for v in out[n]["files"].values()), "worst cents", max(abs(v[1]) for v in out[n]["files"].values()))
    json.dump(out, open(HERE + "/v2/tuning.json", "w"))
if __name__ == "__main__": survey()

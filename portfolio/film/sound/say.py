"""The narrator: a soft voice, close to the microphone. Two free Kokoro voices blended, spoken slowly.
Run it to make every line; it prints how long each one lasts, and everything else is timed to that."""
import sys, os, json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.join(os.environ["LAB"], "sound"); R = 24000
LINES = {
 "s1958": ["Can machines think?", "In 1958, they promised us one that could.", "It would walk... it would talk... it would see.", "It couldn't.", "So the money ran out, and everyone moved on."],
 "winter": ["For years, hardly anyone believed in it.", "But a few people kept going."],
 "s1997": ["It learned chess. Well enough to beat the best player in the world.", "But only chess. Nothing else."],
 "s2012": ["Then someone gave it two gaming cards, and a million photographs.", "And it learned to see."],
 "s2016": ["It made a move nobody expected.", "Then eight people wrote one paper."],
 "s2020": ["It worked out the shapes of proteins.", "Biology had been stuck on that for fifty years."],
 "s2022": ["And one day, it talked back.", "Within five days, a million people had tried it.", "Then, all at once, it wasn't alone."],
 "s2026": ["Now it could write software. All you had to do was ask.", "So I asked.", "I didn't know Swift. We built an app anyway."],
 "apps": ["Then another.", "And another.", "I even trained a small one from scratch, just to see how it works."],
 "launch": ["I'm still learning.", "Come and see what we made."],
}
if __name__ == "__main__":
    k = Kokoro(HERE + "/m.onnx", HERE + "/voices.bin"); v = k.get_voice_style("af_heart") * .7 + k.get_voice_style("af_nicole") * .3; out = {}
    for scene, lines in LINES.items():
        for i, s in enumerate(lines):
            w, r = k.create(s, voice=v.astype(np.float32), speed=.86, lang="en-us"); on = np.flatnonzero(np.abs(w) > .004); w = w[max(0, on[0] - 600):on[-1] + 2400]; w[-1800:] *= np.linspace(1, 0, 1800)
            sf.write(f"{HERE}/v2/{scene}-{i}.wav", w, R); out[f"{scene}-{i}"] = round(len(w) / R, 2)
    json.dump(out, open(HERE + "/v2/lengths.json", "w")); [print(a, b, LINES[a.split("-")[0]][int(a.split("-")[1])]) for a, b in out.items()]; print("total", round(sum(out.values()), 1))

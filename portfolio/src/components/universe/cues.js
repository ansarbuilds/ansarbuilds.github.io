/* What the narrator says in the opening film (made in Blender, see film/), and
   when: `frames` is how long each stretch lasts, 24 a second. The words are set
   over the picture as real text, for anyone watching without the sound. The
   dates and claims are history: check before changing one. */
export const SHOTS = [
  { name: "still", frames: 4, year: 1958 },
  { name: "think", frames: 45, year: 1958, say: "Can machines think?" },
  { name: "promise", frames: 101, year: 1958, say: "In 1958, they promised us one that could." },
  { name: "still", frames: 6, year: 1958 },
  { name: "fail", frames: 42, year: 1958, say: "It couldn’t." },
  { name: "still", frames: 6, year: 1958 },
  { name: "left", frames: 49, year: 1958, say: "So the money ran out." },
  { name: "moved", frames: 47, year: 1958, say: "And everyone moved on." },
  { name: "still", frames: 46, year: 1997 },
  { name: "chess", frames: 54, year: 1997, say: "It learned chess." },
  { name: "still", frames: 37, year: 1997 },
  { name: "only", frames: 61, year: 1997, say: "Nothing but chess." },
  { name: "still", frames: 6, year: 1997 },
  { name: "still", frames: 6, year: 2012 },
  { name: "cards", frames: 74, year: 2012, say: "Then someone gave it two gaming cards." },
  { name: "still", frames: 14, year: 2012 },
  { name: "see", frames: 54, year: 2012, say: "And it learned to see." },
  { name: "still", frames: 56, year: 2012 },
  { name: "still", frames: 37, year: 2016 },
  { name: "go", frames: 87, year: 2016, say: "It made a move nobody expected." },
  { name: "still", frames: 4, year: 2017 },
  { name: "paper", frames: 72, year: 2017, say: "Eight people wrote one paper." },
  { name: "still", frames: 16, year: 2017 },
  { name: "still", frames: 8, year: 2022 },
  { name: "talk", frames: 68, year: 2022, say: "And one day, it talked back." },
  { name: "still", frames: 3, year: 2022 },
  { name: "million", frames: 109, year: 2022, say: "Within five days, a million people had tried it." },
  { name: "still", frames: 4, year: 2022 },
  { name: "team", frames: 84, year: 2022, say: "Then, all at once, it wasn’t alone." },
  { name: "still", frames: 10 },
  { name: "write", frames: 56, say: "Now it could write software." },
  { name: "still", frames: 13 },
  { name: "ask", frames: 65, say: "All you had to do was ask." },
  { name: "asked", frames: 37, say: "So I asked." },
  { name: "swift", frames: 49, say: "I didn’t know Swift." },
  { name: "one", frames: 45, say: "So we built one." },
  { name: "another", frames: 33, say: "Then another." },
  { name: "still", frames: 10 },
  { name: "learning", frames: 50, say: "I’m still learning." },
  { name: "come", frames: 58, say: "Come see what we made." },
  { name: "still", frames: 30 },
];
export const LENGTH = SHOTS.reduce((sum, s) => sum + s.frames, 0) / 24;
export function cue(seconds) {
  let left = seconds * 24 + 0.01;
  for (const shot of SHOTS) { if (left < shot.frames) return shot; left -= shot.frames; }
  return SHOTS.at(-1);
}

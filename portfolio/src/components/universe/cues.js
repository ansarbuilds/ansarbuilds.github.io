/* What the opening film says and when. The film (film/, made in Blender) is one
   shot without a cut, so these are moments in it rather than shots: `frames` is
   how long each lasts, 24 a second. A tin machine is promised in 1958 to WALK,
   TALK, SEE and WRITE. It can't, it is left on a train, and the train carries it
   through what happened next; `lit` is which of the four it has by then. The
   dates and claims are history: check before changing one. */
const NONE = [0, 0, 0, 0];
export const WORDS = ["Walk", "Talk", "See", "Write"];
export const SHOTS = [
  { name: "wake", frames: 66, year: 1950, say: "Alan Turing asks if machines can think." },
  { name: "show", frames: 98, year: 1958, say: "The US Navy promises a machine that will walk, talk, see and write." },
  { name: "fail", frames: 58, year: 1958, say: "It can’t do any of it." },
  { name: "left", frames: 178, year: 1974, say: "The money runs out, and everyone moves on.", lit: NONE },
  { name: "chess", frames: 145, year: 1997, say: "IBM’s Deep Blue beats Garry Kasparov. Chess is all it can do.", lit: NONE },
  { name: "cards", frames: 95, year: 2012, say: "Then someone tries two NVIDIA gaming cards.", lit: NONE },
  { name: "see", frames: 64, year: 2012, say: "AlexNet learns to see.", lit: [0, 0, 1, 0] },
  { name: "go", frames: 92, year: 2016, say: "DeepMind’s AlphaGo plays a move nobody expected.", lit: [0, 0, 1, 0] },
  { name: "paper", frames: 116, year: 2017, say: "Eight people at Google write one paper.", lit: [0, 0, 1, 0] },
  { name: "talk", frames: 156, year: 2022, say: "OpenAI gives it a voice. A million people come in five days.", lit: [0, 1, 1, 0] },
  // A name as each one draws level, 16 frames apart, then all of them together.
  ...[["Llama", "Meta"], ["Claude", "Anthropic"], ["Qwen", "Alibaba"], ["Mistral", "Mistral AI"], ["Gemini", "Google"], ["DeepSeek", "DeepSeek"]].map(([say, small]) => ({ name: say.toLowerCase(), frames: 16, small, say, big: true, lit: [0, 1, 1, 0] })),
  { name: "team", frames: 36, lit: [0, 1, 1, 0] },
  { name: "write", frames: 120, year: 2025, say: "Now it writes software. You just ask.", lit: [0, 1, 1, 1] },
  { name: "halt", frames: 120, say: "The line ends at my desk.", lit: [0, 1, 1, 1] },
  { name: "walk", frames: 80, lit: [1, 1, 1, 1] },
  { name: "mine", frames: 76, say: "I didn’t know Swift. I asked anyway.", lit: [1, 1, 1, 1] },
  // Each app lands 12 frames into the first of these, then every 24.
  ...[["Hermione", "A project tracker"], ["saywhen", "Voice typing"], ["Haloscript", "A writing studio"], ["Sirius", "A focus aid"], ["Hedwig", "A language model"]].map(([say, small], i) => ({ name: say.toLowerCase(), frames: [32, 24, 24, 24, 30][i], small, say, big: true, lit: [1, 1, 1, 1] })),
  { name: "away", frames: 92 },
  { name: "rise", frames: 108, title: true },
];
export const LENGTH = SHOTS.reduce((sum, s) => sum + s.frames, 0) / 24;
export function cue(seconds) {
  let left = seconds * 24 + 0.01;
  for (const shot of SHOTS) { if (left < shot.frames) return shot; left -= shot.frames; }
  return SHOTS.at(-1);
}

import { useEffect, useState } from "react";
import { CLIP } from "./hedwigClip";

/* What each app does on the laptop's screen. These are small re-creations,
   not recordings: each runs once when its scene arrives and stops on its
   last frame. Reduced motion goes straight to that frame. Sizes are in em,
   and the screen sets the font size from its own width (machine.css). */

const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// Steps 0..times.length, each reached after its wait in ms.
export function useSteps(active, times) {
  const [step, setStep] = useState(0);
  const key = times.join();
  useEffect(() => {
    const waits = key.split(",").map(Number);
    if (!active) { const id = setTimeout(() => setStep(0), 600); return () => clearTimeout(id); }
    if (reduced()) { setStep(waits.length); return undefined; }
    setStep(0);
    let at = 0;
    const ids = waits.map((ms, i) => setTimeout(() => setStep(i + 1), (at += ms)));
    return () => ids.forEach(clearTimeout);
  }, [active, key]);
  return step;
}

function Typed({ text, on, ms = 32 }) {
  const [n, setN] = useState(0);
  useEffect(() => {
    if (!on) { setN(0); return undefined; }
    if (reduced()) { setN(text.length); return undefined; }
    const id = setInterval(() => setN((v) => { if (v >= text.length) clearInterval(id); return Math.min(text.length, v + 1); }), ms);
    return () => clearInterval(id);
  }, [on, text, ms]);
  return <span>{text.slice(0, n)}{on && n < text.length && <i className="mx-caret" />}</span>;
}

const CARDS = [
  ["Write the welcome page", 0, 0, "#e8590c"],
  ["Dark mode for charts", 0, 1, "#2b8a3e"],
  ["Export button does nothing", 1, 0, "#c92a2a"],
  ["Faster search", 1, 1, "#1c4fd8"],
  ["Pick an app icon", 2, 0, "#7048e8"],
  ["Invite the beta group", 0, 2, "#7048e8"],
  ["Write the changelog", 1, 2, "#2b8a3e"],
];
export function HermioneDemo({ active }) {
  const step = useSteps(active, [900, 1900, 900, 900]);
  return (
    <div className="mx-herm">
      <aside className="mx-side"><strong>Launch week</strong>{["Home", "Board", "Backlog", "Roadmap", "Pages", "Reports"].map((name) => <span key={name} className={name === "Board" ? "is-on" : ""}><i />{name}</span>)}<small><i />Saved on this Mac</small></aside>
      <div className="mx-main"><div className="mx-cols">{["To do", "In progress", "Done"].map((name) => <b key={name}>{name}</b>)}</div>
      <div className="mx-board">
        {CARDS.map(([title, col, row, color], i) => {
          const moved = i === 2 && step >= 3;
          const up = (i === 3 || i === 6) && step >= 3;
          return <div key={title} className={`mx-card ${i === 2 && step === 3 ? "is-flying" : ""} ${moved ? "is-done" : ""}`} style={{ "--col": moved ? 2 : col, "--row": moved ? 1 : up ? row - 1 : row, "--c": color }}><i />{title}<u style={{ "--c": ["#e8590c", "#2b8a3e", "#7048e8", "#1c4fd8", "#c2255c", "#1c4fd8", "#e8590c"][i] }} /></div>;
        })}
      </div>
      <div className={`mx-ask ${step >= 1 ? "is-open" : ""}`}>
        <span className="mx-ask-line"><Typed text="move the export bug to done" on={step >= 1} ms={52} />{step < 1 && "Ask Hermione"}</span>
        <span className="mx-ask-state">{step === 2 ? <em className="mx-dots"><i /><i /><i /></em> : step >= 4 ? "Done. Undo?" : ""}</span>
      </div></div>
    </div>
  );
}

const SPOKEN = ["cargo", "test", "dash", "dash", "release"];
export function SaywhenDemo({ active }) {
  const step = useSteps(active, [700, 380, 380, 380, 380, 380, 1000, 1000, 1900]);
  const clean = step >= 7, counting = step === 8, sent = step >= 9;
  return (
    <div className="mx-say">
      <div className={`mx-wave ${step >= 1 && step < 7 ? "is-live" : ""}`}>{Array.from({ length: 27 }, (_, i) => <i key={i} style={{ "--h": (0.25 + 0.75 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6))).toFixed(2), "--i": i }} />)}</div>
      <p className={`mx-said ${clean ? "is-clean" : ""}`}>
        <span className="mx-spoken">{SPOKEN.map((word, i) => <span key={i} className={step >= i + 2 ? "is-in" : ""}>{word} </span>)}</span>
        <code>cargo test <mark>--release</mark></code>
      </p>
      <div className="mx-send">
        <svg viewBox="0 0 40 40" className={counting ? "is-counting" : sent ? "is-sent" : ""}><circle cx="20" cy="20" r="16" /><circle cx="20" cy="20" r="16" pathLength="1" className="mx-ring" /><path d="M13 20.500l5 5 9-10" /></svg>
        <span>{sent ? "Sent to Terminal" : counting ? "Shake your head to cancel" : clean ? "Check it" : step >= 1 ? "Listening" : "Ready when you are"}</span>
      </div>
    </div>
  );
}

const SHEETS = [
  ["The Letter", "Mara finds a letter in her mother's handwriting.", -9, 2, "#cfe3f7"],
  ["Salt and Rope", "She bargains with a wary harbour master.", 7, 0, "#f7dfc9"],
  ["A Fork in the Rain", "Two roads north. The letter names one.", -4, 1, "#dff0d3"],
];
export function HaloscriptDemo({ active }) {
  const step = useSteps(active, [500, 1500, 1500, 500]);
  const at = [0, 2, 1];
  return (
    <div className={`mx-halo ${step >= 3 ? "is-writing" : ""}`}>
      {SHEETS.map(([title, text, tilt, from, color], i) => (
        <div key={title} className={`mx-sheet ${step >= 1 ? "is-in" : ""}`} style={{ "--at": step >= 2 ? at[i] : from, "--tilt": step >= 2 ? "0deg" : `${tilt}deg`, "--lift": step >= 2 ? "0em" : `${[1.4, -0.8, 0.6][i]}em`, "--c": color, "--i": i }}>
          <b>{title}</b><span>{text}</span>
        </div>
      ))}
      <div className="mx-page"><b>The Letter</b><p><Typed text="The rain had not stopped for three days when Mara found the letter. It was addressed in her mother's handwriting." on={step >= 4} ms={30} /></p></div>
    </div>
  );
}

export function SiriusDemo({ active }) {
  const step = useSteps(active, [600, 1500, 1300, 1700, 900]);
  const title = step >= 5 || step < 2 ? "chapter-3.md" : "10 funniest cat fails";
  return (
    <div className={`mx-sir s${step}`}>
      <div className="mx-now"><i />{title}<b>{step >= 5 || step < 2 ? "On task" : "Rabbit hole"}</b></div>
      <div className="mx-chart"><svg viewBox="0 0 400 150" preserveAspectRatio="none"><path d="M0 34C40 28 90 40 160 33C195 34 195 122 235 122L290 120C325 120 325 34 360 33L400 33" /></svg></div>
      <div className="mx-nudge"><b>Still on chapter 3?</b><span>You've been away for 2 minutes.</span><em>Take me back</em></div>
      <svg className="mx-pointer" viewBox="0 0 20 24"><path d="M2 1v18l5-4 3 7 3-1.300-3-7h6.500Z" /></svg>
    </div>
  );
}

export function HedwigDemo({ active }) {
  const step = useSteps(active, [500, ...CLIP.map((_, i) => (i < 5 ? 260 : 620))]);
  const now = CLIP[Math.min(CLIP.length - 1, Math.max(0, step - 1))];
  return (
    <div className="mx-hed">
      <p>{CLIP.slice(0, step).map(([piece], i) => <span key={i} className={i === step - 1 ? "is-new" : ""}>{piece}</span>)}<i className="mx-caret" /></p>
      <div className="mx-odds">
        {now[1].map(([piece, chance], i) => (
          <div key={i} className={step > 0 && piece === now[0] ? "is-pick" : ""}><b>{piece.trim() || piece}</b><i><em style={{ transform: `scaleX(${step > 0 ? Math.max(0.004, chance / 100) : 0})` }} /></i><span>{step > 0 ? `${chance}%` : ""}</span></div>
        ))}
      </div>
    </div>
  );
}

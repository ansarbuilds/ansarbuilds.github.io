import { useEffect, useRef, useState } from "react";
import { ArrowDown, ArrowRight, Code, Play, RotateCcw } from "lucide-react";
import { HERO, PERSON } from "../../data/site";
import { SCENES } from "./scenes";
import SceneIcon from "./SceneIcon";
import { HaloscriptDemo, HedwigDemo, HermioneDemo, SaywhenDemo, SiriusDemo } from "./demos";
import "./machine.css";

/* The top of the home page. Each app opens in a window that floats in its own
   world, which plays behind the whole page (universe/). The windows live in a
   sticky stage and the words scroll past them. Home.jsx picks the world from
   data-world; the panel in the reading area picks the window. */

const DEMOS = { hermione: HermioneDemo, saywhen: SaywhenDemo, haloscript: HaloscriptDemo, sirius: SiriusDemo, hedwig: HedwigDemo };
const PHONE = "(max-width: 899px)";

function Windows({ active, runs, onReplay }) {
  const scene = SCENES[active];
  return (
    <>
      <div className={`mx-shade ${scene ? "is-on" : ""}`} />
      <div className="mx-screen" aria-hidden="true">
        {SCENES.map((s, i) => {
          const Demo = DEMOS[s.slug];
          return (
            <div key={s.slug} className={`mx-win is-${s.slug} ${i === active ? "is-open" : ""}`} style={{ "--glow": s.glow }}>
              <div className="mx-win-bar"><i /><i /><i /><b>{s.name}</b></div>
              <div className="mx-win-body"><Demo active={i === active} key={runs[i] || 0} /></div>
            </div>
          );
        })}
      </div>
      <div className={`mx-shelf ${scene ? "is-in" : ""}`}>
        <nav className="mx-dock" aria-label="Apps">
          {SCENES.map((s, i) => <a key={s.slug} href={`/#${s.id}`} aria-label={s.name} aria-current={i === active ? "true" : undefined}><SceneIcon scene={s} /></a>)}
        </nav>
        <button type="button" className={`mx-replay ${scene ? "is-in" : ""}`} disabled={!scene} onClick={() => onReplay(active)}><RotateCcw size={16} aria-hidden="true" />Replay{scene && <span className="sr-only"> the {scene.name} demo</span>}</button>
      </div>
    </>
  );
}

export default function Machine({ onOpening }) {
  const root = useRef(null);
  const [active, setActive] = useState(-1);
  const [runs, setRuns] = useState({});
  const scene = SCENES[active];

  // Which scene: the panel that crosses the middle of the reading area.
  useEffect(() => {
    const panels = [...root.current.querySelectorAll("[data-scene]")];
    const phone = window.matchMedia(PHONE);
    let observer;
    const watch = () => {
      observer?.disconnect();
      observer = new IntersectionObserver((entries) => {
        for (const entry of entries) if (entry.isIntersecting) setActive(Number(entry.target.dataset.scene));
      }, { rootMargin: phone.matches ? "-72% 0px -27% 0px" : "-62% 0px -37% 0px" });
      panels.forEach((panel) => observer.observe(panel));
    };
    watch();
    phone.addEventListener("change", watch);
    return () => { observer.disconnect(); phone.removeEventListener("change", watch); };
  }, []);

  return (
    <div ref={root} className="mx" style={scene ? { "--mx-bg": scene.bg, "--mx-ink": scene.ink } : undefined}>
      <div className="mx-stage"><Windows active={active} runs={runs} onReplay={(i) => setRuns((r) => ({ ...r, [i]: (r[i] || 0) + 1 }))} /></div>
      <div className="mx-copy">
        <section className="mx-hero" id="top" data-world="home" data-scene="-1" aria-labelledby="hero-title">
          <h1 id="hero-title"><span className="sr-only">{PERSON.name}. </span>{[`${HERO.title[0]} ${HERO.title[1]}`, HERO.title[2]].map((line) => <span key={line}>{line} </span>)}</h1>
          <p className="mx-text">{HERO.lede}</p>
          <div className="mx-actions"><a className="mx-btn" href="#shipped">Watch them run<ArrowDown size={16} aria-hidden="true" /></a><a className="mx-link" href="#get">Get the apps</a></div>
          <p className="mx-hint"><span className="is-mouse">Move to steer the ship. Click the sky to fire.</span><span className="is-touch">Tap the sky to fire.</span></p>
          <button type="button" className="mx-reel" onClick={onOpening}><Play size={14} aria-hidden="true" />Watch the opening, with sound</button>
        </section>
        <section className="mx-offline" id="offline" data-world="offline" data-scene="-1" aria-label="About this page">
          <Code aria-hidden="true" />
          <p>This isn't a video. <span>Your graphics chip is drawing it right now.</span></p>
          <p className="mx-drawn">I built this page the same way as the apps below, and <a href="https://github.com/ansarbuilds/ansarbuilds.github.io" target="_blank" rel="noopener noreferrer">its code is on GitHub</a> too.</p>
        </section>
        <section id="shipped" aria-label="What I've built">
          {SCENES.map((s, i) => [
            // Open sky first: the world arrives and the emblem builds itself.
            <div className="mx-arrive" key={`${s.slug}-arrive`} data-world={s.slug} data-emblem={s.slug} data-scene="-1" />,
            <article className="mx-panel" id={s.id} data-world={s.slug} data-scene={i} key={s.slug} style={{ "--accent": s.accent }} aria-labelledby={`scene-${s.slug}`}>
              {s.tag && <p className="mx-who">{s.tag}</p>}
              <h2 id={`scene-${s.slug}`}>{s.name}</h2>
              <p className="mx-line">{s.line}</p>
              <p className="mx-text">{s.text}</p>
              <p className="mx-proof"><strong>{s.proof[0]}</strong> <span>{s.proof[1]}</span></p>
              <div className="mx-actions"><a className="mx-btn" href={`/work/${s.slug}/`} aria-label={`${s.cta}: ${s.name}`}>{s.cta}<ArrowRight size={16} aria-hidden="true" /></a></div>
              {s.fine && <p className="mx-fine">{s.fine}</p>}
            </article>,
          ])}
        </section>
      </div>
    </div>
  );
}

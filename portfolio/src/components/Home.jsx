import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Play } from "lucide-react";
import { CONTACT, HOW_I_WORK, PERSON, STORY } from "../data/site";
import { DEEP_DIVE_MODELS, UNIFIED_FILM, UNIFIED_SPOTLIGHT } from "../data/modelsSpotlight";
import TELEMETRY from "../data/telemetry.json";
import { Button, Reveal } from "./bits";
import Machine from "./machine/Machine";
import SceneIcon from "./machine/SceneIcon";
import { SCENES } from "./machine/scenes";
import Universe from "./universe/Universe";
import Opening, { openingWanted } from "./universe/Opening";
import { PALETTES } from "./universe/palettes";
import useSceneNav from "./universe/useSceneNav";

/* The home page, in the order the story is told: the apps, each in its own
   world (machine/Machine.jsx), the test results, the models film, where to get
   each one, who I am, how I work, and how to reach me. One film of seven
   worlds plays behind all of it (universe/); each section names its world in
   data-world. */

const ALL = ["home", "offline", ...SCENES.map((s) => s.slug)];
const EMBLEMS = Object.fromEntries(SCENES.map((s) => [s.slug, [s.icon, s.slug === "hermione" ? 1.22 : 1]]));

function Telemetry() {
  const numbers = [
    [TELEMETRY.lines.toLocaleString("en-US"), "lines of code committed"],
    [String(TELEMETRY.repos), "repositories"],
    [TELEMETRY.commits.toLocaleString("en-US"), "commits"],
    ["3", "apps released"],
  ];
  return (
    <div className="ab-wrap ab-numbers">
      <dl className="ab-telemetry">
        {numbers.map(([value, label]) => (
          <div key={label}><dt className="ab-telemetry-label">{label}</dt><dd className="ab-telemetry-value">{value}</dd></div>
        ))}
      </dl>
      <p className="ab-telemetry-note">Counted across every repository I own, public and private, the same way as <a href={TELEMETRY.source} target="_blank" rel="noopener noreferrer">my GitHub profile</a>. Synced {TELEMETRY.syncedAt}.</p>
    </div>
  );
}

function Story() {
  return (
    <section className="ab-section ab-story" id="about" data-world="sirius" aria-labelledby="story-title">
      <div className="ab-wrap ab-split">
        <Reveal className="ab-split-label"><p className="ab-kicker">{STORY.title}</p></Reveal>
        <div className="ab-story-body">
          <h2 id="story-title" className="sr-only">{STORY.title}</h2>
          {STORY.paragraphs.map((text, i) => <Reveal as="p" key={i} delay={i * 80} className={i === 0 ? "is-lead" : ""}>{text}</Reveal>)}
        </div>
      </div>
    </section>
  );
}

// Exact matches on 240 unseen requests, from the models page's own dataset.
const RESULTS = DEEP_DIVE_MODELS.find((m) => m.id === "hermione").chartTabs.find((t) => t.id === "exact");
const ROWS = [["Qwen3.5-2B base", "The same model before training"], ["Hermione 4B", "Larger 4B version, held back"], ["Hermione AI 2B v2", "Hermione AI"], ["Hermione AI + Web", "Hermione AI with web search"]]
  .map(([match, label]) => ({ label, ...pick(RESULTS.series.find((row) => row.label.startsWith(match))) }));
function pick({ value }) { return { value }; }

function Results() {
  const ref = useRef(null);
  const [seen, setSeen] = useState(false);
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => { if (entry.isIntersecting) { setSeen(true); observer.disconnect(); } }, { threshold: 0.35 });
    observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);
  return (
    <section className="rg" id="results" data-world="hermione" aria-labelledby="results-title">
      <div className="ab-wrap">
        <h2 id="results-title">The smaller model won, so it shipped.</h2>
        <p className="lx-lede">Every Hermione model takes the same kind of test before release: 240 requests it has never seen. Below {RESULTS.gate.value}%, it doesn't ship. The bigger one didn't.</p>
      <div className={`rg-chart ${seen ? "is-in" : ""}`} ref={ref}>
        <p className="rg-line" style={{ bottom: `${RESULTS.gate.value}%` }}><span>{RESULTS.gate.value}% to ship</span></p>
        <ul>{ROWS.map((row, i) => <li key={row.label} className={row.value >= RESULTS.gate.value ? "is-over" : ""} style={{ "--v": `${row.value}%`, "--i": i }}><i /><b>{row.value.toFixed(1)}%</b><span>{row.label}</span></li>)}</ul>
      </div>
      <p className="rg-note">Height is the share of requests done exactly right. The web version was tested on its own set of requests, where the untrained model scored 52.1%. These are my own tests.</p>
      </div>
    </section>
  );
}

function ModelsSection() {
  const [playing, setPlaying] = useState(false);
  return (
    <section className="lx" id="models" data-world="hedwig" aria-labelledby="models-title">
      <div className="ab-wrap">
        <h2 id="models-title">Two models, trained for {UNIFIED_SPOTLIGHT.stats[0][0]}.</h2>
        <p className="lx-lede">Hermione AI is a small model taught to run an app. Hedwig is one I built from nothing. Both run offline, and this is how they were made.</p>
        <div className="lx-film">
          {playing
            ? <video src={UNIFIED_FILM.src} poster={UNIFIED_FILM.poster} controls autoPlay playsInline />
            : <><img src={UNIFIED_FILM.poster} alt="" loading="lazy" decoding="async" /><button type="button" className="lx-play" onClick={() => setPlaying(true)}><Play size={16} aria-hidden="true" />Play film<span className="sr-only">: {UNIFIED_FILM.title}</span> (1 min)</button></>}
        </div>
        <div className="lx-links">{UNIFIED_SPOTLIGHT.links.map((link) => <Button key={link.href} href={link.href} primary={link.primary}>{link.label}</Button>)}</div>
      </div>
    </section>
  );
}

function GetThem({ onPoint }) {
  return (
    <section className="lx" id="get" data-world="haloscript" aria-labelledby="get-title">
      <div className="ab-wrap">
        <h2 id="get-title">Put one on your own machine.</h2>
      </div>
      <ul className="pn" onPointerLeave={() => onPoint(null)} onBlur={() => onPoint(null)}>
        {SCENES.map((s) => (
          <li key={s.slug} onPointerEnter={(event) => { if (event.pointerType !== "touch") onPoint(s.slug); }} onFocus={() => onPoint(s.slug)}>
            <span className="mx-line-icon"><SceneIcon scene={s} /></span>
            <h3><a href={`/work/${s.slug}/`}>{s.name}</a></h3>
            <p><span>{s.get.on}</span><span>{s.get.state}</span></p>
            <Button href={s.get.href}>{s.get.label}</Button>
          </li>
        ))}
      </ul>
    </section>
  );
}

function HowIWork() {
  return (
    <section className="ab-section ab-how" id="how" data-world="offline" aria-labelledby="how-title">
      <div className="ab-wrap ab-split">
        <Reveal className="ab-split-label"><p className="ab-kicker">{HOW_I_WORK.title}</p><h2 id="how-title" className="sr-only">{HOW_I_WORK.title}</h2></Reveal>
        <div>
          <ol className="ab-principles">
            {HOW_I_WORK.points.map(([lead, text], i) => (
              <Reveal as="li" delay={i * 70} key={lead}><span className="ab-index">0{i + 1}</span><p><strong>{lead}</strong> {text}</p></Reveal>
            ))}
          </ol>
          <Reveal as="dl" className="ab-tools">
            {HOW_I_WORK.tools.map(([group, list]) => <div key={group}><dt>{group}</dt><dd>{list}</dd></div>)}
          </Reveal>
        </div>
      </div>
    </section>
  );
}

// What the film says as it ends (universe/story.js).
const ENDING = { fleet: "Then everything I built went back for it.", free: "What it kept is yours again." };
function Contact({ line }) {
  return (
    <section className="ab-section ab-contact is-place" id="contact" data-world="home" aria-labelledby="contact-title">
      {line && <p key={line} className="op-end" aria-hidden="true">{line}</p>}
      <div className="ab-wrap">
        <Reveal><p className="ab-kicker">Contact</p></Reveal>
        <Reveal delay={60}><h2 id="contact-title" className="ab-contact-title">{CONTACT.title}</h2></Reveal>
        <Reveal delay={120}><p className="ab-line">{CONTACT.line}</p></Reveal>
        <Reveal delay={160}><a className="ab-email" href={`mailto:${PERSON.email}`}>{PERSON.email}</a></Reveal>
        <Reveal delay={200} className="ab-actions">
          <Button href={PERSON.github}>GitHub</Button>
          <Button href={PERSON.linkedin}>LinkedIn</Button>
        </Reveal>
      </div>
    </section>
  );
}

export default function Home() {
  const root = useRef(null);
  const stage = useRef(null);
  const [here, setHere] = useState("home");
  const [emblem, setEmblem] = useState(null);
  const [pointed, setPointed] = useState(null);
  // The opening: "auto", "asked", or over. `shot` is the one on screen.
  const [opening, setOpening] = useState(() => (openingWanted() ? "auto" : false));
  const [shot, setShot] = useState(null);
  const [still, setStill] = useState(false);
  const [finale, setFinale] = useState(false);
  // Title cards of the ending, over the contact section.
  const [line, setLine] = useState(null);
  const onCue = useCallback((name) => { if (name === "fleet" || name === "free" || name === "clear") setLine(ENDING[name] || null); else if (name === "end" || name === "none") { setOpening(false); setShot(null); if (name === "none") setStill(true); } else setShot(name); }, []);
  const onSkip = useCallback(() => { setOpening(false); setShot(null); }, []);
  const world = pointed || here;

  // The section across the middle of the window picks the world.
  useEffect(() => {
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) if (entry.isIntersecting) {
        const el = entry.target, { world: name, emblem: crest } = el.dataset, same = (other) => (other?.dataset?.world === name ? other : el);
        setHere(name); setPointed(null); setEmblem(crest || null); setFinale(el.id === "contact"); if (el.id !== "contact") setLine(null);
        stage.current = [same(el.previousElementSibling), same(el.nextElementSibling)];
      }
    }, { rootMargin: "-55% 0px -44% 0px" });
    root.current.querySelectorAll("[data-world]").forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, []);

  const scene = useMemo(() => ({ slug: world, bg: PALETTES[world].bg, accent: PALETTES[world].accent, ink: "#ffffff" }), [world]);
  useSceneNav(root, scene);
  return (
    <div className="uv" ref={root}>
      <Universe world={world} all={ALL} emblem={pointed ? null : emblem} emblems={EMBLEMS} stage={stage} story finale={finale} opening={opening} onCue={onCue} />
      {opening && <Opening shot={shot} onSkip={onSkip} />}
      <Machine onOpening={still ? null : () => setOpening("asked")} />

      <Results />
      <ModelsSection />
      <GetThem onPoint={setPointed} />
      <Story />
      <Telemetry />
      <HowIWork />
      <Contact line={line} />
    </div>
  );
}

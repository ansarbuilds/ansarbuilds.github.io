import { useEffect, useRef, useState } from "react";
import { Pause, Play, Volume2, VolumeX } from "lucide-react";
import { shake } from "./flight";
import { BREAK, DEAD, JOIN, living, opening as reel, ROUND, scene, SHOTS } from "./story";
import "./world.css";

/* The film behind the page: a canvas that plays `world` (worlds.js) and tears
   a portal into the next one when it changes. The engine loads after the page
   does. It stops off screen, in a hidden tab and when paused; reduced motion
   gets one still frame per world. `emblem` names an app whose icon should build
   itself out of light, and `stage` holds the elements being scrolled past, so
   the camera can follow. One ship and its wingmen fly through all of it (flight.js), and
   sound.js can be turned on to go with them. A slow machine gets a softer picture, and
   one with no graphics chip a still.
   `story` adds the fights (story.js) and `finale` the ending. `opening` plays the
   opening: "auto" on arrival, "asked" with sound. `onCue` hears each shot by
   name, then "end", or "none" where it can't be played. */

// The most pixels in the picture, and how many of them the worlds are worked out at.
const PIXELS = 2.5e6, WORLD = 0.72e6;
const KEY = "ab-film-paused";
const saved = () => { try { return localStorage.getItem(KEY) === "1"; } catch { return false; } };

export default function Universe({ world, all = false, emblem = null, emblems = null, stage = null, className = "", story = false, finale = false, opening = false, onCue = null }) {
  const poke = useRef(null);
  const crest = useRef(emblem);
  useEffect(() => { crest.current = emblem; }, [emblem]);
  const props = useRef({});
  useEffect(() => { props.current = { finale, opening, onCue }; poke.current?.(); }, [finale, opening, onCue]);
  const ref = useRef(null);
  const wanted = useRef(world);
  const [paused, setPaused] = useState(false);
  const halted = useRef(false);
  const [loud, setLoud] = useState(false);
  const sound = useRef(null);
  const score = useRef(null);

  useEffect(() => { setPaused(saved()); }, []);
  useEffect(() => { halted.current = paused; poke.current?.(); }, [paused]);
  // Sound belongs to the moving picture: quiet when it is paused or hidden.
  useEffect(() => {
    const settle = () => { if (loud && !paused && !document.hidden) sound.current?.on(); else sound.current?.off(); };
    settle(); document.addEventListener("visibilitychange", settle);
    return () => document.removeEventListener("visibilitychange", settle);
  }, [loud, paused]);
  useEffect(() => () => sound.current?.free(), []);
  useEffect(() => { wanted.current = world; poke.current?.(); }, [world]);

  useEffect(() => {
    const canvas = ref.current;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)");
    let film, gone = false, frame = 0, last = 0, seen = true, stuck = false;
    let now = wanted.current, next = null, mix = 0, time = 21, rush = 0, lastY = window.scrollY;
    // One heavy moment shouldn't blur the rest: it tries again in the next world.
    let retries = 6, detail = 1, slow = 0, pace = 99, paced = 0, usual = 16, before = 0, shown = false, go = 0, arrive = [1, 1], grain = null;
    const look = [0, 0], aim = [0, 0], helm = [0, 0];
    let trick = 0;
    const apps = Object.keys(emblems || {});
    // The story: seconds in this world, who has been hit, and the opening's reel.
    let clock = 0, round = 0, dead = [...DEAD], shot = -9, over = null, play = null, waited = 0, flash = 0, rise = 1, sharp = false, crew = [], since = 99;
    // The models this page can show.
    const models = () => ["ship", ...film.built(all || [wanted.current]), ...(story ? ["hunter", "titan"] : [])];
    const again = () => { since = 99; clock = 0; round = 0; dead = [...DEAD]; shot = -9; };
    const stopReel = (cue) => { play = null; score.current = null; waited = 0; sharp = true; sound.current?.hush(); again(); now = "home"; next = null; mix = 0; arrive = [1, 1]; go = 0; rush = 0; grain = null; props.current.opening = false; props.current.onCue?.(cue); };

    const fit = () => {
      const w = canvas.clientWidth || 1, h = canvas.clientHeight || 1, dpr = window.devicePixelRatio || 1;
      // Slower: the worlds soften first, then the ships and the rest with them.
      const scale = Math.min(dpr, Math.sqrt(PIXELS / (w * h))) * Math.min(1, detail / 0.78);
      const W = Math.max(2, Math.round(w * scale)), H = Math.max(2, Math.round(h * scale));
      film.size(W, H, Math.min(1, Math.sqrt(WORLD / (W * H)) * Math.min(1, detail < 0.78 ? 0.78 : detail)));
    };
    const draw = () => {
      const upright = canvas.width < canvas.height, at = { time, look, helm, trick, rush, upright };
      // A machine that struggles flies the lead alone, with nobody after it.
      const alone = detail <= 0.7, cast = (name, more, war) => scene(name, { ...at, ...more }, { alone, ...war });
      if (still()) film.draw({ world: now, time: 24, look: [0, 0], ship: film.software ? [] : [scene(now, { time: 24, upright }).cast], samples: film.software ? 1 : 12 });
      else if (play) {
        const it = reel(play.t, play.shots), cut = it.shot !== play.shot, squeeze = upright ? 0.62 : 1;
        if (cut) { play.shot = it.shot; props.current.onCue?.(it.shot.name); }
        for (const thing of it.cast) if (thing.kind !== "titan") thing.uAt = [thing.uAt[0] * squeeze, thing.uAt[1], thing.uAt[2]];
        film.draw({ world: it.shot.world, time: it.time, look: it.look, arrive: [it.arrive, 0], rush: it.rush, ship: [it.cast], bolts: it.bolts, shake: it.shake, expose: it.expose, cut });
        sound.current?.world(it.shot.world); sound.current?.engine({ uAt: [0, 0, 6], uBoost: 0.5 });
      }
      else {
        const leave = next ? Math.min(1, mix * 1.6) : 0, here = cast(now, { go, arrive: arrive[0], leave }, story && film.armed() ? (over !== null ? { end: over, crew: apps } : alone ? {} : { crew, since, war: { clock, dead, shot } }) : {}), there = next && cast(next, { arrive: arrive[1] }, { crew }), lead = (there || here).lead, jolt = shake(lead, leave, time, trick);
        film.draw({ world: now, next, mix, time, look, arrive, go, rush: Math.max(rush * 0.5, arrive[0] ** 3 * 1.6), grain, ship: [here.cast, there?.cast], bolts: here.bolts, motes: here.motes, shake: jolt.map((v, i) => v + here.shake[i]), expose: (1 + 7 * flash * flash) * rise, cut: sharp }); sharp = false;
        sound.current?.world(next || now); sound.current?.engine(lead);
      }
      if (!shown) { shown = true; canvas.classList.add("is-live"); film.dress(...models()); if (all) for (const name of all) film.load(name); if (story) film.arm(); if (emblems) for (const [name, src] of Object.entries(emblems)) film.emblem(name, src); }
    };
    const keep = (gap) => {
    // Can't keep up: draw fewer pixels. Still can't: stop on a frame.
    usual += (Math.min(gap, 200) - usual) * 0.05;
    if (gap < 600 || detail < 0.4) slow = gap > Math.max(next ? 60 : 24, pace * 1.45) ? slow + (gap > 90 ? 4 : 1) : Math.max(0, slow - 0.5);
    if (slow > 24) {
      slow = 0;
      if (detail === 1) before = usual;
      // Far fewer pixels and no faster: the browser is holding it back, not us.
      if (detail < 0.65 && detail > 0.5 && usual > before * 0.92 && usual < 40) { detail = 1; pace = usual; fit(); }
      else if (detail > 0.4) { detail *= 0.78; fit(); } else if (gap > 90) stuck = true;
    }
    };
    const still = () => calm.matches || halted.current || stuck;
    const tick = (at) => {
      frame = 0;
      if (gone || !seen || document.hidden || film.lost()) return;
      film.load(wanted.current);
      if (props.current.opening) {
        if (still()) { stopReel(play ? "end" : "none"); frame = requestAnimationFrame(tick); return; }
        // Everything it needs, or as much as there is after four seconds.
        if (!play) {
          frame = requestAnimationFrame(tick); film.arm(); film.dress(...models()); for (const s of SHOTS) film.load(s.world);
          const all = SHOTS.every((s) => film.ready(s.world)), gap = last ? Math.min(at - last, 60) : 16; last = at; waited += gap / 1000;
          if (shown === false) { pace = Math.min(pace, gap); paced++; }
          if (waited > 9) { stopReel("none"); return; }
          if (paced >= 8 && film.armed() && film.ready("home") && ((all && film.dressed(...models())) || waited > 4) && (sound.current || props.current.opening !== "asked")) { play = { t: 0, shots: SHOTS.filter((s) => film.ready(s.world)), shot: null }; time = 21; score.current = () => play && sound.current?.score(play.shots, play.t); if (props.current.opening === "asked") score.current(); }
          return;
        }
      } else if (play) stopReel("end");
      if (still()) {
        // One frame of the world asked for, once it has compiled.
        if (film.ready(wanted.current)) { now = wanted.current; next = null; draw(); } else frame = requestAnimationFrame(tick);
        return;
      }
      frame = requestAnimationFrame(tick);
      const gap = last ? at - last : 16;
      // Browsers saving battery draw 30 frames a second at most. Learn that
      // before there is anything to draw, so it isn't taken for a slow machine.
      if (!shown && last) { pace = Math.min(pace, gap); paced++; }
      if (!shown && (paced < 8 || !film.ready(now))) { last = at; if (!film.ready(now)) now = wanted.current; return; }
      const dt = Math.min(gap, 60) / 1000;
      last = at;
      if (play) {
        play.t += dt; time += dt;
        if (reel(play.t, play.shots)) { keep(gap); draw(); return; }
        const named = play.shot.title; stopReel("end"); if (named) rise = 0; else flash = 1;
      }
      flash = Math.max(0, flash - dt / 0.7); rise = Math.min(1, rise + dt / 0.8);
      // Scrolling hurries the flight.
      const y = window.scrollY, speed = Math.min(3.5, Math.abs(y - lastY) / (dt * 1400));
      lastY = y; rush += (speed - rush) * (speed > rush ? 0.12 : 0.04); time += dt * (1 + rush);
      for (const i of [0, 1]) { const step = (aim[i] - look[i]) * (1 - Math.exp(-dt * 3.2)); look[i] += step; helm[i] += (step / dt - helm[i]) * (1 - Math.exp(-dt * 6)); }
      trick = Math.max(0, trick - dt / 1.25);
      if (!next && wanted.current !== now && film.ready(wanted.current)) { next = wanted.current; mix = 0; arrive[1] = 1; sound.current?.portal(); }
      if (next) { mix += dt / (wanted.current === next ? 1.15 : 0.45); if (mix >= 1) { now = next; next = null; mix = 0; arrive[0] = arrive[1]; go = 0; again(); if (detail < 1 && detail > 0.55 && retries-- > 0) { detail = Math.min(1, detail / 0.78); slow = 0; fit(); } } }
      arrive = arrive.map((v, i) => Math.max(0, v - (i === 0 && next ? 0 : dt / 2.8)));
      // Where the section is on its way past.
      const [first, end] = stage?.current || [];
      if (first) { const top = first.getBoundingClientRect().top, bottom = end.getBoundingClientRect().bottom, half = window.innerHeight / 2; const aimed = Math.max(-1, Math.min(1, (half - (top + bottom) / 2) / (half + (bottom - top) / 2))); if (!next) go += (aimed - go) * 0.06; }
      if (grain && grain.name !== crest.current) { grain.gone += dt / 1.5; if (grain.gone >= 1) grain = null; }
      else if (grain) { const was = grain.form; grain.form = Math.min(1, was + dt / 2.4); if (was < 0.78 && grain.form >= 0.78) sound.current?.lock(); }
      else if (crest.current && !next && now === crest.current) grain = { name: crest.current, form: 0, gone: 0 };
      // The fight, or at the foot of the page the ending.
      const was = clock, crossed = (t) => was < t && clock >= t; clock += dt;
      if (Math.floor(clock / ROUND) !== round) { round = Math.floor(clock / ROUND); dead = [...DEAD]; }
      // This world's own ship leaves its emblem and joins, once.
      since += dt;
      if (story && !next && crossed(JOIN) && emblems?.[now] && !crew.includes(now)) { crew = [...crew, now]; since = 0; sound.current?.boost(); }
      if (now !== "home" || (!props.current.finale && !next)) over = null;
      else if (props.current.finale || over !== null) { const last_ = over || 0; over = last_ + dt; for (let i = 0; i < 6; i++) if (last_ < 1.7 + i * 0.56 && over >= 1.7 + i * 0.56) sound.current?.blast(0.45); if (last_ < BREAK && over >= BREAK) sound.current?.blast(2); for (const [name, t] of [["fleet", 0.6], ["free", BREAK + 2.2], ["clear", BREAK + 9]]) if (last_ < t && over >= t) { props.current.onCue?.(name); if (name === "free") sound.current?.home(); } }
      if (story && over === null && detail > 0.7) for (const t of dead) if (crossed(round * ROUND + t)) sound.current?.blast(0.6);
      keep(gap);
      draw();
    };
    const wake = () => { last = 0; if (film && !frame) frame = requestAnimationFrame(tick); };
    poke.current = wake;

    const onMove = (event) => { if (event.pointerType !== "touch") { aim[0] = event.clientX / window.innerWidth - 0.5; aim[1] = 0.5 - event.clientY / window.innerHeight; } };
    // A click or tap that isn't on anything: boost, with a roll.
    let pressed = null;
    const onDown = (event) => { pressed = [event.clientX, event.clientY]; };
    const onUp = (event) => {
      const [x, y] = pressed || [1e4, 0]; pressed = null;
      if (trick || still() || !seen || Math.hypot(event.clientX - x, event.clientY - y) > 8 || event.target.closest?.("a, button, input, textarea, select, video, dialog, [role]") || String(window.getSelection())) return;
      if (props.current.opening) return;
      trick = 1; sound.current?.boost();
      if (!story || over !== null) return;
      // It fires as it goes, and hits whatever is after it.
      const c = clock - round * ROUND, [near] = living(c, dead); shot = clock; sound.current?.shot();
      if (near !== undefined) dead[near] = c + 0.24;
    };
    const onLost = (event) => { event.preventDefault(); canvas.classList.remove("is-live"); };
    const watcher = new IntersectionObserver(([entry]) => { seen = entry.isIntersecting; wake(); });
    const sizer = new ResizeObserver(() => { if (film) { fit(); wake(); } });
    import("./engine").then(({ createUniverse }) => {
      if (gone) return;
      film = createUniverse(canvas, () => { if (still()) wake(); });
      if (!film) { props.current.onCue?.("none"); return; }
      if (film.software) { detail = 0.3; stuck = true; }
      film.load(now); fit(); wake();
      watcher.observe(canvas); sizer.observe(canvas);
    });
    window.addEventListener("pointermove", onMove, { passive: true });
    window.addEventListener("pointerdown", onDown, { passive: true });
    window.addEventListener("pointerup", onUp, { passive: true });
    document.addEventListener("visibilitychange", wake);
    calm.addEventListener("change", wake);
    canvas.addEventListener("webglcontextlost", onLost);
    return () => {
      gone = true; cancelAnimationFrame(frame); poke.current = null; watcher.disconnect(); sizer.disconnect();
      window.removeEventListener("pointermove", onMove); window.removeEventListener("pointerdown", onDown); window.removeEventListener("pointerup", onUp);
      document.removeEventListener("visibilitychange", wake);
      calm.removeEventListener("change", wake);
      canvas.removeEventListener("webglcontextlost", onLost);
      film?.free();
    };
    // `all` is a constant list; the film is made once per mount.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const toggle = () => { const value = !paused; setPaused(value); try { localStorage.setItem(KEY, value ? "1" : "0"); } catch { /* private window */ } };
  const listen = async () => {
    if (!sound.current) { const { createSound } = await import("./sound"); sound.current ||= createSound(); }
    score.current?.();
    setLoud(!loud);
  };
  // Asked for: it plays whatever the pause button said, and with its sound.
  useEffect(() => {
    if (opening !== "asked") return;
    halted.current = false; setPaused(false);
    import("./sound").then(({ createSound }) => { sound.current ||= createSound(); setLoud(true); poke.current?.(); });
  }, [opening]);
  return (
    <>
      <canvas ref={ref} className={`uv-film ${className}`} aria-hidden="true" />
      <button type="button" className="uv-pause" onClick={toggle} aria-label={paused ? "Play background" : "Pause background"}>{paused ? <Play size={16} aria-hidden="true" /> : <Pause size={16} aria-hidden="true" />}</button>
      <button type="button" className="uv-pause is-sound" onClick={listen} aria-label={loud ? "Turn sound off" : "Turn sound on"}>{loud ? <Volume2 size={16} aria-hidden="true" /> : <VolumeX size={16} aria-hidden="true" />}</button>
    </>
  );
}

import { useEffect, useRef, useState } from "react";
import { Volume2, VolumeX } from "lucide-react";
import { PERSON } from "../../data/site";
import { cue, LENGTH, WORDS } from "./cues";

/* The opening film (made in film/) with its words set over it, and the way out.
   `asked` plays it with sound; by itself it plays silent, as browsers require,
   with a button for the sound. If the browser can't or won't play it, or it
   takes too long to arrive, the page simply opens. */
const SEEN = "ab-opening-ride"; // a new name for a new film, so it plays once for everyone
const FADE = 1.1;

/* It plays by itself once a visit, at the top of the home page, and a refresh
   halfway starts it over. Never with reduced motion, a paused film or a
   saved-data connection, and never again for someone who pressed Skip. The hero has a button for watching it. */
export function openingWanted() {
  try {
    const { pathname, hash } = window.location;
    return pathname === "/" && !hash && window.scrollY < 40 && !window.matchMedia("(prefers-reduced-motion: reduce)").matches && !navigator.connection?.saveData
      && localStorage.getItem("ab-film-paused") !== "1" && localStorage.getItem(SEEN) !== "skip" && !sessionStorage.getItem(SEEN);
  } catch { return false; }
}
const remember = (store, value) => { try { window[store].setItem(SEEN, value); } catch { /* private window */ } };

// The year, running on from the last one like a counter.
function Year({ to }) {
  const [now, setNow] = useState(to), last = useRef(to);
  useEffect(() => {
    const from = last.current, start = performance.now(); let frame;
    const run = (at) => { const k = Math.min(1, (at - start) / 550); last.current = Math.round(from + (to - from) * (1 - (1 - k) ** 3)); setNow(last.current); if (k < 1) frame = requestAnimationFrame(run); };
    frame = requestAnimationFrame(run); return () => cancelAnimationFrame(frame);
  }, [to]);
  return <p className="op-year">{now}</p>;
}

// `onEnd` when the page may start showing underneath, `onGone` once it's off.
export default function Opening({ asked, leaving, onEnd, onGone }) {
  const video = useRef(null);
  const [shot, setShot] = useState(null);
  const [quiet, setQuiet] = useState(!asked);
  const skip = () => { remember("localStorage", "skip"); onEnd(); };

  useEffect(() => {
    if (leaving) { const timer = setTimeout(onGone, FADE * 1000); return () => clearTimeout(timer); }
    const html = document.documentElement, stop = () => { remember("sessionStorage", "1"); onEnd(); };
    html.classList.add("is-opening");
    window.scrollTo({ top: 0, behavior: "instant" });
    const onKey = (event) => { if (["Escape", " ", "ArrowDown", "PageDown", "End"].includes(event.key) && !event.target.closest?.("button")) stop(); };
    // A real scroll or swipe, not a hand resting on the trackpad.
    let rolled = 0, rolledAt = 0, touched = 0;
    const onWheel = (event) => { if (event.timeStamp - rolledAt > 400) rolled = 0; rolledAt = event.timeStamp; rolled += event.deltaY * (event.deltaMode ? 30 : 1); if (Math.abs(rolled) > 140) stop(); };
    const onTouch = (event) => { touched = event.touches[0].clientY; }, onMove = (event) => { if (Math.abs(event.touches[0].clientY - touched) > 50) stop(); };
    window.addEventListener("wheel", onWheel, { passive: true }); window.addEventListener("touchstart", onTouch, { passive: true }); window.addEventListener("touchmove", onMove, { passive: true }); window.addEventListener("keydown", onKey);
    return () => { html.classList.remove("is-opening"); html.classList.add("is-landing"); setTimeout(() => html.classList.remove("is-landing"), 1700); window.removeEventListener("wheel", onWheel); window.removeEventListener("touchstart", onTouch); window.removeEventListener("touchmove", onMove); window.removeEventListener("keydown", onKey); };
  }, [leaving, onEnd, onGone]);

  useEffect(() => {
    const film = video.current; let frame, over = false;
    const finish = () => { if (!over) { over = true; remember("sessionStorage", "1"); onEnd(); } };
    film.src = `/opening/${window.matchMedia("(max-width: 899px)").matches ? "film-small" : "film"}.mp4`;
    film.muted = !asked;
    film.play().catch(() => { if (over) return; film.muted = true; setQuiet(true); return film.play(); }).catch(() => finish());
    const late = setTimeout(() => { if (!film.currentTime) finish(); }, 8000);
    const watch = () => {
      frame = requestAnimationFrame(watch);
      if (!film.currentTime) return;
      setShot(cue(film.currentTime)); if (film.currentTime > LENGTH - FADE) finish();
    };
    frame = requestAnimationFrame(watch);
    film.addEventListener("error", finish); film.addEventListener("ended", finish);
    return () => { over = true; clearTimeout(late); cancelAnimationFrame(frame); film.removeEventListener("error", finish); film.pause(); film.removeAttribute("src"); film.load(); };
  }, [asked, onEnd]);
  // Skipped with the sound on, it fades with the picture.
  useEffect(() => {
    if (!leaving) return;
    const film = video.current, from = film.volume, start = performance.now();
    const timer = setInterval(() => { film.volume = Math.max(0, from * (1 - (performance.now() - start) / (FADE * 900))); }, 40);
    return () => clearInterval(timer);
  }, [leaving]);

  const listen = () => { const film = video.current; film.muted = !film.muted; setQuiet(film.muted); };
  const { year, say, small, big, title, lit } = shot || {};
  return (
    <div className={`op ${leaving ? "is-leaving" : ""}`} role="region" aria-label="Opening film">
      <video ref={video} className="op-film" playsInline preload="auto" aria-hidden="true" tabIndex={-1} />
      {lit && <p className="op-words" aria-hidden="true">{WORDS.map((word, i) => <span key={word} className={lit[i] ? "is-lit" : ""}>{word}</span>)}</p>}
      {(say || year) && <div className="op-card">
        {year > 0 && <Year to={year} />}
        <p key={say} className={`op-say ${big ? "is-app" : ""}`}>{small && <small>{small}</small>}{say}</p>
      </div>}
      {title && <p className="op-name" aria-label={PERSON.name}>{PERSON.name.split(" ").map((word) => <span key={word}>{word}</span>)}</p>}
      {!leaving && <div className="op-keys">
        <button type="button" onClick={listen} aria-pressed={!quiet}>{quiet ? <VolumeX size={16} aria-hidden="true" /> : <Volume2 size={16} aria-hidden="true" />}Sound</button>
        <button type="button" onClick={skip}>Skip</button>
      </div>}
    </div>
  );
}

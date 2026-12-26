import { useEffect } from "react";
import { PERSON } from "../../data/site";
import { SHOTS } from "./story";

/* The title cards over the opening, and the way out of it. The film itself is
   played by Universe.jsx, which says which shot is on. Black until it starts. */
const SEEN = "ab-opening";
const NAME = PERSON.name;
const FIRST = SHOTS[0].say;

/* It plays by itself once a visit, at the top of the home page. Never with
   reduced motion, a paused film or a saved-data connection, and never again
   for someone who has skipped it. The hero has a button for watching it. */
export function openingWanted() {
  try {
    const { pathname, hash } = window.location;
    return pathname === "/" && !hash && window.scrollY < 40 && !window.matchMedia("(prefers-reduced-motion: reduce)").matches && !navigator.connection?.saveData
      && localStorage.getItem("ab-film-paused") !== "1" && localStorage.getItem(SEEN) !== "skip" && !sessionStorage.getItem(SEEN);
  } catch { return false; }
}
const remember = (store, value) => { try { window[store].setItem(SEEN, value); } catch { /* private window */ } };

export default function Opening({ shot, onSkip }) {
  useEffect(() => {
    const html = document.documentElement, skip = () => { remember("localStorage", "skip"); onSkip(); };
    html.classList.add("is-opening");
    window.scrollTo({ top: 0, behavior: "instant" });
    const onKey = (event) => { if (["Escape", " ", "ArrowDown", "PageDown", "End"].includes(event.key) && !event.target.closest?.("button")) skip(); };
    window.addEventListener("wheel", skip, { passive: true }); window.addEventListener("touchmove", skip, { passive: true }); window.addEventListener("keydown", onKey);
    return () => { html.classList.remove("is-opening"); html.classList.add("is-landing"); setTimeout(() => html.classList.remove("is-landing"), 1700); window.removeEventListener("wheel", skip); window.removeEventListener("touchmove", skip); window.removeEventListener("keydown", onKey); };
  }, [onSkip]);
  useEffect(() => { if (shot) remember("sessionStorage", "1"); }, [shot]);
  const say = shot ? SHOTS.find((s) => s.name === shot)?.say : FIRST;
  return (
    <div className={`op ${shot ? "is-on" : ""}`} role="region" aria-label="Opening film">
      {say && <p key={say} className="op-say">{say}</p>}
      {shot === "name" && <p className="op-name" aria-label={NAME}>{NAME.split(" ").map((word) => <span key={word}>{word}</span>)}</p>}
      <button type="button" className="op-skip" onClick={() => { remember("localStorage", "skip"); onSkip(); }}>Skip</button>
    </div>
  );
}

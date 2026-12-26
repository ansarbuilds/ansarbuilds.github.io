import { useRef, useState } from "react";
import { ArrowRight, ArrowUpRight } from "lucide-react";
import { LISTED_PROJECTS } from "../data/projectIndex";
import { NOW, PERSON, SHIPPED } from "../data/site";
import Universe from "./universe/Universe";
import { SCENES } from "./machine/scenes";
import { PALETTES } from "./universe/palettes";
import useSceneNav from "./universe/useSceneNav";

/* /work/: every listed project in one list, over the home page's film.
   Pointing at a project, or tabbing to it, opens a portal to that app's
   world and shows its screen. Older experiments, course work and studies stay
   on GitHub rather than here. */

const PICTURES = Object.fromEntries([...SHIPPED, NOW].map((item) => [item.slug, item.shot?.src]));
const SPACE = { slug: "home", bg: PALETTES.home.bg, ink: "#ffffff", glow: PALETTES.home.glow, accent: PALETTES.home.accent };

export default function ProjectWorkPage() {
  const root = useRef(null);
  const [on, setOn] = useState(null);
  const scene = SCENES.find((s) => s.slug === on) || SPACE;
  useSceneNav(root, scene);
  return (
    <section ref={root} className="pl is-work" aria-labelledby="work-title" style={{ "--pl-bg": scene.bg, "--pl-ink": scene.ink, "--pl-glow": scene.glow, "--pl-accent": scene.accent }}>
      <Universe world={on || "home"} className="is-in" />
      <div className="pl-shade" />
      {LISTED_PROJECTS.map(({ slug }) => PICTURES[slug] && <img key={slug} className={`pl-peek ${slug === on ? "is-on" : ""}`} src={PICTURES[slug]} alt="" loading="lazy" />)}
      <div className="ab-wrap">
        <h1 id="work-title" className="ab-cs-title">Work</h1>
        <p className="ab-line">Everything I've shipped or am building now, in one list.</p>
        <ol className="ab-index-list" onPointerLeave={() => setOn(null)}>
          {LISTED_PROJECTS.map((project) => (
            <li key={project.slug}>
              <a href={`/work/${project.slug}/`} onPointerEnter={(event) => { if (event.pointerType !== "touch") setOn(project.slug); }} onFocus={() => setOn(project.slug)} onBlur={() => setOn(null)}>
                <span className="ab-index-title">{project.title}</span>
                <span className="ab-index-kind">{project.kind}. {project.status.split(" · ")[0]}.</span>
                <ArrowRight size={20} aria-hidden="true" />
              </a>
            </li>
          ))}
        </ol>
        <p className="ab-fine">
          Older experiments, studies and course work are on <a href={PERSON.github} target="_blank" rel="noopener noreferrer">GitHub <ArrowUpRight size={12} aria-hidden="true" /></a>.
        </p>
      </div>
    </section>
  );
}

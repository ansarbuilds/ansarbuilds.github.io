import { useMemo, useRef } from "react";
import Universe from "./Universe";
import { PALETTES } from "./palettes";
import useSceneNav from "./useSceneNav";

/* A long page read with the film running behind it: clear at the top, then
   under a veil so the words stay easy to read. Always dark, like the home page. */
export default function Filmed({ world, children }) {
  const root = useRef(null);
  const scene = useMemo(() => ({ slug: world, ink: "#ffffff", ...PALETTES[world] }), [world]);
  useSceneNav(root, scene);
  return (
    <div className="uv is-doc" ref={root} style={{ "--scene-bg": scene.bg, "--scene-accent": scene.accent }}>
      <Universe world={world} />
      <div className="uv-doc">{children}</div>
    </div>
  );
}

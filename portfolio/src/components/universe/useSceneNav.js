import { useEffect } from "react";

/* The fixed nav borrows a landscape's colours (`{ slug, bg, ink, accent }`) while the
   element in `ref` is under it. No scene, no change. */
export default function useSceneNav(ref, scene) {
  const { slug, bg, ink, accent } = scene || {};
  useEffect(() => {
    const html = document.documentElement;
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting && slug) { html.style.setProperty("--scene-bg", bg); html.style.setProperty("--scene-ink", ink); if (accent) html.style.setProperty("--scene-accent", accent); html.dataset.scene = slug; }
      else delete html.dataset.scene;
    }, { rootMargin: "-32px 0px -90% 0px" });
    observer.observe(ref.current);
    return () => { observer.disconnect(); delete html.dataset.scene; };
  }, [ref, slug, bg, ink, accent]);
}

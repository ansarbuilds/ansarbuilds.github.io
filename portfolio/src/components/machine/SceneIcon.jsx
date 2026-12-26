// An app's icon.
export default function SceneIcon({ scene }) {
  return <img src={scene.icon} alt="" width="96" height="96" className={`is-${scene.slug}`} />;
}

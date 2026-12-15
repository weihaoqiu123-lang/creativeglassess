import { platformFronts } from "./platform-catalog";
import finishes from "./platform-finishes.json";
import type { FrontId, TempleId } from "./platform-config";

const defaultTemples: Record<FrontId, TempleId> = {
  square: "metal",
  round: "acetate",
  btc: "btc",
  doge: "doge",
  shib: "shib",
  bonk: "bonk",
};
const galleryOrder: FrontId[] = ["doge", "btc", "shib", "square", "round", "bonk"];

export function PlatformGallery() {
  return (
    <section className="studio-platform-gallery" id="collection" aria-labelledby="studio-platform-heading">
      <div className="studio-platform-gallery-head" id="modular">
        <h2 id="studio-platform-heading">The frame <em>collection.</em></h2>
        <p>Choose a frame to open it in the customizer and try a different pair of temples.</p>
      </div>
      <ul className="studio-platform-grid">
        {galleryOrder.map((id) => {
          const front = platformFronts.find((item) => item.id === id)!;
          return <li key={front.id}>
            <a href={`/?front=${front.id}&temples=${defaultTemples[front.id]}#customize`}
              aria-label={`Customize ${front.name} in ${finishes[front.id].name}`}>
              <div className="studio-platform-image">
                <img src={`/collection/editorial/${front.id}.webp`} width={1120} height={700} loading="lazy" decoding="async"
                  alt={`${front.name} in ${finishes[front.id].name}, viewed from the front and right`} />
              </div>
              <div className="studio-platform-meta">
                <div><h3>{front.name}</h3><small>{finishes[front.id].name}</small></div>
                <span aria-hidden="true">↗</span>
              </div>
            </a>
          </li>;
        })}
      </ul>
    </section>
  );
}

import type { Metadata } from "next";
import { TempleBench } from "../components/studio/temple-bench";
import { PlatformCustomizer } from "../components/studio/platform-customizer";
import { PlatformGallery } from "../components/studio/platform-gallery";
import { SwapFilm } from "../components/studio/swap-film";
import "./studio.css";

export const metadata: Metadata = {
  title: "Crypto Glasses — BTC / 200K",
  description:
    "Explore the BTC / 200K shield and try its quick-release temples in the 3D fitting bench.",
};

function GlassesMark() {
  return (
    <svg
      viewBox="0 0 72 30"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.3"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M4 9c7-2 16-2 24 0 3 1 4 4 4 7-1 7-4 11-12 11C11 27 7 24 5 18L2 10m66-1c-7-2-16-2-24 0-3 1-4 4-4 7 1 7 4 11 12 11 9 0 13-3 15-9l3-8M32 14c2-2 6-2 8 0" />
    </svg>
  );
}

export default function HomePage() {
  return (
    <div className="studio studio-home" lang="en">
      <a className="studio-skip" href="#studio-main" lang="en">
        Skip to content
      </a>
      <header className="studio-header" lang="en">
        <a
          className="studio-wordmark"
          href="/"
          aria-label="Crypto Glasses home"
        >
          <span className="studio-wordmark-glyph">
            C<span>G</span>
          </span>
          <span>
            CRYPTO
            <br />
            GLASSES
          </span>
        </a>
        <nav aria-label="Main navigation">
          <a href="#collection">Collection</a>
          <a href="#customize">Customize</a>
          <a href="#fitting-bench">Try the swap <span aria-hidden="true">↗</span></a>
        </nav>
        <a
          className="studio-header-mark"
          href="#customize"
          aria-label="Customize your glasses"
        >
          <GlassesMark />
        </a>
      </header>

      <main id="studio-main">
        <section className="studio-hero studio-hero--bench" aria-labelledby="studio-hero-heading" lang="en">
          <div className="studio-hero-grid" aria-hidden="true" />
          <div className="studio-hero-copy">
            <h1 id="studio-hero-heading">
              BTC <span>/</span>
              <br />
              <em>200K.</em>
            </h1>
            <p>A smoked shield with interchangeable temples. Try a different finish in the fitting bench.</p>
            <div className="studio-hero-actions">
              <a className="studio-film-trigger" href="#how-it-works">
                Watch the film <span aria-hidden="true">↓</span>
              </a>
            </div>
          </div>
          <div className="studio-hero-object" id="fitting-bench">
            <TempleBench />
          </div>
        </section>

        <SwapFilm />
        <PlatformGallery />
        <PlatformCustomizer contactHref={process.env.NEXT_PUBLIC_CONTACT_URL} />
      </main>

      <footer className="studio-footer">
        <div>
          <GlassesMark />
          <strong>CRYPTO GLASSES</strong>
        </div>
        <a href="#customize">Customize your pair <span aria-hidden="true">↗</span></a>
        <small>© 2026 CRYPTO GLASSES</small>
      </footer>
    </div>
  );
}

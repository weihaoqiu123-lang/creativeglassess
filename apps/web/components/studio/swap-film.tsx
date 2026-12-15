export function SwapFilm() {
  return (
    <section className="studio-mechanism" id="how-it-works" aria-labelledby="studio-film-heading">
      <div className="studio-mechanism-copy">
        <h2 id="studio-film-heading">How the <em>swap works.</em></h2>
        <p>Press the release, slide the temple out, then guide the replacement into place. See the catch and the button up close.</p>
        <a href="#fitting-bench">Try the swap <span aria-hidden="true">↑</span></a>
      </div>
      <figure className="studio-mechanism-film">
        <video controls playsInline preload="none" muted
          poster="/collection/btc-200k/mechanism.webp" width={960} height={540}
          aria-label="BTC / 200K quick-release mechanism film with English captions">
          <source src="/collection/btc-200k/product-en.mp4" type="video/mp4" />
        </video>
        <figcaption><span>BTC / 200K mechanism film</span><span>0:19</span></figcaption>
      </figure>
    </section>
  );
}

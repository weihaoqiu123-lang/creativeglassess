"use client";

import { useEffect, useRef, useState } from "react";
import type { StageState, TempleStyle, createTempleStage } from "./temple-stage";

const styles: { id: TempleStyle; name: string; finish: string }[] = [
  { id: "signature", name: "BTC Signature", finish: "Graphite and amber" },
  { id: "orange", name: "Bitcoin Orange", finish: "Blackened ₿ inlay" },
  { id: "genesis", name: "Genesis Bronze", finish: "Champagne ₿ · 21M" },
  { id: "gunmetal", name: "Gunmetal", finish: "Slim brushed metal" },
];

const initial: StageState = { status: "loading", style: "signature", attached: true, busy: false, message: "", lockCount: 0 };

export function TempleBench() {
  const mount = useRef<HTMLDivElement>(null);
  const runtime = useRef<ReturnType<typeof createTempleStage> | null>(null);
  const [view, setView] = useState(initial);

  useEffect(() => {
    const element = mount.current;
    if (!element) return;
    let closed = false;
    void import("./temple-stage").then(({ createTempleStage }) => {
      if (!closed) runtime.current = createTempleStage(element, setView);
    }).catch(() => {
      if (!closed) setView({ ...initial, status: "unavailable" });
    });
    return () => {
      closed = true;
      runtime.current?.dispose();
      runtime.current = null;
    };
  }, []);

  const ready = view.status === "ready";
  const action = view.attached ? "Detach" : "Attach";
  const locked = view.attached && !view.busy && view.lockCount > 0;

  return (
    <div className="btc-bench" lang="en" data-fit={view.attached ? "attached" : "detached"} data-state={view.status}>
      <div className="btc-bench-viewport" data-motion={view.busy ? "moving" : "idle"}>
        <div className="btc-bench-instruction" data-locked={locked ? "true" : undefined}>
          {view.status === "unavailable" ? <a href="#how-it-works">Watch the mechanism ↓</a> :
            !ready ? "Loading the fitting bench…" :
            view.attached ? locked ? "Locked · Drag to remove" : "Drag the temple outward" :
            "Choose a style or slide the temple in"}
        </div>
        {!ready && <img className="btc-bench-poster" src="/collection/btc-200k/poster.webp" width={960} height={540}
          alt="Graphite BTC / 200K sunglasses with amber honeycomb details" fetchPriority="high" />}
        <div className="btc-bench-surface" ref={mount} />
        {ready && <>
          <span className="btc-bench-guide" aria-hidden="true" />
          {locked && <span key={view.lockCount} className="btc-bench-lock" aria-hidden="true" />}
          <button className="btc-bench-handle" type="button" aria-label={`${action} the right temple`} aria-disabled={view.busy}
            onClick={() => runtime.current?.toggle()}>
            <span aria-hidden="true">→</span>
          </button>
        </>}
      </div>
      <div className="btc-bench-tray">
        <div className="btc-bench-toolbar">
          <span>Right temple</span>
          <button className="btc-bench-action" type="button" aria-label={`${action} the right temple`}
            aria-disabled={!ready || view.busy} onClick={() => runtime.current?.toggle()}>
            {action}<span aria-hidden="true">{view.attached ? "↗" : "↙"}</span>
          </button>
        </div>
        <div className="btc-bench-parts" role="group" aria-label="Right temple styles">
          {styles.map((style) => (
            <button type="button" key={style.id} aria-pressed={view.style === style.id} aria-disabled={!ready || view.busy}
              onClick={() => runtime.current?.choose(style.id)}>
              <span className={`btc-bench-swatch btc-bench-swatch--${style.id}`} aria-hidden="true" />
              <span><strong>{style.name}</strong><small>{style.finish}</small></span>
            </button>
          ))}
        </div>
      </div>
      <span className="btc-sr-only" role="status">{view.message}</span>
    </div>
  );
}

"use client";

import { useEffect, useRef, useState, type ChangeEvent } from "react";
import { PlatformScene } from "./platform-scene";
import { platformFronts, platformTemples } from "./platform-catalog";
import finishes from "./platform-finishes.json";
import {
  parsePlatformConfig, serializePlatformConfig, type FrontId,
  type PlatformConfig, type TempleId,
} from "./platform-config";

const initial: PlatformConfig = { frontId: "square", templeId: "metal" };

export function PlatformCustomizer({ contactHref }: { contactHref?: string | undefined }) {
  const [config, setConfig] = useState<PlatformConfig>(initial);
  const [logoUrl, setLogoUrl] = useState<string | null>(null);
  const [fileName, setFileName] = useState("");
  const [notice, setNotice] = useState("");
  const logoRef = useRef<string | null>(null);

  useEffect(() => {
    setConfig(parsePlatformConfig(window.location.search));
    return () => { if (logoRef.current) URL.revokeObjectURL(logoRef.current); };
  }, []);

  const front = platformFronts.find((item) => item.id === config.frontId)!;
  const temples = platformTemples.find((item) => item.id === config.templeId)!;
  const frontColor = config.frontColor || finishes[front.id].body;
  const templeDefault = temples.id === "metal" ? temples.color
    : finishes[temples.id === "acetate" ? "round" : temples.id].body;
  const templeColor = config.templeColor || templeDefault;
  const selectFront = (frontId: FrontId) => setConfig((current) => ({ ...current, frontId, frontColor: undefined }));
  const selectTemples = (templeId: TempleId) => setConfig((current) => ({ ...current, templeId, templeColor: undefined }));

  const uploadLogo = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    if (!["image/png", "image/jpeg", "image/webp"].includes(file.type) || file.size > 2_000_000) {
      setNotice("Choose a PNG, JPG or WebP image up to 2 MB.");
      event.target.value = "";
      return;
    }
    if (logoRef.current) URL.revokeObjectURL(logoRef.current);
    const url = URL.createObjectURL(file);
    logoRef.current = url;
    setLogoUrl(url);
    setFileName(file.name);
    setNotice("Your logo is previewed locally in this browser.");
  };

  const copyText = async (kind: "summary" | "link") => {
    const summary = [
      "Crypto Glasses configuration",
      `Front: ${front.name} (${frontColor})`,
      `Temples: ${temples.name} (${templeColor})`,
      fileName && `Logo: ${fileName} (send the image separately)`,
    ].filter(Boolean).join("\n");
    const value = kind === "link"
      ? `${window.location.origin}/?${serializePlatformConfig(config)}#customize`
      : summary;
    try {
      await navigator.clipboard.writeText(value);
      setNotice(kind === "link" ? "Share link copied. Logo files stay in this browser." : "Configuration copied.");
    } catch {
      setNotice("Clipboard access is unavailable. You can record your choices from this page.");
    }
  };

  return (
    <section className="studio-customize" id="customize" aria-labelledby="studio-customize-heading">
      <div className="studio-customize-heading">
        <h2 id="studio-customize-heading">Build <em>your pair.</em></h2>
        <p>Mix a frame and a pair of temples. Adjust the colors or add your own logo in the preview.</p>
      </div>
      <div className="studio-customize-layout">
        <div className="studio-customize-stage">
          <PlatformScene frontId={config.frontId} templeId={config.templeId}
            frontColor={frontColor} templeColor={templeColor}
            logoUrl={logoUrl} compact />
          <div className="studio-customize-stage-footer">
            <span>{front.name} <b>×</b> {temples.name}</span>
          </div>
        </div>
        <div className="studio-customize-steps">
          <fieldset className="studio-choice-step">
            <legend>Front frame <small>Includes matching lenses</small></legend>
            <div className="studio-choice-grid">
              {platformFronts.map((item) => (
                <button type="button" key={item.id} className="studio-choice"
                  aria-pressed={config.frontId === item.id}
                  onClick={() => selectFront(item.id)}
                  style={{ "--choice-color": finishes[item.id].body } as React.CSSProperties}>
                  <img src={`/collection/platform/parts/front-${item.id}.webp`} alt="" width={360} height={150} loading="lazy" />
                  <span>{item.name}</span><small>{item.line}</small>
                </button>
              ))}
            </div>
          </fieldset>
          <fieldset className="studio-choice-step">
            <legend>Temples <small>Choose a pair</small></legend>
            <div className="studio-choice-grid">
              {platformTemples.map((item) => (
                <button type="button" key={item.id} className="studio-choice"
                  aria-pressed={config.templeId === item.id}
                  onClick={() => selectTemples(item.id)}
                  style={{ "--choice-color": item.color } as React.CSSProperties}>
                  <img src={`/collection/platform/parts/temples-${item.id}.webp`} alt="" width={360} height={150} loading="lazy" />
                  <span>{item.name}</span><small>{item.line}</small>
                </button>
              ))}
            </div>
          </fieldset>
          <fieldset className="studio-choice-step studio-choice-step--personal">
            <legend>Finish and logo</legend>
            <div className="studio-color-row">
              <label htmlFor="cg-front-color">Frame color
                <input id="cg-front-color" type="color" value={frontColor}
                  onInput={(event) => {
                    const color = event.currentTarget.value;
                    setConfig((current) => ({ ...current, frontColor: color }));
                  }} />
              </label>
              <label htmlFor="cg-temple-color">Temple color
                <input id="cg-temple-color" type="color" value={templeColor}
                  onInput={(event) => {
                    const color = event.currentTarget.value;
                    setConfig((current) => ({ ...current, templeColor: color }));
                  }} />
              </label>
            </div>
            <label className="studio-logo-input" htmlFor="cg-logo">Add your logo <span>PNG / JPG / WebP · Up to 2 MB</span></label>
            <input id="cg-logo" type="file" accept="image/png,image/jpeg,image/webp" onChange={uploadLogo} />
            {fileName && <button type="button" className="studio-logo-clear" onClick={() => {
              if (logoRef.current) URL.revokeObjectURL(logoRef.current);
              logoRef.current = null; setLogoUrl(null); setFileName(""); setNotice("Logo removed.");
            }}>Remove {fileName} ×</button>}
          </fieldset>
          <div className="studio-combination">
            <span className="studio-section-index">Your combination</span>
            <p><strong>{front.name}</strong><span>＋</span><strong>{temples.name}</strong></p>
            <div className="studio-combination-actions">
              <button type="button" onClick={() => void copyText("summary")}>Copy configuration</button>
              <button type="button" onClick={() => void copyText("link")}>Copy share link</button>
              {contactHref && <a href={contactHref} target="_blank" rel="noreferrer">Contact us ↗</a>}
            </div>
            <p className="studio-combination-notice" role="status" aria-live="polite">{notice}</p>
          </div>
        </div>
      </div>
    </section>
  );
}

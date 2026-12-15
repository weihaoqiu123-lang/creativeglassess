"use client";

import { useRef, useState, type CSSProperties, type PointerEvent } from "react";
import type { Design } from "./designs";

export function HoloCard({ design, index }: { design: Design; index: number }) {
  const [tilt, setTilt] = useState({ x: 0, y: 0 });
  const dialogRef = useRef<HTMLDialogElement>(null);
  const pointer = (event: PointerEvent<HTMLElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width - 0.5;
    const y = (event.clientY - rect.top) / rect.height - 0.5;
    setTilt({ x: x * 10, y: -y * 8 });
  };
  const style = {
    "--card-accent": design.accent,
    "--tilt-x": `${tilt.x}deg`,
    "--tilt-y": `${tilt.y}deg`,
    "--glint-x": `${50 + tilt.x * 4}%`,
    "--glint-y": `${50 - tilt.y * 4}%`,
  } as CSSProperties;

  return (
    <li
      className="studio-product"
      style={style}
      onPointerMove={pointer}
      onPointerLeave={() => setTilt({ x: 0, y: 0 })}
      onPointerUp={() => setTilt({ x: 0, y: 0 })}
      onPointerCancel={() => setTilt({ x: 0, y: 0 })}
    >
      <div className="studio-product-plate">
        <div className="studio-product-image-wrap">
          <img
            src={design.image}
            alt={`${design.coin} ${design.name} 眼镜的多个角度`}
            loading="lazy"
            decoding="async"
            draggable={false}
          />
          <div className="studio-product-foil" aria-hidden="true" />
        </div>
        <span className="studio-product-index">0{index + 1} / 03</span>
        <span className="studio-product-status">THE COLLECTION</span>
      </div>
      <div className="studio-product-meta">
        <div>
          <span className="studio-product-coin">
            {design.coin} / {design.id}
          </span>
          <h3>{design.name}</h3>
          <p>{design.material}</p>
        </div>
        <button
          type="button"
          onClick={() => dialogRef.current?.showModal()}
          aria-label={`查看 ${design.name} 更多视角`}
        >
          ↗
        </button>
      </div>
      <dialog
        ref={dialogRef}
        className="studio-design-dialog"
        onClick={(event) => {
          if (event.target === dialogRef.current) dialogRef.current.close();
        }}
      >
        <div className="studio-dialog-inner">
          <button
            type="button"
            className="studio-dialog-close"
            onClick={() => dialogRef.current?.close()}
            aria-label="关闭款式预览"
          >
            ×
          </button>
          <span className="studio-kicker">
            {design.coin} / {design.id} · {design.type}
          </span>
          <h2>{design.name}</h2>
          <img
            src={design.image}
            alt={`${design.name} 的斜前方、正面与侧面视图`}
          />
          <p>{design.description}</p>
          <a className="studio-dialog-try" href="#modular" onClick={() => dialogRef.current?.close()}>
            探索可换装系列 ↗
          </a>
        </div>
      </dialog>
    </li>
  );
}

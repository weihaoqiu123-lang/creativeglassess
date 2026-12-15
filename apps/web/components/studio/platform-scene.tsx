"use client";

import { useEffect, useRef, useState } from "react";
import { platformFronts, platformTemples } from "./platform-catalog";
import finishes from "./platform-finishes.json";
import { ASSEMBLY_GAP_M, EJECT_MS, sampleTempleSwap } from "./assembly-motion";
import { starterLooks } from "./starter-looks";

export type PlatformFrontId = (typeof platformFronts)[number]["id"];
export type PlatformTempleId = (typeof platformTemples)[number]["id"];

type Props = {
  frontId: PlatformFrontId;
  templeId: PlatformTempleId;
  frontColor?: string | undefined;
  templeColor?: string | undefined;
  logoUrl?: string | null;
  intro?: boolean;
  compact?: boolean;
  onDemo?: () => void;
};

type Runtime = {
  setSelection: (props: Props) => Promise<void>;
  setExploded: (value: boolean) => void;
  reset: () => void;
  capture: (name: string) => void;
  dispose: () => void;
};

export function PlatformScene(props: Props) {
  const mountRef = useRef<HTMLDivElement>(null);
  const runtimeRef = useRef<Runtime | null>(null);
  const propsRef = useRef(props);
  propsRef.current = props;
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);
  const [exploded, setExploded] = useState(false);
  const [swapping, setSwapping] = useState(false);
  const [swapStatus, setSwapStatus] = useState("");
  const look = props.frontId === "square" && !props.frontColor && !props.templeColor && !props.logoUrl
    ? starterLooks.find((item) => item.id === props.templeId)
    : undefined;

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;
    let cancelled = false;
    let runtime: Runtime | null = null;

    async function boot() {
      const THREE = await import("three");
      const { GLTFLoader } = await import("three/addons/loaders/GLTFLoader.js");
      const { RoomEnvironment } = await import("three/addons/environments/RoomEnvironment.js");
      if (cancelled || !mount) return;

      let renderer: import("three").WebGLRenderer;
      try {
        renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: !!propsRef.current.compact });
      } catch {
        setFailed(true);
        return;
      }
      renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.6));
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = .86;
      renderer.domElement.className = "studio-scene-canvas";
      renderer.domElement.setAttribute("aria-hidden", "true");
      mount.appendChild(renderer.domElement);

      const scene = new THREE.Scene();
      const pmrem = new THREE.PMREMGenerator(renderer);
      const environment = pmrem.fromScene(new RoomEnvironment());
      scene.environment = environment.texture;
      scene.environmentIntensity = .42;
      const camera = new THREE.PerspectiveCamera(36, 1, .01, 10);
      const rig = new THREE.Group();
      rig.scale.setScalar(propsRef.current.compact ? 1.5 : 1.18);
      const templeRig = new THREE.Group();
      rig.add(templeRig);
      scene.add(rig);
      const key = new THREE.DirectionalLight(0xffe4bd, 1.1);
      key.position.set(-.18, .22, .28);
      scene.add(key);
      const fill = new THREE.DirectionalLight(0x91bed0, .48);
      fill.position.set(.22, -.02, -.15);
      scene.add(fill);
      const rim = new THREE.DirectionalLight(0xffffff, .6);
      rim.position.set(.04, .12, -.22);
      scene.add(rim, new THREE.AmbientLight(0xffffff, .2));

      const loader = new GLTFLoader();
      const cache = new Map<string, Promise<import("three").Group>>();
      const load = (path: string) => {
        if (!cache.has(path)) cache.set(path, loader.loadAsync(path).then((result) => result.scene).catch((error) => {
          cache.delete(path);
          throw error;
        }));
        return cache.get(path)!;
      };
      let currentFront: import("three").Group | null = null;
      let currentTemples: import("three").Group | null = null;
      let currentFrontId: PlatformFrontId | null = null;
      let currentTempleId: PlatformTempleId | null = null;
      const logoGroup = new THREE.Group();
      templeRig.add(logoGroup);
      let logoTexture: import("three").Texture | null = null;
      let generation = 0;
      const disposeMaterials = (root: import("three").Object3D | null) => {
        root?.traverse((node) => {
          if (node instanceof THREE.Mesh) {
            const materials = Array.isArray(node.material) ? node.material : [node.material];
            materials.forEach((material) => material.dispose());
          }
        });
      };
      const makeMaterial = (name: string, main: string, accent: string, lensHex: string, lensAlpha: number, silverTemples: boolean) => {
        const isLens = name.includes("lens_blank");
        const isMetal = name.includes("pin") || name.includes("flat_tongue") || name.includes("spring_bump") || name.includes("metal_core") ||
          (silverTemples && (name.includes("temple_body") || name.includes("female_socket")));
        const isSpring = name.includes("spring_blade");
        const isTip = name.includes("soft_tip");
        const isAccent = name.includes("inlay") || name.includes("nose_contact") || name.includes("soft_tip") || name.includes("coin_cameo") || name.includes("impact_stripe") || name.includes("tail_line") || name.includes("lower_line");
        if (isLens) {
          return new THREE.MeshPhysicalMaterial({
            color: lensHex, transparent: true, opacity: lensAlpha,
            metalness: 0, roughness: .08,
            clearcoat: .28, clearcoatRoughness: .08,
            depthWrite: false, side: THREE.DoubleSide,
          });
        }
        return new THREE.MeshPhysicalMaterial({
          color: isTip ? 0x252b2d : isMetal ? (silverTemples ? main : 0xaeb7b6) : isSpring ? 0x353a39 : isAccent ? accent : main,
          metalness: isTip ? 0 : isMetal ? .86 : isSpring ? .7 : isAccent ? .14 : .02,
          roughness: isTip ? .68 : isMetal ? .3 : .33,
          clearcoat: isTip ? .04 : .12,
          clearcoatRoughness: .16,
          side: THREE.DoubleSide,
        });
      };
      const styleModel = (model: import("three").Group, main: string, accent: string, lensHex = "#dce8e5", lensAlpha = .15, silverTemples = false) => {
        // build123d's glTF root is Z-up corrected by +90° for our XY front.
        model.rotation.x = Math.PI / 2;
        model.traverse((node) => {
          if (!(node instanceof THREE.Mesh)) return;
          if (node.name.includes("lens_edge_mark") || node.name.includes("metal_core")) node.visible = false;
          node.material = makeMaterial(node.name, main, accent, lensHex, lensAlpha, silverTemples);
        });
      };
      const clearLogo = () => {
        for (const child of [...logoGroup.children]) {
          logoGroup.remove(child);
          if (child instanceof THREE.Mesh) {
            child.geometry.dispose();
            (child.material as import("three").Material).dispose();
          }
        }
        logoTexture?.dispose();
        logoTexture = null;
      };
      const updateLogo = async (url: string | null | undefined, token: number) => {
        if (!url || !currentTemples) return;
        try {
          const texture = await new THREE.TextureLoader().loadAsync(url);
          if (token !== generation || !currentTemples) { texture.dispose(); return; }
          texture.colorSpace = THREE.SRGBColorSpace;
          logoTexture = texture;
          for (const side of [-1, 1]) {
            const plate = new THREE.Mesh(
              new THREE.PlaneGeometry(.009, .0056),
              new THREE.MeshBasicMaterial({ map: texture, transparent: true, depthWrite: false, side: THREE.DoubleSide }),
            );
            plate.name = `${side < 0 ? "left" : "right"}_custom_logo`;
            plate.position.set(side * .0759, .0035, -.054);
            plate.rotation.y = side * Math.PI / 2;
            logoGroup.add(plate);
          }
        } catch {
          // A rejected image never blocks model interaction.
        }
      };

      const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
      const homeYaw = () => mount.clientWidth < 600 ? -.36 : -.48;
      const assemblyYaw = () => mount.clientWidth < 600 ? -.57 : -.78;
      let targetExplode = 0;
      let explode = 0;
      let targetYaw = homeYaw();
      let yaw = targetYaw;
      let targetPitch = -.28;
      let pitch = targetPitch;
      let isVisible = true;
      let introStart: number | null = null;
      type PendingSwap = {
        startedAt: number;
        front: import("three").Group;
        temples: import("three").Group;
        selection: Props;
        token: number;
        installed: boolean;
      };
      let pendingSwap: PendingSwap | null = null;
      const observer = new IntersectionObserver((entries) => {
        isVisible = entries[0]?.isIntersecting ?? true;
      });
      observer.observe(mount);

      const install = (
        front: import("three").Group,
        temples: import("three").Group,
        selection: Props,
        token: number,
      ) => {
        if (currentFront) { rig.remove(currentFront); disposeMaterials(currentFront); }
        if (currentTemples) { templeRig.remove(currentTemples); disposeMaterials(currentTemples); }
        clearLogo();
        currentFront = front;
        currentTemples = temples;
        currentFrontId = selection.frontId;
        currentTempleId = selection.templeId;
        rig.add(front);
        templeRig.add(temples);
        setFailed(false);
        setReady(true);
        void updateLogo(selection.logoUrl, token);
      };

      const finishPendingSwap = () => {
        if (!pendingSwap) return;
        if (!pendingSwap.installed) {
          install(pendingSwap.front, pendingSwap.temples, pendingSwap.selection, pendingSwap.token);
        }
        templeRig.position.z = 0;
        pendingSwap = null;
        setSwapping(false);
        setSwapStatus("");
      };

      const setSelection = async (next: Props) => {
        const token = ++generation;
        const frontInfo = platformFronts.find((item) => item.id === next.frontId)!;
        const templeInfo = platformTemples.find((item) => item.id === next.templeId)!;
        try {
          const [frontBase, templeBase] = await Promise.all([
            load(frontInfo.model), load(templeInfo.model),
          ]);
          if (cancelled || token !== generation) return;
          const newFront = frontBase.clone(true);
          const newTemples = templeBase.clone(true);
          const frontFinish = finishes[next.frontId];
          const templeFinish = next.templeId === "metal" ? templeInfo
            : finishes[next.templeId === "acetate" ? "round" : next.templeId];
          styleModel(newFront, next.frontColor || frontFinish.body, frontFinish.accent, frontFinish.lens, frontFinish.opacity);
          styleModel(newTemples, next.templeColor || templeInfo.color, templeFinish.accent, "#dce8e5", .15, next.templeId === "metal");
          const firstLoad = currentFront === null;
          finishPendingSwap();
          const modulesChanged = currentFrontId !== next.frontId || currentTempleId !== next.templeId;
          introStart = null;
          if (firstLoad || reducedMotion || !modulesChanged) {
            install(newFront, newTemples, next, token);
            templeRig.position.z = targetExplode ? -ASSEMBLY_GAP_M : 0;
            if (firstLoad && next.intro && !reducedMotion) {
              introStart = performance.now();
              templeRig.position.z = -ASSEMBLY_GAP_M;
              targetYaw = assemblyYaw();
              setSwapStatus("Attaching temples");
            }
            return;
          }
          targetExplode = 0;
          setExploded(false);
          targetYaw = assemblyYaw();
          pendingSwap = {
            startedAt: performance.now(), front: newFront, temples: newTemples,
            selection: next, token, installed: false,
          };
          setSwapping(true);
          setSwapStatus("Detaching temples");
        } catch {
          if (token === generation && !cancelled) setFailed(true);
        }
      };

      const canvas = renderer.domElement;
      const contextLost = (event: Event) => {
        event.preventDefault();
        setFailed(true);
      };
      const contextRestored = () => {
        if (currentFront && currentTemples) setFailed(false);
      };
      canvas.addEventListener("webglcontextlost", contextLost);
      canvas.addEventListener("webglcontextrestored", contextRestored);
      let last: { x: number; y: number } | null = null;
      const pointerDown = (event: PointerEvent) => {
        last = { x: event.clientX, y: event.clientY };
        canvas.setPointerCapture(event.pointerId);
      };
      const pointerMove = (event: PointerEvent) => {
        if (!last) return;
        targetYaw += (event.clientX - last.x) * .008;
        targetPitch = THREE.MathUtils.clamp(targetPitch + (event.clientY - last.y) * .004, -.48, .48);
        last = { x: event.clientX, y: event.clientY };
      };
      const pointerUp = () => { last = null; };
      canvas.addEventListener("pointerdown", pointerDown);
      canvas.addEventListener("pointermove", pointerMove);
      canvas.addEventListener("pointerup", pointerUp);
      canvas.addEventListener("pointercancel", pointerUp);
      const keyDown = (event: KeyboardEvent) => {
        if (!["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key)) return;
        event.preventDefault();
        if (event.key === "ArrowLeft") targetYaw -= .16;
        if (event.key === "ArrowRight") targetYaw += .16;
        if (event.key === "ArrowUp") targetPitch = Math.max(-.48, targetPitch - .12);
        if (event.key === "ArrowDown") targetPitch = Math.min(.48, targetPitch + .12);
      };
      mount.addEventListener("keydown", keyDown);

      let baseDistance = .31;
      const resize = new ResizeObserver(() => {
        if (!mount) return;
        const width = mount.clientWidth;
        const height = mount.clientHeight;
        if (!width || !height) return;
        renderer.setSize(width, height, false);
        camera.aspect = width / height;
        camera.fov = width < 600 ? 44 : 36;
        const aspect = width / height;
        const narrowStageZoom = aspect < .7 ? .9 / aspect : 1;
        rig.scale.setScalar(propsRef.current.compact ? (width >= 600 ? 1.5 : 1.4) : 1.18);
        baseDistance = width < 600
          ? (propsRef.current.compact ? .33 : .36) * narrowStageZoom
          : (propsRef.current.compact ? .34 : .36);
        const targetX = propsRef.current.compact ? .024 : .052;
        camera.position.set(targetX + .025, .022, baseDistance);
        camera.lookAt(targetX, -.004, -.041);
        camera.updateProjectionMatrix();
        targetYaw = homeYaw();
      });
      resize.observe(mount);

      let frame = 0;
      const tick = () => {
        frame = requestAnimationFrame(tick);
        if (!isVisible || document.hidden) return;
        const speed = reducedMotion ? 1 : .09;
        explode = THREE.MathUtils.lerp(explode, targetExplode, speed);
        yaw = THREE.MathUtils.lerp(yaw, targetYaw, speed);
        pitch = THREE.MathUtils.lerp(pitch, targetPitch, speed);
        if (pendingSwap) {
          const sample = sampleTempleSwap(performance.now() - pendingSwap.startedAt);
          if (sample.showIncoming && !pendingSwap.installed) {
            install(pendingSwap.front, pendingSwap.temples, pendingSwap.selection, pendingSwap.token);
            pendingSwap.installed = true;
            setSwapStatus("Attaching temples");
          }
          templeRig.position.z = pendingSwap.installed ? sample.incomingZ : sample.outgoingZ;
          if (sample.phase === "complete") {
            pendingSwap = null;
            templeRig.position.z = 0;
            targetYaw = homeYaw();
            setSwapping(false);
            setSwapStatus("");
          }
        } else if (introStart !== null) {
          const sample = sampleTempleSwap(EJECT_MS + performance.now() - introStart);
          templeRig.position.z = sample.incomingZ;
          if (sample.phase === "complete") {
            introStart = null;
            targetYaw = homeYaw();
            setSwapStatus("");
          }
        } else {
          templeRig.position.z = THREE.MathUtils.lerp(
            templeRig.position.z, -ASSEMBLY_GAP_M * explode, speed,
          );
        }
        rig.rotation.set(pitch, yaw, 0);
        camera.position.z = baseDistance + .10 * Math.min(Math.abs(yaw), 1.5)
          + .045 * (pendingSwap || introStart !== null ? 1 : explode);
        const assemblyProgress = Math.min(1, Math.abs(templeRig.position.z) / ASSEMBLY_GAP_M);
        const narrow = mount.clientWidth < 600;
        const focusX = (narrow ? .025 : propsRef.current.compact ? .024 : .052)
          + (narrow ? .02 : propsRef.current.compact ? .032 : .05) * assemblyProgress;
        camera.position.x = focusX + .025;
        camera.lookAt(focusX, -.004, -.041);
        renderer.render(scene, camera);
      };
      tick();

      runtime = {
        setSelection,
        setExploded(value) {
          finishPendingSwap();
          introStart = null;
          targetExplode = value ? 1 : 0;
          targetYaw = value ? assemblyYaw() : homeYaw();
        },
        reset() { targetYaw = homeYaw(); targetPitch = -.28; },
        capture(name) {
          renderer.render(scene, camera);
          renderer.domElement.toBlob((blob) => {
            if (!blob) return;
            const url = URL.createObjectURL(blob);
            const link = document.createElement("a");
            link.href = url;
            link.download = `${name}.png`;
            link.click();
            window.setTimeout(() => URL.revokeObjectURL(url), 1_000);
          }, "image/png");
        },
        dispose() {
          ++generation;
          if (pendingSwap && !pendingSwap.installed) {
            disposeMaterials(pendingSwap.front);
            disposeMaterials(pendingSwap.temples);
          }
          cancelAnimationFrame(frame);
          resize.disconnect();
          observer.disconnect();
          canvas.removeEventListener("pointerdown", pointerDown);
          canvas.removeEventListener("pointermove", pointerMove);
          canvas.removeEventListener("pointerup", pointerUp);
          canvas.removeEventListener("pointercancel", pointerUp);
          canvas.removeEventListener("webglcontextlost", contextLost);
          canvas.removeEventListener("webglcontextrestored", contextRestored);
          mount.removeEventListener("keydown", keyDown);
          disposeMaterials(currentFront);
          disposeMaterials(currentTemples);
          clearLogo();
          cache.forEach((promise) => void promise.then((model) => model.traverse((node) => {
            if (node instanceof THREE.Mesh) {
              node.geometry.dispose();
              const original = Array.isArray(node.material) ? node.material : [node.material];
              original.forEach((material) => material.dispose());
            }
          })).catch(() => {}));
          renderer.dispose();
          environment.dispose();
          pmrem.dispose();
          canvas.remove();
        },
      };
      runtimeRef.current = runtime;
      await setSelection(propsRef.current);
    }
    boot().catch(() => setFailed(true));
    return () => { cancelled = true; runtime?.dispose(); runtimeRef.current = null; };
  }, []);

  useEffect(() => {
    if (runtimeRef.current) void runtimeRef.current.setSelection(props);
  }, [props.frontId, props.templeId, props.frontColor, props.templeColor, props.logoUrl]);

  return (
    <div className={`studio-scene-wrap ${props.compact ? "studio-scene-wrap--compact" : ""}`}>
      <div className="studio-scene-orbit" aria-hidden="true" />
      <div className="studio-scene-label">
        {props.frontId.toUpperCase()} / {props.templeId.toUpperCase()} <span>FRAME + TEMPLES</span>
      </div>
      <p className="studio-scene-swap-status" role="status" aria-live="polite">{swapStatus}</p>
      {(!ready || failed) && (look
        ? <img className="studio-model-poster" src={look.image} alt={failed ? look.detail : ""} />
        : <div className="studio-platform-poster" aria-hidden="true"><span>CG</span></div>)}
      <div ref={mountRef} className="studio-scene-mount" role="group" tabIndex={failed ? -1 : 0}
        aria-hidden={failed || undefined}
        aria-label={`3D preview of the ${props.frontId.toUpperCase()} frame with ${props.templeId.toUpperCase()} temples. Drag or use the arrow keys to rotate.`} />
      {failed && <p className="studio-scene-fallback">3D preview is unavailable. You can still choose your styles and colors.</p>}
      <div className="studio-scene-controls">
        <button type="button" disabled={!ready || failed || swapping} aria-pressed={exploded}
          onClick={() => { setExploded(!exploded); runtimeRef.current?.setExploded(!exploded); }}>
          <span className="studio-control-glyph" aria-hidden="true">{exploded ? "↘" : "↗"}</span>
          {exploded ? "Attach temples" : "Detach temples"}
        </button>
        <button type="button" disabled={!ready || failed} onClick={() => runtimeRef.current?.reset()}>Reset view</button>
        {props.onDemo && <button type="button" disabled={!ready || failed || swapping || !!swapStatus}
          onClick={props.onDemo}>Change temples</button>}
        {props.compact && <button type="button" disabled={!ready || failed}
          onClick={() => runtimeRef.current?.capture(`cg-${props.frontId}-${props.templeId}`)}>Save view</button>}
        <span className="studio-drag-hint">Drag to rotate</span>
      </div>
    </div>
  );
}

export function PlatformHero() {
  const [templeId, setTempleId] = useState<"metal" | "btc">("metal");
  return <PlatformScene frontId="square" templeId={templeId} intro
    onDemo={() => setTempleId((current) => current === "metal" ? "btc" : "metal")} />;
}

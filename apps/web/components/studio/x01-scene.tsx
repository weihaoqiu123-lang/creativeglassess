"use client";

import { useEffect, useRef, useState } from "react";

type SceneState = {
  separate: (value: boolean) => void;
  reset: () => void;
};

export function X01Scene() {
  const mountRef = useRef<HTMLDivElement>(null);
  const sceneRef = useRef<SceneState | null>(null);
  const [separated, setSeparated] = useState(false);
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;
    let disposed = false;
    let frame = 0;
    let renderer: import("three").WebGLRenderer | undefined;
    let resize: ResizeObserver | undefined;
    let visibility: IntersectionObserver | undefined;
    let cleanupPointer = () => {};

    async function boot() {
      const THREE = await import("three");
      const { GLTFLoader } = await import("three/addons/loaders/GLTFLoader.js");
      if (disposed || !mount) return;
      try {
        renderer = new THREE.WebGLRenderer({
          alpha: true,
          antialias: true,
          powerPreference: "high-performance",
        });
      } catch {
        setFailed(true);
        return;
      }
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.7));
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.7;
      renderer.domElement.className = "studio-scene-canvas";
      renderer.domElement.setAttribute("aria-hidden", "true");
      mount.appendChild(renderer.domElement);

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(34, 1, 0.01, 10);
      const key = new THREE.DirectionalLight(0xffe8c6, 4.1);
      key.position.set(-0.18, 0.24, 0.25);
      scene.add(key);
      const fill = new THREE.DirectionalLight(0x9dcce9, 3.2);
      fill.position.set(0.2, 0.04, -0.16);
      scene.add(fill);
      const frontLight = new THREE.DirectionalLight(0xffffff, 2.8);
      frontLight.position.set(0.1, 0.12, 0.28);
      scene.add(frontLight);
      scene.add(new THREE.AmbientLight(0xffffff, 1.25));

      const rig = new THREE.Group();
      scene.add(rig);
      const loader = new GLTFLoader();
      let model: import("three").Group;
      try {
        const loaded = await loader.loadAsync("/models/x01-btc-concept.glb");
        if (disposed) return;
        model = loaded.scene;
      } catch {
        setFailed(true);
        return;
      }
      // build123d exports Z-up CAD into Y-up glTF via a -90° root transform.
      // Cancel that transform so the eyewear's XY front faces the camera.
      model.rotation.x = Math.PI / 2;
      rig.add(model);

      // Restrained external-facing motif; the CAD lens itself stays unmarked.
      // This is a visualization of the supplier sample placement, not proof of optical performance.
      const artwork = document.createElement("canvas");
      artwork.width = 1024;
      artwork.height = 360;
      const brush = artwork.getContext("2d");
      if (brush) {
        for (const side of [-1, 1]) {
          for (let row = 0; row < 3; row++) {
            for (let col = 0; col < 7; col++) {
              const xMm = side < 0 ? -62 + col * 4.7 : 33 + col * 4.7;
              const yMm = 8 + row * 4.3;
              const x = ((xMm + 74) / 148) * artwork.width;
              const y = ((26 - yMm) / 52) * artwork.height;
              const edge = side < 0 ? 1 - col / 7 : col / 7;
              brush.strokeStyle = `rgba(195,147,78,${0.12 + edge * 0.17})`;
              brush.lineWidth = 1.1;
              brush.beginPath();
              for (let corner = 0; corner < 6; corner++) {
                const angle = (Math.PI / 3) * corner;
                const px = x + Math.cos(angle) * 12;
                const py = y + Math.sin(angle) * 12;
                if (corner === 0) brush.moveTo(px, py);
                else brush.lineTo(px, py);
              }
              brush.closePath();
              brush.stroke();
            }
          }
        }
      }
      const motifTexture = new THREE.CanvasTexture(artwork);
      motifTexture.colorSpace = THREE.SRGBColorSpace;
      const motifGeometry = new THREE.PlaneGeometry(0.148, 0.052, 42, 1);
      const motifVertices = motifGeometry.getAttribute(
        "position",
      ) as import("three").BufferAttribute;
      for (let vertex = 0; vertex < motifVertices.count; vertex++) {
        const x = motifVertices.getX(vertex);
        motifVertices.setZ(
          vertex,
          -0.162 + Math.sqrt(0.164 * 0.164 - x * x) + 0.004,
        );
      }
      motifGeometry.computeVertexNormals();
      const motif = new THREE.Mesh(
        motifGeometry,
        new THREE.MeshBasicMaterial({
          map: motifTexture,
          transparent: true,
          depthWrite: false,
          side: THREE.DoubleSide,
        }),
      );
      motif.name = "lens_motif_visualization";
      model.children[0]?.add(motif);

      const motions: Array<{
        object: import("three").Object3D;
        home: import("three").Vector3;
        delta: import("three").Vector3;
      }> = [];
      model.traverse((object) => {
        if (!(object instanceof THREE.Mesh)) return;
        const material = new THREE.MeshPhysicalMaterial({
          color: object.name.includes("lens")
            ? 0x132026
            : object.name.includes("hinge") || object.name.includes("inlay")
              ? 0xb99359
              : object.name.includes("pad") || object.name.includes("tip")
                ? 0x171b1d
                : 0x293034,
          metalness:
            object.name.includes("hinge") || object.name.includes("inlay")
              ? 0.82
              : 0.12,
          roughness: object.name.includes("lens")
            ? 0.24
            : object.name.includes("hinge") || object.name.includes("inlay")
              ? 0.27
              : 0.32,
          clearcoat: object.name.includes("lens") ? 1 : 0.52,
          clearcoatRoughness: 0.19,
          transparent: object.name.includes("lens"),
          opacity: object.name.includes("lens") ? 0.8 : 1,
          side: THREE.DoubleSide,
        });
        if (object.name === "lens_motif_visualization") return;
        object.material = material;
        const name = object.name;
        let delta = new THREE.Vector3();
        if (name === "shield_lens") delta = new THREE.Vector3(0, 0.004, 0.038);
        else if (name === "front_shell")
          delta = new THREE.Vector3(0, 0.006, 0.009);
        else if (name.includes("hinge_pin"))
          delta = new THREE.Vector3(0, 0.028, 0);
        else if (name.includes("hinge"))
          delta = new THREE.Vector3(
            name.startsWith("left") ? -0.021 : 0.021,
            0,
            -0.01,
          );
        else if (name.includes("brow_inlay"))
          delta = new THREE.Vector3(
            name.startsWith("left") ? -0.012 : 0.012,
            0.012,
            0.008,
          );
        else if (name.includes("nose_pad"))
          delta = new THREE.Vector3(
            name.startsWith("left") ? -0.009 : 0.009,
            -0.01,
            0.012,
          );
        else if (name.includes("temple") || name.includes("tip"))
          delta = new THREE.Vector3(
            name.startsWith("left") ? -0.035 : 0.035,
            0,
            -0.02,
          );
        motions.push({ object, home: object.position.clone(), delta });
      });

      let targetExplode = 0;
      let explode = 0;
      let yaw = -0.28;
      let targetYaw = yaw;
      let pitch = 0;
      let targetPitch = pitch;
      const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)",
      ).matches;
      let isVisible = true;
      visibility = new IntersectionObserver(
        (entries) => {
          isVisible = entries[0]?.isIntersecting ?? true;
        },
        { threshold: 0.01 },
      );
      visibility.observe(mount);
      sceneRef.current = {
        separate(value) {
          targetExplode = value ? 1 : 0;
        },
        reset() {
          targetYaw = -0.28;
          targetPitch = 0;
        },
      };

      const canvas = renderer.domElement;
      let drag: { x: number; y: number } | null = null;
      const onDown = (event: PointerEvent) => {
        drag = { x: event.clientX, y: event.clientY };
        canvas.setPointerCapture(event.pointerId);
      };
      const onMove = (event: PointerEvent) => {
        if (!drag) return;
        targetYaw += (event.clientX - drag.x) * 0.008;
        targetPitch = THREE.MathUtils.clamp(
          targetPitch + (event.clientY - drag.y) * 0.005,
          -0.5,
          0.5,
        );
        drag = { x: event.clientX, y: event.clientY };
      };
      const onUp = () => {
        drag = null;
      };
      canvas.addEventListener("pointerdown", onDown);
      canvas.addEventListener("pointermove", onMove);
      canvas.addEventListener("pointerup", onUp);
      canvas.addEventListener("pointercancel", onUp);
      cleanupPointer = () => {
        canvas.removeEventListener("pointerdown", onDown);
        canvas.removeEventListener("pointermove", onMove);
        canvas.removeEventListener("pointerup", onUp);
        canvas.removeEventListener("pointercancel", onUp);
      };

      const size = () => {
        const width = mount.clientWidth;
        const height = mount.clientHeight;
        if (!width || !height || !renderer) return;
        renderer.setSize(width, height, false);
        camera.aspect = width / height;
        camera.fov = width < 650 ? 40 : 34;
        camera.position.set(
          width < 650 ? 0.008 : 0.026,
          width < 650 ? 0.01 : 0.019,
          width < 650 ? 0.29 : 0.31,
        );
        camera.lookAt(0, 0, -0.04);
        camera.updateProjectionMatrix();
      };
      resize = new ResizeObserver(size);
      resize.observe(mount);
      size();
      setReady(true);

      const tick = () => {
        frame = requestAnimationFrame(tick);
        if (!isVisible || document.hidden) return;
        const speed = reducedMotion ? 1 : 0.09;
        explode = THREE.MathUtils.lerp(explode, targetExplode, speed);
        yaw = THREE.MathUtils.lerp(yaw, targetYaw, speed);
        pitch = THREE.MathUtils.lerp(pitch, targetPitch, speed);
        rig.rotation.set(pitch, yaw, 0);
        for (const part of motions)
          part.object.position
            .copy(part.home)
            .addScaledVector(part.delta, explode);
        renderer?.render(scene, camera);
      };
      tick();
    }
    boot().catch(() => setFailed(true));
    return () => {
      disposed = true;
      cancelAnimationFrame(frame);
      cleanupPointer();
      resize?.disconnect();
      visibility?.disconnect();
      sceneRef.current = null;
      renderer?.dispose();
      renderer?.domElement.remove();
    };
  }, []);

  return (
    <div className="studio-scene-wrap">
      <div className="studio-scene-label studio-scene-label--top">
        X-01 / BTC SHIELD <span>DESIGN STUDY · 01</span>
      </div>
      <div className="studio-scene-orbit" aria-hidden="true" />
      {!ready && (
        <img
          className="studio-scene-poster"
          src="/collection/x01-btc-v2.png"
          alt=""
        />
      )}
      <div
        ref={mountRef}
        className="studio-scene-mount"
        aria-label="Interactive X-01 eyewear model"
      />
      {failed && (
        <p className="studio-scene-fallback">
          3D 预览暂不可用。可在下方查看 X-01 三视图。
        </p>
      )}
      <div className="studio-scene-axis" aria-hidden="true">
        <span>FRAME / 148 MM</span>
        <span>HINGE / 02</span>
        <span>LENS / R164</span>
      </div>
      <div className="studio-scene-controls">
        <button
          type="button"
          onClick={() => {
            setSeparated((previous) => {
              sceneRef.current?.separate(!previous);
              return !previous;
            });
          }}
          aria-pressed={separated}
          disabled={!ready}
        >
          <span className="studio-control-glyph" aria-hidden="true">
            {separated ? "↘" : "↗"}
          </span>
          {separated ? "组合眼镜" : "拆解眼镜"}
        </button>
        <button
          type="button"
          onClick={() => sceneRef.current?.reset()}
          disabled={!ready}
        >
          重置视角
        </button>
        <span className="studio-drag-hint">拖动 · 旋转查看</span>
      </div>
    </div>
  );
}

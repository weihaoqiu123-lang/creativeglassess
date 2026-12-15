"use client";

import { useEffect, useRef, useState } from "react";

export function CadPreview({ src, name }: { src: string; name: string }) {
  const mountRef = useRef<HTMLDivElement>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "error">(
    "loading",
  );

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;
    let disposed = false;
    let animation = 0;
    let observer: ResizeObserver | undefined;
    let disposeScene = () => {};

    async function load() {
      const THREE = await import("three");
      const { GLTFLoader } = await import("three/addons/loaders/GLTFLoader.js");
      const { RoomEnvironment } =
        await import("three/addons/environments/RoomEnvironment.js");
      if (disposed || !mount) return;
      const renderer = new THREE.WebGLRenderer({
        antialias: true,
        alpha: true,
      });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.7));
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.08;
      renderer.domElement.setAttribute("aria-hidden", "true");
      mount.appendChild(renderer.domElement);
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(34, 1, 0.01, 10);
      camera.position.set(0.11, 0.06, 0.29);
      camera.lookAt(0, 0, 0);
      const environmentGenerator = new THREE.PMREMGenerator(renderer);
      const environment = environmentGenerator.fromScene(new RoomEnvironment());
      scene.environment = environment.texture;
      scene.add(new THREE.HemisphereLight(0xffffff, 0x9c9384, 1.25));
      const key = new THREE.DirectionalLight(0xffffff, 2.3);
      key.position.set(-0.2, 0.3, 0.4);
      scene.add(key);
      const rim = new THREE.DirectionalLight(0xffc57d, 1.15);
      rim.position.set(0.2, 0.05, -0.25);
      scene.add(rim);

      try {
        const gltf = await new GLTFLoader().loadAsync(src);
        if (disposed) {
          environment.dispose();
          environmentGenerator.dispose();
          renderer.dispose();
          renderer.domElement.remove();
          return;
        }
        const rig = new THREE.Group();
        scene.add(rig);
        const model = gltf.scene;
        model.rotation.x = Math.PI / 2;
        rig.add(model);
        const box = new THREE.Box3().setFromObject(model);
        model.position.sub(box.getCenter(new THREE.Vector3()));
        model.traverse((object) => {
          if (!(object instanceof THREE.Mesh)) return;
          const source =
            object.material as import("three").MeshStandardMaterial;
          const clear = /clear_lens/.test(object.name);
          const sun = /sun_lens|shield_lens/.test(object.name);
          const metal = /hinge|inlay|core|brow_block|temple_block/.test(
            object.name,
          );
          object.material = new THREE.MeshPhysicalMaterial({
            color: source.color ?? new THREE.Color("#252525"),
            metalness: metal ? 0.65 : 0.06,
            roughness: metal ? 0.25 : 0.27,
            clearcoat: 0.7,
            clearcoatRoughness: 0.19,
            envMapIntensity: 0.75,
            transparent: clear || sun,
            opacity: clear ? 0.3 : sun ? 0.84 : 1,
            side: THREE.DoubleSide,
          });
        });
        let yaw = -0.42;
        let targetYaw = yaw;
        let pitch = 0.04;
        let targetPitch = pitch;
        let last: { x: number; y: number } | null = null;
        const canvas = renderer.domElement;
        const down = (event: PointerEvent) => {
          last = { x: event.clientX, y: event.clientY };
          canvas.setPointerCapture(event.pointerId);
        };
        const move = (event: PointerEvent) => {
          if (!last) return;
          targetYaw += (event.clientX - last.x) * 0.009;
          targetPitch = THREE.MathUtils.clamp(
            targetPitch + (event.clientY - last.y) * 0.005,
            -0.5,
            0.5,
          );
          last = { x: event.clientX, y: event.clientY };
        };
        const up = () => {
          last = null;
        };
        canvas.addEventListener("pointerdown", down);
        canvas.addEventListener("pointermove", move);
        canvas.addEventListener("pointerup", up);
        canvas.addEventListener("pointercancel", up);
        observer = new ResizeObserver(() => {
          const width = mount.clientWidth;
          const height = mount.clientHeight;
          if (!width || !height) return;
          renderer.setSize(width, height, false);
          camera.aspect = width / height;
          // Keep the full open frame visible in narrow portrait viewports.
          // A fixed camera distance cropped the temples on phones.
          const distance = Math.max(0.29, 0.46 / Math.max(camera.aspect, 0.32));
          camera.position.set(
            distance * 0.27,
            0.06,
            distance,
          );
          camera.lookAt(0, 0, 0);
          camera.updateProjectionMatrix();
        });
        observer.observe(mount);
        setStatus("ready");
        const tick = () => {
          animation = requestAnimationFrame(tick);
          yaw = THREE.MathUtils.lerp(yaw, targetYaw, 0.1);
          pitch = THREE.MathUtils.lerp(pitch, targetPitch, 0.1);
          rig.rotation.set(pitch, yaw, 0);
          renderer.render(scene, camera);
        };
        tick();
        disposeScene = () => {
          canvas.removeEventListener("pointerdown", down);
          canvas.removeEventListener("pointermove", move);
          canvas.removeEventListener("pointerup", up);
          canvas.removeEventListener("pointercancel", up);
          model.traverse((object) => {
            if (!(object instanceof THREE.Mesh)) return;
            object.geometry.dispose();
            (object.material as import("three").Material).dispose();
          });
          environment.dispose();
          environmentGenerator.dispose();
          renderer.dispose();
          canvas.remove();
        };
      } catch {
        environment.dispose();
        environmentGenerator.dispose();
        renderer.dispose();
        renderer.domElement.remove();
        if (!disposed) setStatus("error");
      }
    }
    load().catch(() => {
      if (!disposed) setStatus("error");
    });
    return () => {
      disposed = true;
      cancelAnimationFrame(animation);
      observer?.disconnect();
      disposeScene();
    };
  }, [src]);

  return (
    <div
      className="studio-cad-preview"
      ref={mountRef}
      aria-label={`${name} 可拖动 CAD 预览`}
    >
      {status === "loading" && <span>正在加载 CAD 模型…</span>}
      {status === "error" && (
        <span>3D 暂不可用；请下载 GLB 或查看三视图。</span>
      )}
      {status === "ready" && (
        <span className="studio-cad-hint">拖动旋转 · 参数化概念模型</span>
      )}
    </div>
  );
}

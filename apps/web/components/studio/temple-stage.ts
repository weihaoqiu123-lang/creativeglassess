import * as THREE from "three";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

export type TempleStyle = "signature" | "orange" | "genesis" | "gunmetal";
export type StageState = {
  status: "loading" | "ready" | "unavailable";
  style: TempleStyle;
  attached: boolean;
  busy: boolean;
  message: string;
  lockCount: number;
};

const assetPath = "/models/btc-200k/";
const openGap = .029;
const catchGap = openGap * .28;
const seatGap = .0016;
const offstageGap = .19;
const guidePoint = new THREE.Vector3(.073, .020, -.032);

type Grab = {
  id: number;
  x: number;
  y: number;
  axis: THREE.Vector2;
  pixels: number;
  start: number;
  moved: boolean;
};

type ModelResources = { geometries: Set<THREE.BufferGeometry>; materials: Set<THREE.Material> };

function disposeModel(root: THREE.Object3D, resources?: ModelResources) {
  root.traverse((node) => {
    if (!(node instanceof THREE.Mesh)) return;
    if (!resources?.geometries.has(node.geometry)) node.geometry.dispose();
    resources?.geometries.add(node.geometry);
    const materials = Array.isArray(node.material) ? node.material : [node.material];
    for (const material of materials) {
      if (!resources?.materials.has(material)) material.dispose();
      resources?.materials.add(material);
    }
  });
}

function signatureFinish(original: THREE.Group, style: "orange" | "genesis") {
  const colors = style === "orange"
    ? { body: "#c86a25", mark: "#32281f", lattice: "#985022", pad: "#764324" }
    : { body: "#786047", mark: "#ead2a2", lattice: "#ad9269", pad: "#64543f" };
  const model = original.clone(true);
  if (style === "genesis") {
    model.children.find((node) => node.name.includes("honeycomb"))?.removeFromParent();
  }
  model.traverse((node) => {
    if (!(node instanceof THREE.Mesh)) return;
    const color = node.name.includes("honeycomb") ? colors.lattice
      : node.name.includes("Bitcoin") ? colors.mark
      : node.name.includes("release_button") ? colors.pad : colors.body;
    const recolor = (source: THREE.MeshStandardMaterial) => {
      const finish = source.clone();
      finish.color.set(color);
      return finish;
    };
    node.material = Array.isArray(node.material) ? node.material.map(recolor) : recolor(node.material);
  });
  return model;
}

export function createTempleStage(mount: HTMLDivElement, report: (view: StageState) => void) {
  const presentation = mount.parentElement!;
  const scene = new THREE.Scene();
  const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.7));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.04;
  renderer.domElement.setAttribute("aria-hidden", "true");
  renderer.domElement.setAttribute("data-temple-canvas", "");
  mount.appendChild(renderer.domElement);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  const reflections = pmrem.fromScene(room, .035);
  room.dispose();
  pmrem.dispose();
  scene.environment = reflections.texture;
  scene.environmentIntensity = .72;

  const key = new THREE.DirectionalLight(0xffe5ce, 2.05);
  key.position.set(-.16, .26, .32);
  const fill = new THREE.DirectionalLight(0xe6edff, .75);
  fill.position.set(.28, .15, -.24);
  scene.add(key, fill, new THREE.HemisphereLight(0xfff1e6, 0x8a8078, .32));

  const camera = new THREE.OrthographicCamera(-.1, .1, .07, -.07, .01, 3);
  const temple = new THREE.Group();
  scene.add(temple);
  const draco = new DRACOLoader().setDecoderPath(`${assetPath}draco/`);
  const loader = new GLTFLoader().setDRACOLoader(draco);
  const choices = new Map<TempleStyle, THREE.Group>();
  let front: THREE.Group | undefined;
  let selected: THREE.Group | undefined;
  let button: THREE.Object3D | undefined;
  let buttonY = 0;
  let grab: Grab | null = null;
  let gap = 0;
  let renderFrame = 0;
  let animationFrame = 0;
  let settleMotion: (() => void) | null = null;
  let disposed = false;
  let width = 1;
  let height = 1;
  let aligning = false;
  let view: StageState = { status: "loading", attached: true, style: "signature", busy: false, message: "", lockCount: 0 };
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");

  function update(changes: Partial<StageState>) {
    if (disposed) return;
    view = { ...view, ...changes };
    report(view);
  }

  function project(point: THREE.Vector3) {
    const ndc = point.clone().project(camera);
    return new THREE.Vector2((ndc.x + 1) * width / 2, (1 - ndc.y) * height / 2);
  }

  function positionGuide() {
    const start = project(guidePoint);
    const end = project(guidePoint.clone().add(new THREE.Vector3(0, 0, -openGap)));
    const axis = end.clone().sub(start);
    const label = project(guidePoint.clone().add(new THREE.Vector3(.005, .022, -.023 - gap * .6)));
    presentation.style.setProperty("--guide-x", `${start.x}px`);
    presentation.style.setProperty("--guide-y", `${start.y}px`);
    presentation.style.setProperty("--guide-width", `${axis.length()}px`);
    presentation.style.setProperty("--guide-angle", `${Math.atan2(axis.y, axis.x)}rad`);
    presentation.style.setProperty("--handle-x", `${THREE.MathUtils.clamp(label.x, 48, width - 48)}px`);
    presentation.style.setProperty("--handle-y", `${THREE.MathUtils.clamp(label.y, 43, height - 43)}px`);
  }

  function draw() {
    if (disposed || renderFrame) return;
    renderFrame = requestAnimationFrame(() => {
      renderFrame = 0;
      positionGuide();
      renderer.render(scene, camera);
    });
  }

  function setGap(next: number, padTravel = 0) {
    gap = THREE.MathUtils.clamp(next, 0, offstageGap);
    temple.position.z = -gap;
    if (button) button.position.y = buttonY - padTravel;
    const withinCatch = !view.attached && gap > 0 && gap <= catchGap;
    if (withinCatch !== aligning) {
      aligning = withinCatch;
      presentation.dataset.aligning = String(aligning);
    }
    draw();
  }

  function fit() {
    width = mount.clientWidth;
    height = mount.clientHeight;
    if (!width || !height) return;
    renderer.setSize(width, height, false);
    const aspect = width / height;
    const frameWidth = Math.max(.27, .13 * aspect);
    const frameHeight = frameWidth / aspect;
    camera.left = -frameWidth / 2;
    camera.right = frameWidth / 2;
    camera.top = frameHeight / 2;
    camera.bottom = -frameHeight / 2;
    camera.position.set(.335, .151, .274);
    camera.lookAt(.018, -.001, -.062);
    camera.updateMatrixWorld();
    camera.updateProjectionMatrix();
    draw();
  }

  function tween(target: number, duration: number, mode?: "release" | "seat") {
    if (disposed) return Promise.resolve();
    cancelAnimationFrame(animationFrame);
    settleMotion?.();
    settleMotion = null;
    if (reduced.matches || Math.abs(gap - target) < .0005) {
      setGap(target);
      return Promise.resolve();
    }
    const initial = gap;
    const start = performance.now();
    return new Promise<void>((resolve) => {
      settleMotion = resolve;
      const tick = (now: number) => {
        const progress = Math.min(1, (now - start) / duration);
        const eased = mode === "seat" ? progress ** 2 : 1 - (1 - progress) ** 3;
        const position = THREE.MathUtils.lerp(initial, target, eased);
        const press = mode === "release" && position < .006 && progress < 1;
        setGap(position, press ? .00096 : 0);
        if (progress < 1) animationFrame = requestAnimationFrame(tick);
        else {
          settleMotion = null;
          resolve();
        }
      };
      animationFrame = requestAnimationFrame(tick);
    });
  }

  function install(style: TempleStyle) {
    const model = choices.get(style);
    if (!model) return;
    temple.clear();
    temple.add(model);
    selected = model;
    button = model.getObjectsByProperty("isMesh", true).find((part) => part.name.includes("release_button"));
    buttonY = button?.position.y ?? 0;
    draw();
  }

  async function finish(attached: boolean) {
    if (view.busy || disposed) return;
    update({ busy: true, message: "" });
    if (attached) {
      if (gap > seatGap) await tween(seatGap, 150);
      await tween(0, 95, "seat");
    } else {
      if (gap < seatGap) {
        setGap(gap, .00096);
        if (!reduced.matches) await tween(seatGap, 90, "release");
      }
      await tween(openGap, 205, "release");
    }
    update({
      attached, busy: false, lockCount: view.lockCount + (attached ? 1 : 0),
      message: attached ? "Temple locked in place." : "Temple detached. Choose a style or slide it back in.",
    });
  }

  async function choose(style: TempleStyle) {
    if (view.status !== "ready" || view.busy || grab || view.style === style) return;
    update({ busy: true, message: "" });
    if (view.attached) await tween(openGap, 250, "release");
    await tween(offstageGap, 230);
    if (disposed) return;
    install(style);
    await tween(openGap, 270);
    update({ style, attached: false, busy: false, message: "Temple ready. Slide it in or select Attach." });
  }

  const raycaster = new THREE.Raycaster();
  const canvas = renderer.domElement;
  function hit(event: PointerEvent) {
    if (!selected) return false;
    const rect = canvas.getBoundingClientRect();
    raycaster.setFromCamera(
      new THREE.Vector2(2 * (event.clientX - rect.left) / rect.width - 1, 1 - 2 * (event.clientY - rect.top) / rect.height),
      camera,
    );
    const [intersection] = raycaster.intersectObject(selected, true);
    if (!intersection) return false;
    const obstruction = front && raycaster.intersectObject(front, true)[0];
    return !obstruction || obstruction.distance > intersection.distance;
  }

  function down(event: PointerEvent) {
    if (event.button !== 0 || !event.isPrimary || grab || view.busy || view.status !== "ready" || !hit(event)) return;
    cancelAnimationFrame(animationFrame);
    settleMotion?.();
    settleMotion = null;
    const axis = project(guidePoint.clone().add(new THREE.Vector3(0, 0, -openGap))).sub(project(guidePoint));
    const pixels = Math.max(18, axis.length());
    grab = { id: event.pointerId, x: event.clientX, y: event.clientY, axis: axis.normalize(), pixels, start: gap, moved: false };
    canvas.setPointerCapture(event.pointerId);
    presentation.dataset.grabbing = "true";
  }

  function move(event: PointerEvent) {
    if (!grab) {
      if (event.pointerType === "mouse" && !view.busy) canvas.style.cursor = hit(event) ? "grab" : "";
      return;
    }
    if (event.pointerId !== grab.id) return;
    const x = event.clientX - grab.x;
    const y = event.clientY - grab.y;
    if (!grab.moved && Math.hypot(x, y) < 4) return;
    grab.moved = true;
    const axial = x * grab.axis.x + y * grab.axis.y;
    const position = THREE.MathUtils.clamp(grab.start + openGap * axial / grab.pixels, view.attached ? 0 : seatGap, openGap);
    setGap(position, view.attached && position < .006 ? .00096 : 0);
  }

  function end(event: PointerEvent, cancelled = false) {
    if (!grab || event.pointerId !== grab.id) return;
    const { moved } = grab;
    grab = null;
    delete presentation.dataset.grabbing;
    if (canvas.hasPointerCapture(event.pointerId)) canvas.releasePointerCapture(event.pointerId);
    if (cancelled) { void tween(view.attached ? 0 : openGap, 170); return; }
    if (!moved) { void finish(!view.attached); return; }
    const committed = view.attached ? gap > openGap * .76 : gap <= catchGap;
    if (committed) void finish(!view.attached);
    else void tween(view.attached ? 0 : openGap, 180);
  }

  const up = (event: PointerEvent) => end(event);
  const cancel = (event: PointerEvent) => end(event, true);
  const lostContext = (event: Event) => { event.preventDefault(); update({ status: "unavailable" }); };
  const restored = () => { if (front && selected) { update({ status: "ready" }); draw(); } };
  canvas.addEventListener("pointerdown", down);
  canvas.addEventListener("pointermove", move);
  canvas.addEventListener("pointerup", up);
  canvas.addEventListener("pointercancel", cancel);
  canvas.addEventListener("lostpointercapture", cancel);
  canvas.addEventListener("webglcontextlost", lostContext);
  canvas.addEventListener("webglcontextrestored", restored);
  const resize = new ResizeObserver(fit);
  resize.observe(mount);
  fit();

  const jobs = (["shield", "signature", "gunmetal"] as const).map(async (part) => {
    const { scene: model } = await loader.loadAsync(`${assetPath}${part}.glb`);
    if (disposed) { disposeModel(model); return; }
    model.traverse((node) => { if (node instanceof THREE.Mesh) node.geometry.computeBoundingBox(); });
    if (part === "shield") { front = model; scene.add(model); }
    else {
      choices.set(part, model);
      if (part === "signature") {
        choices.set("orange", signatureFinish(model, "orange"));
        choices.set("genesis", signatureFinish(model, "genesis"));
      }
    }
  });
  const markJob = loader.loadAsync(`${assetPath}genesis-mark.glb`);
  void Promise.all([markJob, ...jobs]).then(([{ scene: mark }]) => {
    if (disposed) { disposeModel(mark); return; }
    mark.traverse((node) => {
      if (!(node instanceof THREE.Mesh) || !(node.material instanceof THREE.MeshStandardMaterial)) return;
      node.material.color.set("#ead2a2");
      node.material.metalness = .35;
    });
    choices.get("genesis")?.add(mark);
    install("signature");
    update({ status: "ready" });
  }).catch(() => {
    void markJob.then(({ scene: mark }) => disposeModel(mark)).catch(() => {});
    update({ status: "unavailable" });
  });

  return {
    choose,
    toggle() { if (view.status === "ready" && !grab) void finish(!view.attached); },
    dispose() {
      disposed = true;
      cancelAnimationFrame(renderFrame);
      cancelAnimationFrame(animationFrame);
      settleMotion?.();
      resize.disconnect();
      const resources: ModelResources = { geometries: new Set(), materials: new Set() };
      if (front) disposeModel(front, resources);
      for (const model of choices.values()) disposeModel(model, resources);
      reflections.dispose();
      draco.dispose();
      renderer.dispose();
      canvas.remove();
    },
  };
}

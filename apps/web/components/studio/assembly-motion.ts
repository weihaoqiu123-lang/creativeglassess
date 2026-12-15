/** CAD Z points from the frame toward the ears, in metres in the viewer. */
export const ASSEMBLY_GAP_M = 0.055;
export const EJECT_MS = 420;
export const INSERT_MS = 780;

export type SwapSample = {
  phase: "eject" | "insert" | "complete";
  outgoingZ: number;
  incomingZ: number;
  showIncoming: boolean;
};

const ease = (t: number) => 1 - (1 - t) ** 3;
const unit = (value: number) => Math.max(0, Math.min(1, value));

export function sampleTempleSwap(elapsedMs: number, reducedMotion = false): SwapSample {
  if (reducedMotion || elapsedMs >= EJECT_MS + INSERT_MS) {
    return { phase: "complete", outgoingZ: -ASSEMBLY_GAP_M, incomingZ: 0, showIncoming: true };
  }
  if (elapsedMs < EJECT_MS) {
    return {
      phase: "eject",
      outgoingZ: elapsedMs <= 0 ? 0 : -ASSEMBLY_GAP_M * ease(unit(elapsedMs / EJECT_MS)),
      incomingZ: -ASSEMBLY_GAP_M,
      showIncoming: false,
    };
  }
  return {
    phase: "insert",
    outgoingZ: -ASSEMBLY_GAP_M,
    incomingZ: -ASSEMBLY_GAP_M * (1 - ease(unit((elapsedMs - EJECT_MS) / INSERT_MS))),
    showIncoming: true,
  };
}

import { describe, expect, it } from "vitest";
import { ASSEMBLY_GAP_M, sampleTempleSwap } from "./assembly-motion";

describe("temple replacement choreography", () => {
  it("moves the old pair out before the new pair travels into the same socket", () => {
    const start = sampleTempleSwap(0);
    const eject = sampleTempleSwap(210);
    const handoff = sampleTempleSwap(420);
    const insertion = sampleTempleSwap(810);
    const done = sampleTempleSwap(1200);

    expect(start.phase).toBe("eject");
    expect(start.outgoingZ).toBe(0);
    expect(start.showIncoming).toBe(false);
    expect(eject.outgoingZ).toBeLessThan(0);
    expect(eject.showIncoming).toBe(false);
    expect(handoff.phase).toBe("insert");
    expect(handoff.incomingZ).toBe(-ASSEMBLY_GAP_M);
    expect(insertion.incomingZ).toBeGreaterThan(-ASSEMBLY_GAP_M);
    expect(insertion.incomingZ).toBeLessThan(0);
    expect(done.phase).toBe("complete");
    expect(done.incomingZ).toBe(0);
  });

  it("finishes immediately when reduced motion is requested", () => {
    expect(sampleTempleSwap(0, true)).toEqual({
      phase: "complete", outgoingZ: -ASSEMBLY_GAP_M,
      incomingZ: 0, showIncoming: true,
    });
  });
});

import { describe, expect, it } from "vitest";
import { parsePlatformConfig, serializePlatformConfig } from "./platform-config";

describe("platform selection URLs", () => {
  it("allows combinations across collections", () => {
    expect(parsePlatformConfig("?front=round&temples=bonk")).toMatchObject({
      frontId: "round", templeId: "bonk",
    });
  });

  it("falls back for unknown products and invalid colours", () => {
    expect(parsePlatformConfig("?front=nope&temples=nope&fc=red&tc=%23abcdef")).toEqual({
      frontId: "square", templeId: "metal", frontColor: undefined, templeColor: "#abcdef",
    });
  });

  it("round trips safe choices without including uploaded logo data", () => {
    const url = serializePlatformConfig({
      frontId: "shib", templeId: "metal", frontColor: "#bb4422",
      templeColor: "#445566", logoUrl: "blob:private-image",
    });
    expect(url).not.toContain("blob:");
    expect(parsePlatformConfig(`?${url}`)).toEqual({
      frontId: "shib", templeId: "metal", frontColor: "#bb4422",
      templeColor: "#445566",
    });
  });
});

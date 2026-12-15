import { platformFronts, platformTemples } from "./platform-catalog";

export type FrontId = (typeof platformFronts)[number]["id"];
export type TempleId = (typeof platformTemples)[number]["id"];

export type PlatformConfig = {
  frontId: FrontId;
  templeId: TempleId;
  frontColor?: string | undefined;
  templeColor?: string | undefined;
  logoUrl?: string | null;
};

const validHex = (value: string | null) =>
  value && /^#[0-9a-fA-F]{6}$/.test(value) ? value.toLowerCase() : undefined;

export function parsePlatformConfig(search: string): PlatformConfig {
  const params = new URLSearchParams(search.startsWith("?") ? search.slice(1) : search);
  const rawFront = params.get("front");
  const rawTemple = params.get("temples");
  return {
    frontId: platformFronts.find((item) => item.id === rawFront)?.id ?? "square",
    templeId: platformTemples.find((item) => item.id === rawTemple)?.id ?? "metal",
    frontColor: validHex(params.get("fc")),
    templeColor: validHex(params.get("tc")),
  };
}

export function serializePlatformConfig(config: PlatformConfig): string {
  const params = new URLSearchParams();
  params.set("front", config.frontId);
  params.set("temples", config.templeId);
  if (validHex(config.frontColor ?? null)) params.set("fc", config.frontColor!.toLowerCase());
  if (validHex(config.templeColor ?? null)) params.set("tc", config.templeColor!.toLowerCase());
  // Uploaded image data and blob URLs are intentionally never shareable.
  return params.toString();
}

export type Design = {
  id: string;
  coin: string;
  name: string;
  type: string;
  material: string;
  image: string;
  accent: string;
  description: string;
  size: string;
  step: string;
  glb: string;
  pattern: string;
};

export const designs: Design[] = [
  {
    id: "X-01",
    coin: "BTC",
    name: "THE BLOCK",
    type: "SHIELD SUN",
    material: "石墨黑 · 烟色镜片",
    image: "/collection/x01-btc-v2.png",
    accent: "#ca9147",
    description:
      "低对比六边形纹理落在镜片外上缘；切面的黑色镜框和金属铰链成为整体的一部分。",
    size: "148 mm 正面 · 145 mm 镜腿 · R164 镜片包覆",
    step: "/downloads/x01-btc-concept.step",
    glb: "/models/x01-btc-concept.glb",
    pattern: "/downloads/x01-lens-pattern.svg",
  },
  {
    id: "D-01",
    coin: "DOGE",
    name: "SUCH VISION",
    type: "OPTICAL FRAME",
    material: "琥珀双色板材 · 透明镜片",
    image: "/collection/d01-doge-v2.png",
    accent: "#c47a39",
    description:
      "上眉线和镜腿侧面的原创柴犬轮廓融入板材结构，佩戴视区保持清爽。",
    size: "52–20–145 · 双片光学镜框",
    step: "/downloads/d01-doge-optical.step",
    glb: "/models/d01-doge-optical.glb",
    pattern: "/downloads/d01-lens-pattern.svg",
  },
  {
    id: "B-01",
    coin: "BONK",
    name: "FULL SEND",
    type: "OVAL SUN",
    material: "亮黄板材 · 橙色透明镜腿",
    image: "/collection/b01-bonk-v2.png",
    accent: "#ec5e25",
    description: "冲击感的镜圈与阶梯镜腿带出 meme 气质，红色珐琅细节保留玩味。",
    size: "54–18–145 · 双片椭圆太阳镜",
    step: "/downloads/b01-bonk-sun.step",
    glb: "/models/b01-bonk-sun.glb",
    pattern: "/downloads/b01-lens-pattern.svg",
  },
];

import type { Metadata } from "next";
import { CadPreview } from "../../../components/studio/cad-preview";
import "./style.css";

export const metadata: Metadata = {
  title: "D-02 Shiba Form — Crypto Glasses",
  description:
    "柴犬造型进入镜框眉角、下框与镜腿的 Web3 眼镜概念。查看可拖动 CAD、结构图和镜片图案对照稿。",
};

const base = "/design/d02";

export default function D02DesignPage() {
  return (
    <div className="d02-page" lang="zh-CN">
      <a className="d02-skip" href="#d02-main">
        跳转到设计内容
      </a>
      <header className="d02-header">
        <a className="d02-brand" href="/" aria-label="Crypto Glasses 首页">
          <span className="d02-symbol" aria-hidden="true">◎</span>
          <span>CRYPTO<br />GLASSES</span>
        </a>
        <nav aria-label="设计页导航">
          <a href="#form">造型</a>
          <a href="#lens">镜片</a>
          <a href="#files">交付文件</a>
        </nav>
        <span className="d02-header-id">DESIGN REVIEW / 02</span>
      </header>

      <main id="d02-main">
        <section className="d02-hero" aria-labelledby="d02-title">
          <div className="d02-hero-copy">
            <p className="d02-eyebrow">DOGE CULTURE / EVERYDAY EYEWEAR</p>
            <h1 id="d02-title">SHIBA<br /><em>FORM.</em></h1>
            <p className="d02-lede">
              不把狗狗贴在眼镜上。让柴犬的耳、脸颊和卷尾，长成一副能戴出门的眼镜。
            </p>
            <div className="d02-specs" aria-label="概念尺寸">
              <span><b>52</b> 镜圈</span>
              <span><b>20</b> 鼻梁</span>
              <span><b>145</b> 镜腿目标</span>
            </div>
            <a className="d02-text-link" href="#form">查看结构设计 <span aria-hidden="true">↘</span></a>
          </div>
          <figure className="d02-hero-media">
            <img
              src={`${base}/d02-portrait.webp`}
              width="1122"
              height="1402"
              loading="eager"
              fetchPriority="high"
              alt="D-02 柴犬造型眼镜材质效果图：琥珀色板材、耳形眉角、透明镜片与卷尾镜腿"
            />
            <figcaption>DESIGN RENDER / 材质效果图，细节以 CAD 与样架为准</figcaption>
          </figure>
        </section>

        <section id="form" className="d02-form" aria-labelledby="d02-form-title">
          <div className="d02-section-heading">
            <span>01 / FORM LANGUAGE</span>
            <h2 id="d02-form-title">表情藏在结构里。</h2>
            <p>眉角只抬高 3 mm，形成克制的耳尖；下缘拉出柔和脸颊；侧面以 38 mm 卷尾嵌件收尾。远看先是一副琥珀色眼镜，走近才读到柴犬。</p>
          </div>
          <figure className="d02-photo-sheet">
            <img
              src={`${base}/d02-three-view.webp`}
              width="2172"
              height="732"
              loading="lazy"
              alt="同一副 D-02 柴犬眼镜的正面、四分之三和镜腿侧面三张材质效果图"
            />
            <figcaption>同一造型的正面／四分之三／侧面材质效果图；不代表已完成实物打样。</figcaption>
          </figure>
          <div className="d02-model-study">
            <div><span>DRAG / EXPLORE</span><strong>旋转真实 CAD 结构</strong><p>网页模型直接来自 D-02 参数化实体；用它核对轮廓与连接，再用 STEP 与工厂讨论五金和佩戴。</p></div>
            <CadPreview src={`${base}/d02-shiba-form.glb`} name="D-02 Shiba Form" />
          </div>
          <figure className="d02-sheet">
            <img
              src={`${base}/d02-shiba-design-sheet.svg`}
              width="1600"
              height="1000"
              alt="D-02 柴犬眼镜正面和镜腿侧面工业设计图，展示耳尖眉角、脸颊下框、卷尾镜腿与镜片外围图案位置"
            />
            <figcaption>正面、侧面来自同一套 CAD 轮廓控制点；这是工厂讨论稿，尚非开模图。</figcaption>
          </figure>
          <div className="d02-detail-list">
            <div><span>FRAME</span><strong>蜂蜜色醋酸纤维</strong><p>透明层次保留板材质感，不用大面积亮黄塑料。</p></div>
            <div><span>TEMPLE</span><strong>低浮雕卷尾嵌件</strong><p>形象嵌入镜腿外侧，不做悬空装饰，减少刮碰。</p></div>
            <div><span>HINGE</span><strong>五节铰链示意</strong><p>轴位已在 STEP 中，叶片、间隙和五金型号需和工厂锁定。</p></div>
          </div>
        </section>

        <section id="lens" className="d02-lens" aria-labelledby="d02-lens-title">
          <div className="d02-section-heading">
            <span>02 / OPTICAL STUDY</span>
            <h2 id="d02-lens-title">若隐若现，先做对照。</h2>
            <p>狗狗形象限定在镜片外上角约 9 × 8 mm 的位置提案；中央视区留白。图案透明度只是视觉效果，不能代替透光率、眩光或耐磨测试。</p>
          </div>
          <figure className="d02-sheet d02-lens-sheet">
            <img
              src={`${base}/d02-shiba-lens-proofs.svg`}
              width="1300"
              height="560"
              alt="相同镜片的纯色版和外上角淡柴犬图案版对照，两者中央视区均留白"
            />
            <figcaption>同基材、同底色、同镀膜做 A／B 样片，再比较视野、眩光、雾度、耐磨与透光表现。</figcaption>
          </figure>
          <p className="d02-lens-note"><a href="https://eu.louisvuitton.com/eng-e1/products/lv-bright-round-sunglasses-s00-nvprod5020005v/Z2100U" target="_blank" rel="noreferrer">LV 有整片 Monogram 图案太阳镜</a>；<a href="https://www.zeiss.com/vision-care/en/eye-health-and-care/understanding-vision/zeiss-on-your-spectacle-lens.html" target="_blank" rel="noreferrer">ZEISS 的小型激光标记</a>可在特定光线下被看见。两者只能证明视觉方向与局部标记工艺存在，不能证明这张柴犬图案稿已经适合日常佩戴。</p>
        </section>

        <section id="files" className="d02-files" aria-labelledby="d02-files-title">
          <div className="d02-section-heading">
            <span>03 / SUPPLIER HANDOFF</span>
            <h2 id="d02-files-title">把概念交给工厂核对。</h2>
            <p>STEP 是可编辑的实体结构，GLB 用于网页查看，SVG 是设计图。镜腿开合、鼻托接触、铰链叶片、镜片卡槽及度数适配，仍需实物样架确认。</p>
          </div>
          <div className="d02-downloads">
            <a href={`${base}/d02-shiba-form.step`} download><span>01</span><strong>STEP / 实体 CAD</strong><span aria-hidden="true">↗</span></a>
            <a href={`${base}/d02-shiba-form.glb`} download><span>02</span><strong>GLB / 3D 预览</strong><span aria-hidden="true">↗</span></a>
            <a href={`${base}/d02-shiba-design-sheet.svg`} download><span>03</span><strong>SVG / 结构设计图</strong><span aria-hidden="true">↗</span></a>
            <a href={`${base}/d02-shiba-lens-proofs.svg`} download><span>04</span><strong>SVG / 镜片对照稿</strong><span aria-hidden="true">↗</span></a>
          </div>
          <p className="d02-status">STATUS: CONCEPT FOR PROTOTYPING / NOT TOOLING RELEASE</p>
        </section>
      </main>
      <footer className="d02-footer"><a href="/">← 返回首页</a><span>CRYPTO GLASSES © 2026</span></footer>
    </div>
  );
}

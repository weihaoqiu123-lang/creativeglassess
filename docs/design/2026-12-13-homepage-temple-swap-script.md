# Creative Glasses 首页｜BTC 盾片款换镜腿脚本

**英文产品介绍以 19 秒短片为主。** 开场和收尾都用 BTC / 200K 的石墨宽腿。右腿完整拆下后沿原路径装回，镜腿表面的金色 ₿ 和蜂巢纹在同一个零件上。下方 28 秒分镜可用于后续实拍扩展。[19 秒英语分镜与旁白](BTC-200K-EN-PRODUCT-FILM.md)

## 造型基准

以用户给出的旧版网站图为主，核对最初网站提交 `b74ac49` 中的同款主图和侧视图。保留连续眉梁、一体弯曲盾片、鼻位切口和两侧折角。侧视图确认 ₿ 在接缝后方的镜腿外侧。以新版正视稿核对眉梁的左右轮廓与刻字，并用斜视稿核对眉梁、接缝与镜腿的衔接。图稿定义可见外观，内部机构另用分件模型校对。[首版主图](../../assets/design/cg-product-01-hero.png) · [首版侧视图](../../assets/design/cg-product-03-side.png) · [刻字正视图](../../assets/design/cg-btc-shield-refined-04-front.png) · [刻字斜视图](../../assets/design/cg-btc-shield-refined-04-angle.png)

- **眉梁**以镜片鼻位中线作左右镜像基准。同一位置的梁高、截面、倒角和肩位使用同一几何。双侧浅凸台承接原版的眉梁轮廓，向中部自然过渡。面对产品看，左侧长窗居中刻 `BTC`，右侧居中刻 `200K`，寓意每枚比特币 20 万美元。两处刻字用同字高的暖金色窄体字，蜂巢细纹留在刻字的两端。装饰在前框侧，镜腿接缝位于其后。
- **镜片**采用均匀的中性烟灰透色。镜片用一片连续曲面表达，边缘有实际厚度和装配位置，柔光反射跟着曲面走。清理镜片上的重复 ₿ 和六边形图案，视觉中心留给镜片本身。
- **BTC 宽镜腿**向耳弯连续收窄，短根部和前框肩部顺接。镜腿外侧的金色 ₿ 做成齐平的香槟色金属嵌件。原镜片的蜂巢网格转移到 ₿ 后方的宽面，石墨底中仅挑亮部分浅凹网格线，带淡淡的暖金色，在镜腿收窄处沿斜线收尾。用斜向柔光照出纹理，纹理和 ₿ 随整条镜腿一起取下。
- **第二对镜腿**暂定窄版枪灰缎面金属，尾端带深色耳套。肩部保持足以容纳连接件的截面，从短根部之后自然收细，让换装前后的侧面轮廓一眼可辨。实际宽度、材料和纹理工艺待建模与打样验证。

## 快拆怎么设计

以原款短肩为边界，在折叠轴后布置快拆。前框这一侧保留折叠铰链、短连接座和带弹片锁扣的扁金属榫。每条镜腿根部有匹配的盲槽和一个从顶部按下的方形按键。固定压框卡住按键底缘，镜腿内两枚小弹簧把按键推回原位。装配镜头展示弹簧、按键和压框依次落位。压框的定位脚已入模，固定工艺还需样件确认。

取下眼镜，一手稳住前框，用指腹按住镜腿根部的小方键。按键底下的短杆把锁扣压出锁孔，另一只手沿镜腿向耳侧起拔。接缝拉开后松开按钮，继续抽出整条镜腿。接缝合拢时先松手，锁扣会回到锁孔。按钮和压框随镜腿移走，扁榫和折叠铰链随前框保留。

装回时，对准榫和槽直接推。槽口沿锁扣斜面把弹片压低，推到止挡后锁扣弹进锁孔。最后轻拉确认。按键在插入全程保持原位。

先按盾片包覆角度和原款外轮廓校对肩位。确认指尖可达、孔壁和嵌件有空间，镜腿在打开状态下可直线进出，左右正常折叠时也有间隙。已有 X-01 CAD 是外形与折叠件的起点，现有可换平台的扁榫和弹片可作为机构起点。为这副盾片重新定位接口，并验证插入时弹片如何让位、何时回弹，再定插入段的动作。[旧盾片 CAD](../../assets/cad/x01/generate_x01.py) · [快拆接口 CAD](../../assets/cad/platform/interface.py)

## 28 秒分镜

| 时间 | 机位和动作 | 要看清的细节 | 可用字幕 |
| --- | --- | --- | --- |
| 00–03 秒 | 低位三分之四侧视。BTC 款展开落在暖灰台面上，给近侧镜腿留足画面，斜向柔光带出两块眉梁和镜腿上的细纹。 | 一体盾片、左 `BTC` 和右 `200K`、镜腿上的 ₿、整条纹理宽腿和耳弯。 | Quick-release temples |
| 03–05 秒 | 切到右侧略俯的固定微距。一手从内侧稳住前框，指尖移到铰链后方的释放位。 | 折叠轴、短连接座、接缝与 ₿ 的相对位置。 | Find the release button. |
| 05–07 秒 | 保持机位，用指腹由上往下按住方形按键，另一手夹住宽腿更靠耳的一段。 | 方键先下沉，固定压框和折叠轴持续在原位，接缝此时仍合拢。 | Press and hold. |
| 07–11 秒 | 同一微距连续拍。按住起拔，接缝打开后松手，按键回位，再继续拉到完全脱离。 | 接缝逐步打开，眉梁上的小块蜂巢纹与扁榫都留在框上，按钮、₿ 和镜腿网格随宽腿移走。 | Slide the temple straight back. |
| 11–14 秒 | 脱离后稍停，同画面看框侧的凸榫和腿侧槽口。必要时等完全拔开后再稍微转动宽腿以露出孔口。 | 榫、槽、两件之间的间隙与拆下零件的厚度。 | |
| 14–17 秒 | 原镜腿始终在画面里，将根部槽口沿原轴线对准扁榫。 | 同一条宽腿、原来的金色 ₿ 和蜂巢纹。 | Align the guide and slot. |
| 17–21 秒 | 手指留在镜腿侧面，连续拍原镜腿插回到位。 | 槽套上榫、行程到止挡。弹片锁扣回位藏在压框下，下一镜用轻拉确认。 | Slide the temple back in. |
| 21–24 秒 | 轻拉镜腿确认锁住。微距保持焦距和曝光。 | 接合处保持贴合，手的动作足够轻。 | Check that it is locked. |
| 24–28 秒 | 回到开场机位和灯光，展示装回原镜腿的整副眼镜。 | 盾片、鼻位、镜腿轮廓、颜色和花纹与开场相符。 | |

英语旁白按画面分句录制。“Press and hold. Slide the temple straight back. Line it up and slide it back in until the latch engages.”

## 预演与验收

1. **先做同模静帧。** 用正视检查左右眉梁对应截面，再输出 BTC 款三分之四侧视，以及右侧同机位的锁定、按下、完全分离、原腿装回四张微距。眉梁纹样随前框，镜腿上的 ₿ 和纹样随可换腿，铰链和扁榫在前框组件中。鼻位、框厚、镜片边、肩位与接缝跨镜头对齐。
2. **核对真动作。** 在 CAD 里按全行程检查扁榫、插槽、折叠轴和弹片。做出实际止挡和扣位，弹片从固定端弯曲。若装入时需要辅助按压，按验证结果补进分镜。连贯展示同一条镜腿完全拔出、短暂停顿再装回。手的版本先检查指尖能触达、手和镜腿有接触以及无遮挡的备机位。
3. **把材料拍出来。** 用一盏大柔光给盾片连续反射，用窄侧光给浅纹起伏。固定白平衡和曝光，让石墨表面、嵌件与镜片各自有反射和边缘变化。台面接触处保留阴影。蜂巢纹只做到外观面可承载的位置，细节尺度避免像粗厚的贴饰。
4. **静音看手机。** 用户应能判断按哪里、朝哪边拔、框上留下什么、怎么插以及怎样确认。必要时补同一模型的短剖视，只解释隐藏弹片。前后整副画面的近侧腿要从接缝看到耳弯。首屏封面用看得见蜂巢纹与 ₿ 的首镜。
5. **按阶段使用素材。** 造型图用于确认外观。首轮可用同一套 CAD 与 Blender 表达结构动作。实拍按后续样件的实际动作执行，锁止手感、用力和机械声用实际样件确认。光学指标和纹理量产工艺以样件验证为准。

## 结构预演交付

19 秒英文版先展示按钮装配，再用箭头指向方键。固定微距连续拍原腿拔离、短暂停顿和装回。眉梁刻字固定在前框，按钮、侧面的 ₿ 和暖金纹跟着原镜腿移动。开场和收尾使用相同的机位、灯光和模型。

[19 秒英文版](../../apps/web/public/collection/btc-200k/product-en.mp4) · [英文字幕](../../assets/design/btc-200k-product-en.srt) · [按键装配参考](../../assets/render/blender/out/btc-200k-button/button-assembly.png) · [分离](../../assets/render/blender/out/btc-200k-product-en/macro-separated.png) · [原腿装回](../../assets/render/blender/out/btc-200k-product-en/macro-reassembled.png)

两侧 CAD 检查了按键行程、压框防脱几何、按下后的退出路径，以及按键保持原位时的插入路径。按钮复位弹簧、指尖可达性、压框固定强度和锁扣保持力留待样件确认。Blender 中的文字和蜂巢纹定义可见装饰位置。[分件 CAD 脚本](../../assets/cad/x01/generate_200k.py) · [Blender 制作脚本](../../assets/render/blender/render_200k.py) · [可编辑场景](../../assets/render/blender/out/btc-200k-product-en/btc-200k-product.blend)

## 改款图制作

第四版用内置 ImageGen 给两处眉梁饰件加刻字。用完成的正视图校对斜视图的文字方向和字形。[第四版正视图](../../assets/design/cg-btc-shield-refined-04-front.png) · [第四版斜视图](../../assets/design/cg-btc-shield-refined-04-angle.png)

<details>
<summary>第四版刻字提示词</summary>

Precise image edit of the supplied centered straight-on product photograph. The ONLY changes are INSIDE the two existing small horizontal rounded-rectangle honeycomb inlays in the upper brow bar. Leave the exact product, camera, composition, light, overall symmetrical brow shape, inlay outlines and lens completely untouched. The inlay on the LEFT SIDE OF THE IMAGE from the viewer's viewpoint must read exactly "BTC" (uppercase B T C). The inlay on the RIGHT SIDE OF THE IMAGE from the viewer's viewpoint must read exactly "200K" (digits two zero zero and uppercase K). Use a single line in each inlay, center horizontally and vertically. Choose a clean condensed straight sans-serif with sober medium strokes, champagne amber gold filled laser engraving flush on black, both groups identical letter height, visual weight and gold color. Make the glyphs visibly readable at a typical website photo size and include clear spacing from the inset's edge. Each inscription sits on a small clear graphite area with the original fine subdued warm-gold honeycomb lines remaining around the letters and extending toward the window ends. Honeycomb lines never overlap the glyph shapes. Both words must be upright and unambiguous, match exact strings, no punctuation, no added letters, no additional word or symbol on the brow; specifically no dollar sign. No other edits anywhere. The side Bitcoin ₿ emblems, plain neutral smoke lens and original materials remain intact. Deliver one resulting front-view product photo.

Precise edit. Image 1 is the target three-quarter product photograph. Image 2 is the completed facing-front inscription reference for the same pair of glasses. Change only the insides of the two existing upper-brow rounded rectangle inlays in Image 1. Copy the verified inscriptions and material from Image 2. The far brow window on the LEFT in the target reads exactly "BTC" and the near brow window on the RIGHT reads exactly "200K". The letters and numerals are readable even across the brow foreshortening, upright, naturally following their respective small curved face, not backwards, not mirrored and with no currency sign. Match the understated warm champagne-gold engraved fill, identical physical lettering height and medium stroke. Keep a bare graphite patch behind the letters and retain the low-contrast slender amber honeycomb outlines in the space toward both ends of each inlay. Exact target inlay dimensions and positions, no other text. Preserve all other pixels of the target as closely as possible: the corrected symmetric step brow, existing clean smoke shield lens with real rounded rim, side temple honeycomb material, existing small Bitcoin ₿ on the temple, full sunglasses silhouette, camera perspective, scale, lighting, background, and the soft shadows. One edited product image at the original three-quarter angle.

</details>

第三版用内置 ImageGen 先按首版正视修正左右眉梁，再以生成的正视稿为几何母版补斜视。细线暖金色取自用户的第二张截图。[第三版正视图](../../assets/design/cg-btc-shield-refined-03-front.png) · [第三版斜视图](../../assets/design/cg-btc-shield-refined-03-angle.png)

<details>
<summary>第三版正视与斜视提示词</summary>

Edit the supplied sunglasses reference into a true centered straight-on front elevation product photo of the original BTC shield sunglasses, intended to visually check symmetry. Image 1 is the original front-view silhouette and camera target. Image 2 is the previous iteration for the unprinted smoke lens, satin graphite finish and near temple design. Image 3 supplies the extremely fine subdued faded Bitcoin gold honeycomb color and line character, to use only on solid graphite frame and temples. Make the product precisely bilateral in this shot: camera dead center and level with product, minimal perspective. Identical left and right outer brow ends, equal vertical fascia thickness throughout each corresponding position, continuous level shoulder line, same bevel highlight on both sides, equal left and right shield contour, deep centered rounded nose cutout. Retain a continuous straight architectural black brow with a softly curved wrap; no sag, twist, one-side flare or uneven roof. The original has two small built-up molded brow surfaces over the outer lens area. Refine those into TWO equal matching shallow raised graphite brow faces as part of the frame material, same length, height, width and positions mirrored, barely projecting at the lower brow edge, tapering gently into the main beam. Keep the center brow uninterrupted graphite. On each shallow brow face place a neatly confined inset patch of extremely fine debossed hexagonal cells picked out in a soft muted Bitcoin champagne-amber hue, about the width of the original little gold trims. Low contrast but visible. It is a textured black insert with tiny warm gold lines and no continuous yellow bar, grille, thick appliqué, glowing light or bright yellow. The smoke-gray one-piece shield lens is absolutely plain and unprinted with real lens edges, a consistent gray tint and coherent broad studio reflections. The wide graphite temple profile and original small champagne ₿ on each outer temple are preserved, only actually visible if the straight-on camera reveals them. Neutral beige-gray tabletop, soft lighting balanced left to right, believable contact shadows, high-end photographic eyewear, no background text, no labels, no additional logos or trim, one centered image.

One photoreal premium eyewear image. Photograph the exact BTC shield model from Image 1 (new symmetrical front view, strict product geometry and color master) from a restrained front-right three-quarter camera angle roughly 25–30 degrees off head-on, slightly above the brow and using long-lens product perspective. Image 2 is the older three-quarter view for overall side profile and eyebrow failure comparison; follow its temple shape but correct the unequal eyebrow. Image 3 is the low-contrast warm Bitcoin hue reference. Preserve Image 1's all-black satin frame, same one-piece plain neutral gray wrap shield, continuous architecture of the brow beam, symmetrical centered nose cutout and lower frame, exact matching pair of stepped brow shapes with their original matching small warm-gold hex mesh accents. The basic solid cross-section of this graphite brow and the two shaped brow details are physically left-right mirrored: same thickness, height, step and finish, same small rounded-end elongated rectangular recess. Measure from top to bottom at corresponding local positions, never thicken near the camera or leave one end tall and the other thin. Use distant telephoto with enough frontal view to show both identical raised shallow brow shoulders and both inserts clearly. Each little black insert contains only low-saturation champagne-amber thin groove lines, small honeycomb cells with fine dark relief. Keep a visibly narrow margin of graphite above and below the two inserts, exactly as in Image 1. No solid gold bar, no visible text on the front. On the near real working detachable temple after the narrow vertical joint, preserve the authentic small upright Bitcoin '₿' on a blank lip and give the same larger-scale honeycomb texture across the flat first half of the broad black temple just behind the glyph, with selective fine light muted amber-gold lines, subdued but clearly warm and readable. The tapered hex pattern follows the temple side surface and is physically debossed or flush, following the old design richness, wholly on the removable temple and ending before the ear bend. Use warm realistic tabletop and soft photography studio reflection, satin graphite aluminum look for brow accents and real black polymer material variation, plausible hand-free eye-level view. No lens symbols, no honeycomb overlay on lens, no printed certifications, no coin discs, no lens typing, no invented screws, no extra panels, no cutaway. Show the full front and entire near temple tip, soft stable contact shadows.

</details>

用内置 ImageGen 编辑同角度的素面改款。原网站造型提供产品身份，旧镜片的蜂巢图案提供纹样参考。[素面改款](../../assets/design/cg-btc-shield-refined-01.png) · [镜腿纹理改款](../../assets/design/cg-btc-shield-refined-02.png)

<details>
<summary>镜腿纹理改款的图像提示词</summary>

Precise product edit for a fashion eyewear studio image. Image 1 is the exact edit target and sets the silhouette, clean continuous smoke-gray single shield lens, eye-level three-quarter composition, black straight broad brow, finish, ear bend, working joint seam, and the solitary small authentic champagne-bronze ₿ immediately behind the right temple seam. Image 2 is only the visual source for the old Bitcoin honeycomb lattice which is being relocated OFF the lens. Preserve image 1's frame geometry, plain smoke-gray lens, viewing field, proportions, readable glyph and complete pose. Modify the near temple's wide outer face directly behind the ₿ with a strong fashion detail: an elongated tonal graphite hex-lattice relief field spanning roughly the first half of the broad blade behind the badge. Keep a narrow clean border on the broad temple top and bottom and a clean margin at the real joint, leaving the logo readable on a solid surface. Pattern uses precision shallow debossed honeycomb cells with slightly spaced lines, subtly differing matte and satin microtexture, different selective filled cells, a crisp diagonal end that follows the taper, and a restrained glancing highlight illuminating the shallow texture. It should read immediately on a normal-size screen, as an integral finely worked part of the stone-black molded temple, prominent enough to feel like a fashion design. The near lens and front are completely unprinted, even tint, soft continuous reflection and real supported edges. The hinge joint seam is a fine believable shadow line, the lattice moves with the temple and must not cross the seam. Keep satin-black frame, muted warm metallic ₿, warm neutral studio background, natural softbox reflection and real table contact shadows. No honeycomb or Bitcoin graphics on the lens, no other metals/lettering/wordmark, no gold grid, no glowing lines, no appliqué panel above the surface, no watermark. Deliver one clean realistic fashion eyewear photo from the same frame and camera, not a collage.

</details>

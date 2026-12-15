# X-01 BTC Shield — factory review pack

**Status:** editable design study, not a production drawing or approved optical product. Units are millimetres in the STEP source. The GLB is converted to metres for web display.

## Files

- `generate_x01.py` — editable Build123d source; run with Build123d 0.13.0.
- `x01-btc-concept.step` — 26 named solid components for CAD review, including the segmented brow and temple inlays.
- `x01-btc-concept.glb` — lightweight, named web assembly for the interactive homepage.
- `x01-lens-pattern.svg` — 1:1 flat artwork concept for the **external-facing** lens surface; it is not a coating recipe or final wrap-corrected print file.

## Concept dimensions

| Item | Value | Where it is defined |
| --- | ---: | --- |
| Front width | 148 mm | Front outline, X ±74 |
| Front height | 52 mm | Front outline, Y ±26 |
| Temple length | 145 mm | Hinge axis Z −13 to end Z −158 |
| Hinge centre | X ±71, Y +18, Z −13 mm | Named hinge leaves and pin |
| Shield lens nominal thickness | 2.0 mm | Parametric shell difference |
| Front rim depth | 5.0 mm | Parametric shell difference |
| Lens wrap radius | R164 mm | Cylindrical design surface |
| Nose opening | 20 mm nominal | Lower bridge notch; fitting to be validated |

The generated total bounding box is about 153.1 × 52 × 165 mm because temple tips flare beyond the front and the full rearward depth includes the frame front. These are assembly bounds, not an ISO 8624 size stamp. Nominal lens/base curve, pantoscopic tilt, bridge fit, hinge tolerances, screw design, lens groove and temple core must be set with the factory after a physical fit sample.

## Assembly order for the homepage

The exploded animation moves the lens forward, shell slightly behind it, hinge leaves laterally, pins upward, and the two temples rearward and outward. Reassembly returns each named component to its exported transform. This communicates the relationship between parts; it is not a machining or lens insertion procedure.

## Lens sample request

Produce two samples from the same dark sunglass lens substrate and coating stack:

1. **Control A:** pure smoke lens without artwork.
2. **Concept B:** sparse, low-contrast artwork on the outward-facing upper temporal areas, using `x01-lens-pattern.svg` only as visual placement guidance. Keep the central 50 mm binocular viewing area and the lower viewing area clear. Do not place an opaque emblem in front of the pupil.

Before choosing a process, have the lens supplier map the flat artwork to the R164 wrap, state whether it is a surface coating, marking, lamination or other qualified method, and provide achievable line width, contrast and cleaning durability. Compare A/B for visible light transmittance, haze, glare and ghosting in front and back light, colour recognition, field of view, scratch/abrasion resistance, adhesion and cleaning. Have an optician assess prolonged wear. Validate the intended market's applicable sunglass and prescription standards separately. The LV Waimea pattern shows such a visual effect is commercially possible, but does not establish that this particular pattern is invisible to a wearer.

## Design consistency

The `x01-btc-concept.glb` hero is generated from the STEP assembly. The collection's three-view BTC image is a material and styling concept image, **not a render from this exact CAD**. It should be replaced by photography of the first sample or renders directly from the revised factory CAD before taking product orders for X-01.

Reference framework: [ISO 8624:2020 measuring system](https://www.iso.org/standard/75385.html), [ISO 12870:2024 frame requirements](https://committee.iso.org/cms/live/live/en/sites/isoorg/contents/data/standard/07/59/75916.html), [ISO 12312-1:2022 sunglasses](https://www.iso.org/obp/ui?_escaped_fragment_=iso%3Astd%3Aiso%3A12312%3A-1%3Aed-2%3Av1%3Aen).

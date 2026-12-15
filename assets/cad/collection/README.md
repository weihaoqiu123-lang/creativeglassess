# D-01 / B-01 eyewear design review

These are **parameterized concept CAD assemblies**, not factory-approved lens patterns or tooling drawings. All source dimensions are millimetres. GLB is exported in metres for web viewing. Run `generate_collection.py` with Build123d 0.13.0 to regenerate STEP and GLB.

## Product decisions

| Design | Nominal boxed size | Form | Design element placed outside useful vision |
| --- | --- | --- | --- |
| D-01 DOGE optical | 52–20–145 | Rounded square, replaceable clear prescription lens blanks | 3.5 mm outer brow lift; amber/ivory laminated acetate; cobalt hinge cover; original Shiba cameo and cream inset on outer temple |
| B-01 BONK sun | 54–18–145 | Compact oval, replaceable smoke sun lens blanks | Yellow acetate rim; orange temple with buried core; three small red impact inlays by hinge |

The nominal boxed lens widths and bridge are concept dimensions following the [ISO 8624 measuring vocabulary](https://www.iso.org/standard/75385.html). Similar commercial sizes exist: [Ray-Ban RB5451 52–20, 145 mm acetate optical](https://www.ray-ban.com/usa/eyeglasses/RX5451rb5451%20optics-black/8056262835081) and [Gentle Monster Evan 01 52 mm / 22 mm / 145.6 mm](https://www.gentlemonster.com/us/en/item/Z7LR5RGVUNXM/evan01). These references support scale, not fit or conformity of this CAD.

| Measured CAD item | D-01 | B-01 |
| --- | ---: | ---: |
| Lens aperture width | 52 mm | 54 mm |
| Bridge between inner lens bounds | 20 mm | 18 mm |
| Front height including motif | 50.5 mm | 44 mm |
| Approximate front/hinge width | 146.5 mm | 145 mm |
| Overall assembly width including flared temples | 162.5 mm | 166.5 mm |
| Overall depth | 154.5 mm | 154.5 mm |
| Named CAD components | 23 | 21 |

**Note on temple length:** 145 mm is the nominal design target from the hinge station toward the tip. Current overall Z bounds include 4–5 mm of front frame and end caps. The factory must measure the developed centreline length and refine the fit on a head form.

## Image/CAD relationship

The `*-three-views-v2.png` images are **photorealistic design visualizations**, edited with the corresponding silhouettes, colour stacks and motifs in mind. They are not deterministic renders from these exact STEP geometries, and small details such as bevel radii, hinge construction and temple taper can differ. The website labels them as concept. Before taking orders, refine the CAD with the eyewear manufacturer and replace the images with renders from that signed CAD or photography of the same sample.

The `d01-lens-pattern.svg` and `b01-lens-pattern.svg` files are 1:1 flat sample placements on the upper outer corners. The dashed lens outlines are non-production guides. They are not lens cut files or proof of acceptable vision; compare each patterned sample against a plain sample of the same substrate and finish.

## Factory gate

1. Confirm A/B boxed size, bridge contact, frame wrap, pantoscopic tilt, endpiece angle, hinge axis and closure, temple bend and pressure on at least two head forms.
2. Split the laminated colours into an actual manufacturable acetate lamination or change the finish process; validate cameo and inlays for attachment and cleaning. Current decorative parts are geometry placeholders, not a tooling method.
3. For D-01, preserve the central optical area and obtain the lens lab's edging and prescription range limits. Clear lenses in CAD are blanks only.
4. For B-01, compare plain and patterned sun-lens samples for visible light transmission, haze, glare, peripheral vision, abrasion, adhesion and cleaning. No claim is made that a visible exterior motif has no wearer impact.
5. Confirm the selling market's applicable frame and sunglass requirements, including [ISO 12870:2024](https://committee.iso.org/cms/live/live/en/sites/isoorg/contents/data/standard/07/59/75916.html) and [ISO 12312-1:2022](https://www.iso.org/obp/ui?_escaped_fragment_=iso%3Astd%3Aiso%3A12312%3A-1%3Aed-2%3Av1%3Aen) where relevant.

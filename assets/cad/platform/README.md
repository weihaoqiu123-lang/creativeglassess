# Crypto Glasses M modular family

The files in `out/` contain independent STEP front modules and paired temple
modules. The corresponding GLB files in `apps/web/public/models/platform/`
come from the same solids. Each front includes its own lens blanks, bridge,
nose contact, endpieces, hinges, flat tongues and spring bumps. Each temple
file contains matching blind sockets, outer shells, optional inlays and ear tips.

The shared M datum is `X = ±69, Y = 6, Z = -10 mm`. Temples enter along `+Z`.
The front tongue is 7 mm long and enters the temple socket along +Z. The
socket has 0.20 mm nominal CAD clearance and a top locking hole for the
spring bump. Depressing the bump by 1.65 mm clears the hole, allowing the
temple to slide off toward the ear. These are preliminary CAD dimensions,
not tooling tolerances, verified spring properties or tested durability.

Generate and check:

```powershell
uv run --no-project --python 3.12 --with build123d==0.13.0 python -m unittest test_interface.py test_catalog.py
uv run --no-project --python 3.12 --with build123d==0.13.0 python generate.py
```

The first family is adult M only. The 54–18 scale, front width and 145 mm
temple target are design references; optical fitting and hinge cycle testing
remain sample-stage work. See `docs/design/2026-12-10-eyewear-anatomy.md`.

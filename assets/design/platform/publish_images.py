"""Make lightweight website copies of the studio visualizations."""

from pathlib import Path
from PIL import Image

SOURCE = Path(__file__).resolve().parent
TARGET = SOURCE.parents[2] / "apps/web/public/collection/platform"
TARGET.mkdir(parents=True, exist_ok=True)

for style in ("square", "round", "btc", "doge", "shib", "bonk"):
    version = "v3" if style in ("doge", "shib", "bonk") else "v1"
    image = Image.open(SOURCE / f"{style}-studio-{version}.png").convert("RGB")
    image.thumbnail((1440, 960), Image.Resampling.LANCZOS)
    out = TARGET / f"{style}-{version}.webp"
    image.save(out, "WEBP", quality=89, method=6)
    print(f"{style}: {out.stat().st_size // 1024} KiB")

for style in ("silver", "amber", "btc"):
    image = Image.open(SOURCE / f"smoke-{style}-refined.png").convert("RGB")
    image.thumbnail((1440, 960), Image.Resampling.LANCZOS)
    out = TARGET / f"smoke-{style}.webp"
    image.save(out, "WEBP", quality=88, method=6)
    print(f"smoke-{style}: {out.stat().st_size // 1024} KiB")

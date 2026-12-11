#!/usr/bin/env python3
"""Regenerate Husk's icon set from one 1024x1024 logo PNG.

usage: uv run python tools/husk/make_icons.py [logo_1024.png]

Every raster file under resources/browserclaw/{icons,dmg-assets} gets a Husk
twin at the same relative path and the same pixel size under resources/husk/.
.icns files are built with iconutil and Assets.car with actool (Xcode). Source
art (.ai) is skipped. JSON/Markdown are copied as-is. With no logo argument a
placeholder is drawn: a white "H" on chrome-yellow #F5C518, rounded square.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]  # packages/browseros
SRC = ROOT / "resources" / "browserclaw"
DST = ROOT / "resources" / "husk"
YELLOW = (245, 197, 24, 255)
INK = (24, 24, 24, 255)


def placeholder_logo(size: int = 1024) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=size // 4.4, fill=YELLOW)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", int(size * 0.62), index=1)
    except OSError:
        font = ImageFont.load_default()
    box = d.textbbox((0, 0), "H", font=font)
    w, h = box[2] - box[0], box[3] - box[1]
    # H sits left of centre to leave room for the cursor at its lower right.
    x0 = (size - w) / 2 - size * 0.09
    y0 = (size - h) / 2
    d.text((x0 - box[0], y0 - box[1]), "H", font=font, fill=INK)
    # Classic mouse-pointer arrow, tip just right of the H's crossbar.
    s = size / 1024
    tip_x, tip_y = x0 + w + 46 * s, y0 + h * 0.40
    arrow = [(0, 0), (0, 300), (72, 236), (124, 352), (176, 329), (124, 215), (214, 212)]
    pts = [(tip_x + px * s, tip_y + py * s) for px, py in arrow]
    d.polygon(pts, fill=INK)
    return img


def dmg_background(w: int, h: int) -> Image.Image:
    img = Image.new("RGBA", (w, h), (250, 248, 240, 255))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", h // 9, index=1)
    except OSError:
        font = ImageFont.load_default()
    d.text((w // 2, int(h * 0.86)), "Drag Husk to Applications", font=font, fill=INK, anchor="mm")
    return img


def build_icns(logo: Image.Image, out: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / "icon.iconset"
        iconset.mkdir()
        for px in (16, 32, 128, 256, 512):
            logo.resize((px, px), Image.LANCZOS).save(iconset / f"icon_{px}x{px}.png")
            logo.resize((px * 2, px * 2), Image.LANCZOS).save(iconset / f"icon_{px}x{px}@2x.png")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out)], check=True)


def build_assets_car(xcassets: Path, out_dir: Path) -> None:
    subprocess.run(
        ["xcrun", "actool", str(xcassets), "--compile", str(out_dir), "--platform", "macosx",
         "--minimum-deployment-target", "12.0", "--app-icon", "AppIcon",
         "--output-partial-info-plist", "/dev/null"],
        check=True, capture_output=True,
    )


def main() -> None:
    logo = Image.open(sys.argv[1]).convert("RGBA") if len(sys.argv) > 1 else placeholder_logo()
    if DST.exists():
        shutil.rmtree(DST)
    deferred_car: list[Path] = []
    for src in sorted(SRC.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(SRC)
        out = DST / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        ext = src.suffix.lower()
        if ext in (".json", ".md"):
            shutil.copy2(src, out)
        elif ext == ".png":
            w, h = Image.open(src).size
            if "dmg-assets" in rel.parts:
                dmg_background(w, h).save(out)
            else:
                logo.resize((w, h), Image.LANCZOS).save(out)
        elif ext == ".ico":
            logo.save(out, sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
        elif ext == ".icns":
            build_icns(logo, out)
        elif ext == ".xpm":
            logo.resize((32, 32), Image.LANCZOS).convert("RGB").save(out.with_suffix(".png"))
            out.with_suffix(".png").rename(out)  # Linux only; not built in v1
        elif ext == ".svg":
            # Raster fallback wrapped in SVG until real vector art exists.
            png = out.with_suffix(".svg.png")
            logo.resize((512, 512), Image.LANCZOS).save(png)
            import base64
            data = base64.b64encode(png.read_bytes()).decode()
            png.unlink()
            out.write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
                f'<image width="512" height="512" href="data:image/png;base64,{data}"/></svg>\n'
            )
        elif ext == ".car":
            deferred_car.append(out)
        # .ai source art is intentionally not regenerated.
    for car in deferred_car:
        build_assets_car(car.parent / "Assets.xcassets", car.parent)
    print(f"husk icons written to {DST}")


if __name__ == "__main__":
    main()

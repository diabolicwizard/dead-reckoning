#!/usr/bin/env python3
"""Render Dead Reckoning print-sources/*.html templates to 300 DPI PNGs under ../print/."""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT.parent / "print"
OUT_DIR.mkdir(parents=True, exist_ok=True)

JOBS = [
    ("01-kampanya-dugum-haritasi.html", "01-kampanya-dugum-haritasi.png", 1750, 1334, 2),
    ("02-dedektif-dugumu-red-herring.html", "02-dedektif-dugumu-red-herring.png", 1750, 1190, 2),
    ("09-sayfa13-cenaze-davetiyesi.html", "09-sayfa13-cenaze-davetiyesi.png", 1344, 756, 2),
]


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for html_name, png_name, w, h, scale in JOBS:
            src = ROOT / html_name
            dst = OUT_DIR / png_name
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
            page.goto(src.as_uri(), wait_until="networkidle")
            page.evaluate("() => document.fonts.ready")
            page.screenshot(path=str(dst), full_page=False)
            page.close()
            # Tag PNG with 300 DPI metadata for print workflows
            with Image.open(dst) as im:
                im.save(dst, format="PNG", dpi=(300, 300), optimize=True)
            with Image.open(dst) as im:
                print(f"RENDERED {png_name:40} | {im.width}x{im.height} | {dst.stat().st_size/1024/1024:.2f} MB | dpi={im.info.get('dpi')}")
        browser.close()


if __name__ == "__main__":
    main()

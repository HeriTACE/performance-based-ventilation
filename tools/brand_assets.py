"""Make assets/: the HeriTACE logo, the EU emblem and the web fonts that build_guide.py embeds in the page.

Logo and emblem are the original images in deliverable D7.2 (visual identity), taken out with their transparency and
not modified. The fonts are the fallbacks of D3.5 for the licensed HeriTACE fonts: Poppins (headings) and Nunito Sans
(body), both SIL Open Font License, limited to Latin and the symbols the page uses. Run again when the page needs a
character that is not in SYMBOLS, or when D7.2 changes.

usage: python tools/brand_assets.py D7.2.pdf
Needs PyMuPDF and Pillow (only for this tool) and internet access to Google Fonts.
"""
import io
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import pymupdf
from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"
IMAGES = {"eu-funded.png": (5, (696, 155)), "heritace-logo.png": (2, (308, 108))}  # name: (page, size in pixels)
FONTS = {"poppins": "Poppins:wght@600", "nunitosans": "Nunito Sans:wght@400..700"}
SYMBOLS = "₂⁻≥≤†‡ᵃᵇᶜᵈᵉ≈–—…“”‘’→×✓−•ŠšŽž"
# Google serves WOFF2 only to a browser it recognises
AGENT = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/130.0 Safari/537.36"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30).read()


def main(pdf):
    ASSETS.mkdir(exist_ok=True)
    doc = pymupdf.open(pdf)
    for name, (page, size) in IMAGES.items():
        hits = [x for x in doc[page - 1].get_images() if (x[2], x[3]) == size]
        if len(hits) != 1:
            sys.exit(f"{name}: expected one image of {size} on page {page} of {pdf}, found {len(hits)}")
        xref, mask = hits[0][:2]
        im = Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB")
        im.putalpha(Image.open(io.BytesIO(doc.extract_image(mask)["image"])).convert("L"))
        im.save(ASSETS / name, optimize=True)
    latin = "".join(map(chr, [*range(0x20, 0x7F), *range(0xA0, 0x100)]))
    for name, family in FONTS.items():
        css = get("https://fonts.googleapis.com/css2?" + urllib.parse.urlencode({"family": family, "text": latin + SYMBOLS}))
        url = re.search(r"url\((\S+)\) format\('woff2'\)", css.decode())[1]
        (ASSETS / f"{name}.woff2").write_bytes(get(url))
        (ASSETS / f"{name}-OFL.txt").write_bytes(
            get(f"https://raw.githubusercontent.com/google/fonts/main/ofl/{name}/OFL.txt"))
    for f in sorted(ASSETS.iterdir()):
        print(f"{f.name:22s} {f.stat().st_size:7d} bytes")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

"""Turn the Illustrator exports in Assets/ into the theme's inline logo and favicon.

Run:  python3 -I tools/build_logo.py [logo.svg] [favicon.svg]
Defaults: Assets/ALSbyLogo_V2.svg and Assets/ALSbyFAV_V2.svg.
Header logo only:  python3 -I tools/build_logo.py --header Assets/ALSbyLogo_V3.svg
(writes assets/alsby-logo-header.svg; the favicon is left alone).
Afterwards crop the logo viewBox to its content (see crop_viewbox) and regenerate the PNGs.
"""
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'theme', 'alsby', 'assets')
HEADER = len(sys.argv) > 1 and sys.argv[1] == '--header'
if HEADER:
    sys.argv.pop(1)
logo_src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'Assets', 'ALSbyLogo_V2.svg')
fav_src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'Assets', 'ALSbyFAV_V2.svg')


def clean(src):
    body = src[src.index('<svg'):]
    body = re.sub(r'<!--.*?-->', '', body, flags=re.S)
    body = re.sub(r'<defs>.*?</defs>', '', body, flags=re.S)
    body = re.sub(r' id="[^"]*"', '', body)
    return body


def styles(src):
    """Map Illustrator classes (.st0 …) to their fill colours."""
    return dict(re.findall(r'\.(st\d+)\s*\{\s*fill:\s*([^;]+);', src))


# Logo: white fill = "ALS" text (recoloured by CSS), other fills keep their colour.
raw = open(logo_src).read()
fills = styles(raw)
logo = clean(raw)
for cls, fill in fills.items():
    if fill.lower() in ('#fff', '#ffffff'):
        logo = logo.replace('class="%s"' % cls, 'class="alsby-logo__text"')
    else:
        logo = logo.replace('class="%s"' % cls, 'fill="%s"' % fill)
logo = re.sub(r'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" viewBox="([^"]+)">',
              r'<svg class="alsby-logo" xmlns="http://www.w3.org/2000/svg" viewBox="\1" role="img" aria-label="Als By" focusable="false">', logo)
logo = re.sub(r'>\s+<', '><', logo).strip()
assert 'class="alsby-logo"' in logo and not re.search(r'class="st\d', logo)
open(os.path.join(ASSETS, 'alsby-logo-header.svg' if HEADER else 'alsby-logo.svg'), 'w').write(logo + '\n')
if HEADER:
    shutil.copy(logo_src, os.path.join(ASSETS, 'brand', os.path.basename(logo_src)))
    print('header logo written')
    sys.exit()

# Favicon: inline the fills, crop to the first <rect> (the badge).
raw = open(fav_src).read()
fav = clean(raw)
for cls, fill in styles(raw).items():
    fav = fav.replace('class="%s"' % cls, 'fill="%s"' % fill)
rect = re.search(r'<rect[^>]*x="([\d.]+)"[^>]*y="([\d.]+)"[^>]*width="([\d.]+)"[^>]*height="([\d.]+)"', fav)
if rect:
    fav = re.sub(r'viewBox="[^"]+"', 'viewBox="%s %s %s %s"' % rect.groups(), fav, count=1)
fav = re.sub(r' version="1.1"', '', fav)
fav = re.sub(r'>\s+<', '><', fav).strip()
open(os.path.join(ASSETS, 'favicon.svg'), 'w').write(fav + '\n')

brand = os.path.join(ASSETS, 'brand')
os.makedirs(brand, exist_ok=True)
shutil.copy(logo_src, os.path.join(brand, os.path.basename(logo_src)))
shutil.copy(fav_src, os.path.join(brand, os.path.basename(fav_src)))
print('logo + favicon written')

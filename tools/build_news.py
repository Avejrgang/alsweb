"""Convert Elementor news posts (phase 4) to blocks.

Run:  python3 -I tools/build_news.py
Reads backups/2026-11-20-phase4/<id>-elementor_data.json, writes content/posts/<id>.html
and content/posts/featured.tsv (post id -> first image id, for posts without a featured image).
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from elementor_linear import convert  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(ROOT, 'backups', '2026-11-20-phase4')
OUT = os.path.join(ROOT, 'content', 'posts')
os.makedirs(OUT, exist_ok=True)

todo, featured = [], []
for path in sorted(glob.glob(os.path.join(BACKUP, '*-elementor_data.json'))):
    pid = int(os.path.basename(path).split('-')[0])
    with open(path) as f:
        data = json.load(f)
    blocks, _ = convert(data)
    # News posts: section headings are h2 without anchors/size, keep them plain.
    blocks = [re.sub(r'<!-- wp:heading \{"anchor":"[^"]*","fontSize":"x-large"\} -->', '<!-- wp:heading -->', b) for b in blocks]
    blocks = [re.sub(r'<h2 id="[^"]*" class="wp-block-heading has-x-large-font-size">', '<h2 class="wp-block-heading">', b) for b in blocks]
    html = '\n\n'.join(blocks) + '\n'
    todo += ['%d: %s' % (pid, t) for t in re.findall(r'TODO: unconverted widget (\S+)', html)]
    img = re.search(r'"id":(\d+)', html)
    if img:
        featured.append('%d\t%s' % (pid, img.group(1)))
    with open(os.path.join(OUT, '%d.html' % pid), 'w') as f:
        f.write(html)
with open(os.path.join(OUT, 'featured.tsv'), 'w') as f:
    f.write('\n'.join(featured) + '\n')
print(len(glob.glob(os.path.join(OUT, '*.html'))), 'posts;', len(featured), 'with an image')
print('unconverted:', todo or 'none')

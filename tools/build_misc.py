"""Build Billetsalg (2000) and Foreninger (293).

Run:  python3 -I tools/build_misc.py   then   tools/apply_pages.sh 2000 293
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocks import card, card_grid, group, heading, icon_par, image, more_link, paragraph, raw_html  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(ROOT, 'backups', '2026-11-20-phase3b')
OUT = os.path.join(ROOT, 'content', 'pages')

with open(os.path.join(BACKUP, '2000-post_content.html')) as f:
    scripts = [s.replace('width=800', 'width=736') for s in re.findall(r'<script[^>]*></script>', f.read())]

pages = {}
pages[(2000, 'billetsalg')] = [
    paragraph('Køb billetter til Als By Events her. Betalingen foregår <br>sikkert via Conventus.', size='large', cls='page-lead'),
    group([image(3714, '/wp-content/uploads/2023/02/alsSE.png', 'Als Sport og Event logo', cls='page-org__logo', size='medium'),
           group([paragraph('Arrangør', size='small'), heading('Als Sport og Event', 2, 'large'),
                  paragraph('Vikingvej 6 · 9560 Hadsund')], layout={'type': 'flex', 'orientation': 'vertical'}, cls='page-org__text')],
          cls='page-org', layout={'type': 'flex', 'flexWrap': 'wrap', 'verticalAlignment': 'center'}),
] + [group([raw_html(s)], cls='page-embed page-ticket') for s in scripts]

pages[(293, 'foreninger')] = [
    paragraph('Foreningerne er hjertet i Als – her er nogle af dem, <br>du kan blive en del af.', size='large', cls='page-lead'),
    card_grid([
        card([image(3509, '/wp-content/uploads/2022/10/alsgym.jpg', 'Als Gymnastikforening', size='large', ratio='3/2'),
              heading('Als Gymnastikforening', 2, 'large'),
              paragraph('Gymnastik for alle! Følg med i, hvad der sker i foreningen i løbet af året, på Facebook.', size='small'),
              more_link('Als Gymnastikforening på Facebook', 'https://facebook.com/AlsGymnastikForening', True)]),
        card([image(3550, '/wp-content/uploads/2022/10/alsborger.jpg', 'Als Borgerforening', size='large', ratio='3/2'),
              heading('Als Borgerforening', 2, 'large'),
              paragraph('Samler byens borgere om mange aktiviteter – for eksempel forskønnelse af byen, flagallé, koncerter, Sct. Hans-bål og gå-banko.', size='small'),
              paragraph('Borgerforeningen driver desuden to campingpladser i havbakkerne med udsigt over Kattegat. <a href="https://alscamping.net/">Se campingpladserne</a>', size='small'),
              more_link('Se mere på Facebook', 'https://www.facebook.com/profile.php?id=100068287167205', True)]),
    ], min_width='20rem', align='wide'),
    group([icon_par('ph-plus'),
           group([heading('Mangler din forening?', 2, 'large'),
                  paragraph('Skriv til os, så kommer den med på siden.', size='small')],
                 layout={'type': 'flex', 'orientation': 'vertical'}, cls='page-callout__text'),
           more_link('Kontakt os', '/information/kontakt/')],
          cls='page-callout', align='wide', layout={'type': 'flex', 'flexWrap': 'wrap', 'verticalAlignment': 'center'}),
]

for (pid, slug), blocks in pages.items():
    with open(os.path.join(OUT, '%d-%s.html' % (pid, slug)), 'w') as f:
        f.write('\n\n'.join(blocks) + '\n')
    print(pid, slug, len(blocks))

"""Build block content for phase 3b pages (Om Byen, Fremtidsvisioner, Kontakt).

Run:  python3 -I tools/build_phase3b.py   then   tools/apply_pages.sh 104 309 73
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocks import group, heading, icon_par, more_link, paragraph, raw_html  # noqa: E402
from elementor_linear import convert  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(ROOT, 'backups', '2026-11-20-phase3b')
OUT = os.path.join(ROOT, 'content', 'pages')


def load(pid):
    with open(os.path.join(BACKUP, '%d-elementor_data.json' % pid)) as f:
        return json.load(f)


def lead(text):
    return paragraph(text, size='large', cls='page-lead')


def chips(toc):
    return paragraph(' '.join('<a href="#%s">%s</a>' % (a, t) for a, t in toc), cls='page-chips')


def sectioned(blocks):
    """Wrap each h2 and what follows it in a section group."""
    out, cur = [], None
    for b in blocks:
        if b.startswith('<!-- wp:heading {"anchor"'):
            if cur:
                out.append(group(cur, cls='page-section', tag='section'))
            cur = [b]
        elif cur is None:
            out.append(b)
        else:
            cur.append(b)
    if cur:
        out.append(group(cur, cls='page-section', tag='section'))
    return out


pages = {}

# Om Byen (104): first heading "Byen ved Guldkysten" (old Elementor page) is dropped; the lead carries the slogan.
blocks, toc = convert(load(104))
toc = [t for t in toc if t[0] != 'byen-ved-guldkysten']
blocks = [b for b in blocks if 'id="byen-ved-guldkysten"' not in b]
pages[(104, 'ombyen')] = [lead('Med havet som nabo – en lille, charmerende by i Himmerland mellem Kattegat og Mariager Fjord.'), chips(toc)] + sectioned(blocks)

# Fremtidsvisioner (309)
blocks, toc = convert(load(309))
note = group([icon_par('ph-info'),
              group([heading('Planen er fra 2017–2022', 2, 'large'),
                     paragraph('Udviklingsplanen beskriver arbejdet, som det så ud dengang. Vil du vide, hvor projekterne står i dag, så spørg <a href="https://www.facebook.com/Als-i-Aktion-507008789682593/">Als i Aktion</a>.', size='small')],
                    layout={'type': 'flex', 'orientation': 'vertical'}, cls='page-callout__text')],
             cls='page-callout', layout={'type': 'flex', 'flexWrap': 'wrap', 'verticalAlignment': 'center'})
pages[(309, 'fremtidsvisioner')] = [lead('Udviklingsplanen for Als – lavet af borgerne i Als i samarbejde med Mariagerfjord Kommune.'), note, chips(toc)] + sectioned(blocks)

# Kontakt (73)
osm = ('<iframe class="page-map" title="Kort over Als" loading="lazy" '
       'src="https://www.openstreetmap.org/export/embed.html?bbox=10.270%2C56.744%2C10.320%2C56.768&amp;layer=mapnik&amp;marker=56.7556%2C10.2943"></iframe>')
pages[(73, 'kontakt')] = [
    lead('Skriv til alsby.dk – vi sender din besked videre til rette vedkommende.'),
    group([heading('Send en besked', 2, 'x-large'),
           '<!-- wp:shortcode -->\n[contact-form-7 id="4155" title="Kontaktformular"]\n<!-- /wp:shortcode -->',
           paragraph('Vi videregiver ikke dine data til uvedkommende. Læs mere i <a href="/information/om-alsby-dk/">privatlivspolitikken</a>.', size='small')],
          cls='page-form'),
    group([heading('Find vej', 2, 'x-large'), raw_html(osm),
           more_link('Åbn kortet i fuld størrelse', 'https://www.openstreetmap.org/?mlat=56.7556&amp;mlon=10.2943#map=15/56.7556/10.2943', True)],
          cls='page-mapwrap'),
    group([group([paragraph('alsby.dk drives af', size='small'), heading('Als Sport og Event', 2, 'large'),
                  paragraph('v/Jan Gerts · Vikingvej 6 · 9560 Hadsund<br>CVR 39238837')],
                 layout={'type': 'flex', 'orientation': 'vertical'}, cls='page-org__text')],
          cls='page-org page-org--plain', layout={'type': 'flex', 'flexWrap': 'wrap', 'verticalAlignment': 'center'}),
]

# Population comes live from Statistics Denmark (shortcode in the theme).
pages[(104, 'ombyen')] = [b.replace('med 912 indbyggere (2024)', 'med [alsby_population] indbyggere (1. januar [alsby_population part="year"], <a href="https://www.statbank.dk/BY1">Danmarks Statistik</a>)') for b in pages[(104, 'ombyen')]]

for (pid, slug), blocks in pages.items():
    with open(os.path.join(OUT, '%d-%s.html' % (pid, slug)), 'w') as f:
        f.write('\n\n'.join(blocks) + '\n')
    print(pid, slug, len(blocks), 'top-level blocks')

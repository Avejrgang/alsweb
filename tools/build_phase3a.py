"""Build block content for the phase 3a pages from the Elementor backups.

Run:  python3 -I tools/build_phase3a.py
Writes content/pages/<id>-<slug>.html. Apply with tools/apply_pages.sh.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocks import (buttons, card, card_grid, details, group, heading, html_to_blocks, icon_par, image,  # noqa: E402
                    list_block, more_link, paragraph, raw_html)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(ROOT, 'backups', '2026-11-20-phase3a')
OUT = os.path.join(ROOT, 'content', 'pages')


def load(page_id):
    with open(os.path.join(BACKUP, '%d-elementor_data.json' % page_id)) as f:
        return json.load(f)


def widgets(data, kind=None):
    for e in data:
        if e.get('widgetType') and (kind is None or e['widgetType'] == kind):
            yield e
        yield from widgets(e.get('elements', []), kind)


def tabs(page_id, kind='tabs'):
    """Return [(title, html)] from the first tabs/accordion widget."""
    w = next(widgets(load(page_id), kind))
    return [(t['tab_title'].strip(), t.get('tab_content', '')) for t in w['settings']['tabs']]


def lead(text):
    return paragraph(text, size='large', cls='page-lead')


def drop_first_if_title(blocks, title):
    """Tab content often repeats the tab title as its first line."""
    if blocks and re.sub(r'<[^>]+>', '', blocks[0]).strip().lower().startswith(title.lower()[:10]) and len(re.sub(r'<[^>]+>|<!--.*?-->', '', blocks[0]).strip()) < 60:
        return blocks[1:]
    return blocks


def slugify(s):
    s = s.lower().replace('æ', 'ae').replace('ø', 'oe').replace('å', 'aa')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


pages = {}

# ---- Aviser (807) ----
def paper_row(name, desc, href):
    return group([icon_par('ph-newspaper-clipping'),
                  group([heading(name, 2, 'large'), paragraph(desc, size='small')], layout={'type': 'flex', 'orientation': 'vertical'}, cls='page-callout__text'),
                  more_link('Læs avisen', href, True)],
                 cls='page-callout', layout={'type': 'flex', 'flexWrap': 'wrap', 'verticalAlignment': 'center'})


pages[(807, 'aviser')] = [
    lead('Følg med i, hvad der sker i Als og omegn i de lokale aviser.'),
    group([paper_row('Fjordavisen', 'Lokalavis for Hadsund og omegn.', 'https://www.fjordavisen.nu/?Kid=211'),
           paper_row('Hadsund Folkeblad', 'Dagblad med nyheder fra Hadsund og omegn.', 'https://hadsundfolkeblad.dk/'),
           paper_row('Mariagerfjordposten', 'Lokale nyheder fra Hadsund-området.', 'https://mariagerfjordposten.dk/category/hadsund/')],
          cls='page-callout-list'),
]

# ---- Kalender (1056) ----
cal_script = next(widgets(load(1056), 'html'))['settings']['html'].strip()
pages[(1056, 'kalender')] = [
    lead('Als Bys kalender med arrangementer for borgere, <br>turister og andet godtfolk.'),
    paragraph('Har du et arrangement, der skal i kalenderen? <a href="/information/kontakt/">Send det via kontaktformularen</a>.'),
    group([raw_html(cal_script)], cls='page-embed'),
    group([icon_par('ph-soccer-ball'),
           group([heading('Kampe på Als Stadion', 2, 'large'),
                  paragraph('Se kampprogrammet for Als Stadion hos DBU Jylland.', size='small')], layout={'type': 'flex', 'orientation': 'vertical'}, cls='page-callout__text'),
           more_link('Kampprogram', 'https://www.dbujylland.dk/resultater/stadium/1320/kampprogram', True)],
          cls='page-callout', layout={'type': 'flex', 'flexWrap': 'wrap', 'verticalAlignment': 'center'}),
]

# Links (2189) was a test page – moved to trash 20/11.

# ---- Vandrestier i Als (1790) ----
pages[(1790, 'vandrestier-i-als')] = [
    lead('To afmærkede ruter gennem byen, ud langs kysten og op i bakkerne. <br>Se kortet, eller hent den udskriftsvenlige udgave med på turen.'),
    image(1797, '/wp-content/uploads/2019/08/vandrestier.jpg', 'Kort over vandrestierne i Als med en rød og en blå rute', cls='page-figure', size='full', link='/wp-content/uploads/2019/08/vandrestier.jpg'),
    buttons([('<i class="ph-bold ph-file-pdf" aria-hidden="true"></i> Hent kortet som PDF', '/wp-content/uploads/2021/03/vandrestier.pdf', None)]),
]
pages[(1790, 'vandrestier-i-als')][1] = pages[(1790, 'vandrestier-i-als')][1].replace('"sizeSlug":"full"', '"sizeSlug":"full","align":"wide"').replace('class="wp-block-image size-full', 'class="wp-block-image alignwide size-full')

# ---- Overnatning (759) ----
ov = dict(tabs(759))
kro = drop_first_if_title(html_to_blocks(ov['Als Kro']), 'Als Kro')
camp = drop_first_if_title(html_to_blocks(ov['Camping']), 'Als Havbakker Camping')
pages[(759, 'overnatning')] = [
    lead('Bo midt i byen på den gamle kro, eller tæt på <br>havet på campingpladserne.'),
    card_grid([
        card([icon_par('ph-bed'), heading('Als Kro', 2, 'x-large')] + kro + [more_link('Als Kro', 'https://www.alskro.dk/', True)]),
        card([icon_par('ph-tent'), heading('Als Havbakker Camping', 2, 'x-large')] + camp),
    ], min_width='22rem', align='wide'),
]

# ---- Nyttig Info (307) ----
acc = tabs(307, 'accordion')
icons = {'Akuthjælp og akutnumre': 'ph-first-aid', 'Hjertestarter i Als': 'ph-heartbeat', 'Regionsklinik Skelund': 'ph-stethoscope',
         'Als Fjernvarmeværk': 'ph-thermometer-hot', 'Als Vandværk': 'ph-drop', 'Genbrugsplads': 'ph-recycle', 'Mariagerfjord Kommune': 'ph-buildings'}
items = []
for title, body in acc:
    if title.startswith('ALARM'):
        continue
    blocks = html_to_blocks(body)
    if title == 'Hjertestarter i Als':
        # Map with the three AED locations (coordinates from OpenStreetMap, 26/11).
        aeds = [
            {'name': 'Als Hallen', 'addr': 'Vikingvej 6, Als', 'lat': 56.756087, 'lng': 10.286687},
            {'name': 'Købmanden (MENY)', 'addr': 'Hadsundvej 1, Als', 'lat': 56.754453, 'lng': 10.289202},
            {'name': 'Slagteren', 'addr': 'Als Slagteren', 'lat': 56.754794, 'lng': 10.285282},
        ]
        import html as _h
        mapdiv = raw_html('<div class="aed-map" role="region" aria-label="Kort over hjertestartere i Als" data-markers="%s"></div>'
                          % _h.escape(json.dumps(aeds, ensure_ascii=False), quote=True))
        blocks = [b for b in blocks if not b.startswith('<!-- wp:image')]  # photo removed 26/11
        at = next((i for i, b in enumerate(blocks) if b.startswith('<!-- wp:list')), 0) + 1
        blocks = blocks[:at] + [mapdiv] + blocks[at:]
    icon = icons.get(title, 'ph-info')
    items.append(details('<i class="ph %s" aria-hidden="true"></i> %s' % (icon, title), blocks, cls='page-details'))
pages[(307, 'nyttig-info')] = [
    lead('Akutnumre, hjertestartere, forsyning og kommunen – det praktiske om at bo i Als.'),
    group([paragraph('<i class="ph-bold ph-phone-call" aria-hidden="true"></i>', cls='page-alarm__icon'),
           group([heading('Ring 1-1-2', 2, 'x-large'),
                  paragraph('Ved akut alvorlig sygdom, ulykker og livstruende situationer.')], layout={'type': 'flex', 'orientation': 'vertical'})],
          cls='page-alarm', layout={'type': 'flex', 'flexWrap': 'nowrap', 'verticalAlignment': 'center'},
          extra={'backgroundColor': 'dark', 'textColor': 'base'}).replace('class="wp-block-group page-alarm"', 'class="wp-block-group page-alarm has-base-color has-dark-background-color has-text-color has-background"'),
    group(items, cls='page-details-list', layout={'type': 'default'}),
]

# ---- Institutioner (297) ----
inst = tabs(297)
inst_icons = {'Havbakkeskolen': 'ph-graduation-cap', 'SFO': 'ph-puzzle-piece', 'Børnehaven Kriblebo': 'ph-baby',
              'Dagplejen Baghaven': 'ph-house-line', 'Pasningstilbud Kommunen': 'ph-hand-heart',
              'Plejecentret Teglgården': 'ph-heart', 'Als Bibliotek': 'ph-books', 'Als Kirke': 'ph-church'}
sections = []
for title, body in inst:
    if title == 'Børnehaven Kriblebo':
        blocks = [paragraph('Korsbakken 9, Als<br>9560 Hadsund'), paragraph('Telefon: <a href="tel:+4597114120">97 11 41 20</a>'),
                  more_link('Se mere om børnehaven', 'https://havbakke.aula.dk/kontakt/bornehave', True)]
    else:
        blocks = drop_first_if_title(html_to_blocks(body), title)
        blocks = [b for b in blocks if not re.search(r'<p>\s*-\s*</p>', b)]
    sections.append(group([heading(title, 2, 'x-large', anchor=slugify(title))] + blocks, cls='page-section', tag='section'))
inst_chips = ' '.join('<a href="#%s">%s</a>' % (slugify(t), t) for t, _ in inst)
pages[(297, 'institutioner')] = [
    lead('Skole, pasning, pleje, bibliotek og kirke i Als.'),
    paragraph(inst_chips, cls='page-chips'),
] + sections

# ---- Oplevelser (299) ----
op = tabs(299)
chips = ' '.join('<a href="#%s">%s</a>' % (slugify(t), t) for t, _ in op)
sections = []
for title, body in op:
    blocks = drop_first_if_title(html_to_blocks(body), title)
    sections.append(group([heading(title, 2, 'x-large', anchor=slugify(title))] + blocks, cls='page-section', tag='section'))
pages[(299, 'oplevelser')] = [
    lead('Nyd den smukke natur, god mad på kroen, eller slå dig løs i Als Hallen.'),
    paragraph(chips, cls='page-chips'),
] + sections

# ---- Om alsby.dk (1645) ----
om = load(1645)
texts = [w['settings']['editor'] for w in widgets(om, 'text-editor')]
heads = [w['settings']['title'] for w in widgets(om, 'heading')]
om_blocks = [
    lead('Alsby.dk er Als Bys fælles hjemmeside.'),
]
org_box = group([image(3714, '/wp-content/uploads/2023/02/alsSE.png', 'Als Sport og Event logo', cls='page-org__logo', size='medium'),
           group([paragraph('Siden er oprettet af', size='small'), heading('Als Sport og Event', 2, 'large'),
                  paragraph('Vikingvej 6 · 9560 Hadsund<br>CVR 39238837')], layout={'type': 'flex', 'orientation': 'vertical'}, cls='page-org__text')],
          cls='page-org', layout={'type': 'flex', 'flexWrap': 'wrap', 'verticalAlignment': 'center'})
for h, t in zip(heads, texts[1:]):
    om_blocks += [heading(h, 2, 'x-large')] + html_to_blocks(t)
pages[(1645, 'om-alsby-dk')] = om_blocks + [org_box]  # organiser box last (26/11)

os.makedirs(OUT, exist_ok=True)
for (pid, slug), blocks in pages.items():
    with open(os.path.join(OUT, '%d-%s.html' % (pid, slug)), 'w') as f:
        f.write('\n\n'.join(blocks) + '\n')
    print(pid, slug, sum(len(b) for b in blocks), 'chars')

# ---- Tidy link labels left over from the old site ----
FIXES = {
    '>LINK TIL AKUTNUMRE<': '>Se akutnumre hos Mariagerfjord Kommune<',
    '>LINK TIL HJERTESTARTER.DK<': '>Find hjertestartere på hjertestarter.dk<',
    '>https://regionsklinikker.rn.dk/Regionsklinik-Skelund<': '>Regionsklinik Skelunds hjemmeside<',
    '>LINK til info<': '>Als Fjernvarmeværk på Krak<',
    '>https://www.mariagerfjord.dk/by-land-og-bolig/natur-vand-og-miljoe/drikkevand/drikkevand#als-vandvaerk-distributionsanlaeg-7d<': '>Als Vandværk hos Mariagerfjord Kommune<',
    '>Link til hjemmeside<': '>Genbrugspladser i Mariagerfjord Kommune<',
    '<!-- wp:paragraph -->\n<p>Hjemmeside</p>\n<!-- /wp:paragraph -->': '',
    # Dead links found in the link check 20/11 (new working addresses)
    'href="http://alskro.dk"': 'href="https://alskrobad.dk/"',
    'href="http://www.alskro.dk/"': 'href="https://alskrobad.dk/"',
    'href="https://www.alskro.dk/"': 'href="https://alskrobad.dk/"',
    'href="https://hadsundprovsti.dk/node/2025/"': 'href="https://www.alskirke.dk/"',
    'href="https://regionsklinikker.rn.dk/Regionsklinik-Skelund">Regionsklinik Skelunds hjemmeside<': 'href="https://regionsklinikker.rn.dk/">Regionsklinikker i Region Nordjylland<',
}
for name in os.listdir(OUT):
    path = os.path.join(OUT, name)
    with open(path) as f:
        s = f.read()
    for a, b in FIXES.items():
        s = s.replace(a, b)
    with open(path, 'w') as f:
        f.write(s)

"""Helpers for turning Elementor HTML into clean Gutenberg block markup.

Used by the page build scripts in tools/. Pure standard library.
"""
import html as _html
import json
import os
import re

BLOCK_TAGS = r'p|ul|ol|h[1-6]|figure|hr|table|div|blockquote'

# Links that were dead in the link check on 20/11-2026. The text stays, the link goes.
DEAD_LINKS = (
    'helberskov.eu', 'ibaghaven.dk', 'kaempemoeller-alsenge.dk',
    'visitmariagerfjord.dk/sites/default/files/asp/', 'cbmr.ku.dk/staff_overview', 'ikm.ku.dk/kontakt/ansatte',
    'pure.au.dk/portal/', 'rn.dk/sundhed/patient-i-region-nordjylland/coronavirus', 'mariagerfjord.dk/Vindmoeller',
)


def is_dead(href):
    return any(d in (href or '') for d in DEAD_LINKS)


def attrs(d):
    return (' ' + json.dumps(d, ensure_ascii=False, separators=(',', ':'))) if d else ''


def strip_inline(s):
    """Remove spans/fonts/styles and empty links; keep a, strong, em, br."""
    s = s.replace('\xa0', ' ').replace('&nbsp;', ' ')
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'</?(span|font|u)\b[^>]*>', '', s)
    s = re.sub(r'<b\b[^>]*>', '<strong>', s).replace('</b>', '</strong>')
    s = re.sub(r'<i\b(?![^>]*class="ph)[^>]*>', '<em>', s)
    s = re.sub(r'</i>', '</em>', s) if '<em>' in s else s
    s = re.sub(r'\s(style|class|id|data-[\w-]+|width|height)="[^"]*"', '', s)
    s = re.sub(r'<a\b([^>]*)>\s*</a>', '', s)
    s = re.sub(r'<strong>\s*</strong>', '', s)
    # Pick the href only, add rel for external targets.
    def link(m):
        href = re.search(r'href="([^"]*)"', m.group(1))
        href = href.group(1) if href else '#'
        href = href.replace('http://alsby.dk', '').replace('https://alsby.dk', '').replace('http://alsbylocal.local', '')
        return '<a href="%s">' % href
    s = re.sub(r'<a\b([^>]*)>', link, s)
    s = re.sub(r'<a href="([^"]*)">(.*?)</a>', lambda m: m.group(2) if is_dead(m.group(1)) else m.group(0), s, flags=re.S)
    return s.strip()


def autop(raw):
    """Split mixed HTML/plain text into a list of (tag, inner) blocks."""
    raw = raw.replace('\r', '')
    raw = re.sub(r'</?(div|section|article)\b[^>]*>', '\n\n', raw, flags=re.I)
    raw = re.sub(r'(<br\s*/?>\s*)+(?=\n\n|$)', '', raw)
    pat = re.compile(r'<(%s)\b[^>]*>.*?</\1>|<hr[^>]*/?>' % BLOCK_TAGS, flags=re.S | re.I)
    parts, pos = [], 0
    for m in pat.finditer(raw):
        parts += [raw[pos:m.start()], m.group(0)]
        pos = m.end()
    parts.append(raw[pos:])
    out = []
    for part in parts:
        if not part or not part.strip():
            continue
        m = re.match(r'<(%s)\b[^>]*>(.*)</\1>$' % BLOCK_TAGS, part.strip(), flags=re.S | re.I)
        if part.strip().lower().startswith('<hr'):
            continue
        if m:
            tag, inner = m.group(1).lower(), m.group(2)
            if tag in ('div', 'figure', 'blockquote'):
                out.extend(autop(inner))
            else:
                out.append((tag, inner))
        else:
            for para in re.split(r'\n\s*\n', part):
                para = para.strip()
                if para:
                    out.append(('p', para.replace('\n', '<br>')))
    return out


def paragraph(inner, cls=None, size=None):
    a = {}
    if cls:
        a['className'] = cls
    if size:
        a['fontSize'] = size
    classes = ' '.join(filter(None, [cls, size and 'has-%s-font-size' % size]))
    c = ' class="%s"' % classes if classes else ''
    return '<!-- wp:paragraph%s -->\n<p%s>%s</p>\n<!-- /wp:paragraph -->' % (attrs(a), c, inner)


def heading(text, level=2, size=None, cls=None, anchor=None):
    a = {}
    if level != 2:
        a['level'] = level
    if anchor:
        a['anchor'] = anchor
    if cls:
        a['className'] = cls
    if size:
        a['fontSize'] = size
    classes = ' '.join(filter(None, ['wp-block-heading', cls, size and 'has-%s-font-size' % size]))
    idattr = ' id="%s"' % anchor if anchor else ''
    return '<!-- wp:heading%s -->\n<h%d%s class="%s">%s</h%d>\n<!-- /wp:heading -->' % (attrs(a), level, idattr, classes, text, level)


def list_block(items, ordered=False, cls=None):
    a = {}
    if ordered:
        a['ordered'] = True
    if cls:
        a['className'] = cls
    tag = 'ol' if ordered else 'ul'
    c = ' '.join(filter(None, ['wp-block-list', cls]))
    lis = '\n\n'.join('<!-- wp:list-item -->\n<li>%s</li>\n<!-- /wp:list-item -->' % i for i in items)
    return '<!-- wp:list%s -->\n<%s class="%s">%s</%s>\n<!-- /wp:list -->' % (attrs(a), tag, c, lis, tag)


_ALT_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content', 'alt-texts.json')
try:
    with open(_ALT_FILE) as _f:
        ALT_TEXTS = {int(k): v for k, v in json.load(_f).items()}
except OSError:
    ALT_TEXTS = {}


def image(att_id, url, alt='', cls=None, size='large', link=None, ratio=None):
    alt = alt or ALT_TEXTS.get(att_id, '')
    a = {'id': att_id, 'sizeSlug': size, 'linkDestination': 'custom' if link else 'none'}
    if ratio:
        a['aspectRatio'] = ratio
        a['scale'] = 'cover'
    if cls:
        a['className'] = cls
    style = ' style="aspect-ratio:%s;object-fit:cover"' % ratio if ratio else ''
    img = '<img src="%s" alt="%s" class="wp-image-%d"%s/>' % (url, _html.escape(alt, quote=True), att_id, style)
    if link:
        img = '<a href="%s">%s</a>' % (link, img)
    c = ' '.join(filter(None, ['wp-block-image', 'size-' + size, cls]))
    return '<!-- wp:image%s -->\n<figure class="%s">%s</figure>\n<!-- /wp:image -->' % (attrs(a), c, img)


def html_to_blocks(raw, heading_base=3):
    """Convert Elementor rich text to a list of block strings."""
    blocks = []
    for tag, inner in autop(raw):
        if tag == 'table':
            t = re.sub(r'<(/?)(tbody|thead|tr|td|th)\b[^>]*>', r'<\1\2>', inner)
            t = re.sub(r'<(?!/?(tbody|thead|tr|td|th|strong|em|a|br)\b)[^>]+>', '', t)
            t = strip_inline(t)
            blocks.append('<!-- wp:table -->\n<figure class="wp-block-table"><table>%s</table></figure>\n<!-- /wp:table -->' % t)
            continue
        if tag in ('ul', 'ol'):
            items = [strip_inline(li) for li in re.findall(r'<li[^>]*>(.*?)</li>', inner, flags=re.S)]
            items = [i for i in items if i]
            if items:
                blocks.append(list_block(items, ordered=(tag == 'ol')))
            continue
        img = re.search(r'<img\b[^>]*>', inner)
        if img:
            src = re.search(r'src="([^"]+)"', img.group(0)).group(1)
            m = re.search(r'wp-image-(\d+)', img.group(0))
            alt = re.search(r'alt="([^"]*)"', img.group(0))
            src = re.sub(r'https?://(alsby\.dk|alsbylocal\.local)', '', src)
            src = re.sub(r'-\d+x\d+(\.\w+)$', r'\1', src)
            if m:
                blocks.append(image(int(m.group(1)), src, alt.group(1) if alt else ''))
            inner = re.sub(r'<a\b[^>]*>\s*<img\b[^>]*>\s*</a>|<img\b[^>]*>', '', inner)
        text = strip_inline(inner)
        text = re.sub(r'^(<br\s*/?>\s*)+|(<br\s*/?>\s*)+$', '', text).strip()
        if not re.sub(r'<[^>]+>', '', text).strip():
            continue
        solo = re.fullmatch(r'<strong>([^<]{2,60})</strong>:?', text)
        if solo and tag == 'p':
            blocks.append(heading(solo.group(1).strip().rstrip(':'), heading_base))
            continue
        num = re.match(r'(\d+)\.\s+(.*)', text, flags=re.S)
        if num and tag == 'p':
            if blocks and blocks[-1].startswith('<!-- wp:list {"ordered":true}'):
                prev = blocks.pop()
                items = re.findall(r'<li>(.*?)</li>', prev, flags=re.S) + [num.group(2)]
            else:
                items = [num.group(2)]
            blocks.append(list_block(items, ordered=True))
            continue
        if tag.startswith('h'):
            blocks.append(heading(re.sub(r'</?strong>', '', text), max(heading_base, int(tag[1]))))
        else:
            blocks.append(paragraph(text))
    return blocks


def group(inner_blocks, cls=None, tag='div', layout=None, align=None, style=None, extra=None):
    a = {}
    if tag != 'div':
        a['tagName'] = tag
    if align:
        a['align'] = align
    if cls:
        a['className'] = cls
    if style:
        a['style'] = style
    if extra:
        a.update(extra)
    a['layout'] = layout or {'type': 'default'}
    classes = ' '.join(filter(None, ['wp-block-group', align and 'align' + align, cls]))
    inner = '\n\n'.join(inner_blocks)
    return '<!-- wp:group%s -->\n<%s class="%s">%s</%s>\n<!-- /wp:group -->' % (attrs(a), tag, classes, inner, tag)


def details(summary, inner_blocks, cls=None, anchor=None):
    a = {}
    if cls:
        a['className'] = cls
    if anchor:
        a['anchor'] = anchor
    c = ' '.join(filter(None, ['wp-block-details', cls]))
    idattr = ' id="%s"' % anchor if anchor else ''
    inner = '\n\n'.join(inner_blocks)
    return '<!-- wp:details%s -->\n<details%s class="%s"><summary>%s</summary>%s</details>\n<!-- /wp:details -->' % (attrs(a), idattr, c, summary, inner)


def buttons(items):
    """items: list of (label, href, variant) where variant is None or 'outline'."""
    out = []
    for label, href, variant in items:
        a = {'className': 'is-style-outline'} if variant == 'outline' else {}
        c = ' is-style-outline' if variant == 'outline' else ''
        out.append('<!-- wp:button%s -->\n<div class="wp-block-button%s"><a class="wp-block-button__link wp-element-button" href="%s">%s</a></div>\n<!-- /wp:button -->' % (attrs(a), c, href, label))
    return '<!-- wp:buttons -->\n<div class="wp-block-buttons">%s</div>\n<!-- /wp:buttons -->' % '\n\n'.join(out)


def raw_html(code):
    return '<!-- wp:html -->\n%s\n<!-- /wp:html -->' % code


def card_grid(cards, min_width='18rem', cls='page-cards', align=None):
    return group(cards, cls=cls, align=align, layout={'type': 'grid', 'minimumColumnWidth': min_width},
                 style={'spacing': {'blockGap': 'var:preset|spacing|30'}})


def card(blocks, cls='page-card'):
    return group(blocks, cls=cls, layout={'type': 'flex', 'orientation': 'vertical'})


def icon_par(icon):
    return paragraph('<i class="ph %s" aria-hidden="true"></i>' % icon, cls='page-card__icon')


def more_link(label, href, external=False):
    arrow = 'ph-arrow-up-right' if external else 'ph-arrow-right'
    return paragraph('<a href="%s">%s <i class="ph-bold %s" aria-hidden="true"></i></a>' % (href, label, arrow), cls='fp-more')

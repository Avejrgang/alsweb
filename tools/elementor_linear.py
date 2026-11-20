"""Convert an Elementor page (widget tree) into a linear list of blocks.

Walks widgets in document order and maps each to core blocks. Consecutive
images become a gallery. Used for text-heavy pages and, later, news posts.
"""
import html as _html
import re

from blocks import (attrs, is_dead, details, heading, html_to_blocks, image, list_block, paragraph, raw_html,
                    strip_inline)

OVERRIDES = {'JENS JENSEN': 'Jens Jensen', 'HISTORIE ALS SOGN': 'Als sogns historie'}
SKIP = {'spacer', 'divider', 'menu-anchor', 'icon', 'social-icons', 'eael-post-grid'}


def nice_case(text):
    """'HISTORIE ALS SOGN' -> 'Historie Als sogn'; short acronyms stay."""
    t = ' '.join(_html.unescape(re.sub(r'<[^>]+>', '', text)).split())
    if t in OVERRIDES:
        return OVERRIDES[t]
    if t.isupper() and len(t) > 4:
        words = t.lower().split()
        keep = {'als', 'jkf', 'als sogn'}
        out = []
        for i, w in enumerate(words):
            if w in ('als', 'jkf', 'helberskov'):
                out.append(w.upper() if w == 'jkf' else w.capitalize())
            else:
                out.append(w.capitalize() if i == 0 else w)
        return ' '.join(out)
    return t


def slugify(s):
    s = s.lower().replace('æ', 'ae').replace('ø', 'oe').replace('å', 'aa')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def local(url):
    url = re.sub(r'https?://(alsby\.dk|alsbylocal\.local)', '', url or '')
    return re.sub(r'-\d+x\d+(\.\w+)$', r'\1', url)


def gallery(imgs, columns=3):
    inner = '\n\n'.join(image(i, u, a) for i, u, a in imgs)
    a = {'columns': columns, 'imageCrop': True, 'linkTo': 'none', 'sizeSlug': 'large', 'className': 'page-gallery'}
    return '<!-- wp:gallery%s -->\n<figure class="wp-block-gallery has-nested-images columns-%d is-cropped page-gallery">%s</figure>\n<!-- /wp:gallery -->' % (attrs(a), columns, inner)


def youtube(url):
    vid = re.search(r'(?:v=|youtu\.be/)([\w-]{11})', url)
    url = 'https://www.youtube.com/watch?v=%s' % vid.group(1) if vid else url
    a = {'url': url, 'type': 'video', 'providerNameSlug': 'youtube', 'responsive': True,
         'className': 'fp-rounded wp-embed-aspect-16-9 wp-has-aspect-ratio'}
    return ('<!-- wp:embed%s -->\n<figure class="wp-block-embed is-type-video is-provider-youtube wp-block-embed-youtube '
            'fp-rounded wp-embed-aspect-16-9 wp-has-aspect-ratio"><div class="wp-block-embed__wrapper">\n%s\n</div></figure>\n'
            '<!-- /wp:embed -->') % (attrs(a), url)


def walk(elements):
    for e in elements:
        if e.get('widgetType'):
            yield e
        yield from walk(e.get('elements', []))


def convert(data, headings=None):
    """Return (blocks, toc) where toc lists (anchor, title) of h2 headings."""
    blocks, toc, pending_imgs = [], [], []
    last_was_heading = False

    def flush():
        nonlocal pending_imgs
        if len(pending_imgs) == 1:
            i, u, a = pending_imgs[0]
            blocks.append(image(i, u, a, cls='page-figure'))
        elif pending_imgs:
            blocks.append(gallery(pending_imgs, 3 if len(pending_imgs) != 2 else 2))
        pending_imgs = []

    for w in walk(data):
        t, s = w['widgetType'], w.get('settings') or {}
        if not isinstance(s, dict) or t in SKIP:
            continue
        if t == 'image':
            img = s.get('image') or {}
            if img.get('id'):
                link = (s.get('link') or {}).get('url') if s.get('link_to') == 'custom' else None
                if is_dead(link):
                    link = None
                if link:
                    flush()
                    blocks.append(image(int(img['id']), local(img['url']), '', cls='page-figure', link=link))
                else:
                    pending_imgs.append((int(img['id']), local(img['url']), ''))
            last_was_heading = False
            continue
        if t in ('image-carousel', 'image-gallery'):
            for it in s.get('carousel') or s.get('wp_gallery') or []:
                if isinstance(it, dict) and it.get('id'):
                    pending_imgs.append((int(it['id']), local(it['url']), ''))
            continue
        flush()
        if t in ('heading', 'animated-headline'):
            title = nice_case(s.get('title', ''))
            if not title:
                continue
            link = (s.get('link') or {}).get('url')
            if link:
                # A linked heading is really a call to action.
                blocks.append(paragraph('<a href="%s">%s <i class="ph-bold ph-arrow-right" aria-hidden="true"></i></a>' % (local(link) or link, title), cls='fp-more'))
                last_was_heading = False
                continue
            if last_was_heading:
                blocks.append(heading(title, 3, 'large'))
            else:
                anchor = slugify(re.sub(r'<[^>]+>', '', title))
                toc.append((anchor, re.sub(r'<[^>]+>', '', title)))
                blocks.append(heading(title, 2, 'x-large', anchor=anchor))
            last_was_heading = True
            continue
        last_was_heading = False
        if t in ('text-editor', 'advanced-text-block'):
            blocks += html_to_blocks(s.get('editor') or s.get('content_description') or '')
        elif t == 'icon-list':
            items = [strip_inline(i.get('text', '')) for i in s.get('icon_list', []) if isinstance(i, dict) and i.get('text')]
            if items:
                blocks.append(list_block(items))
        elif t in ('tabs', 'accordion', 'toggle'):
            for it in s.get('tabs', []):
                blocks.append(details(_html.escape(it.get('tab_title', '').strip()), html_to_blocks(it.get('tab_content', '')), cls='page-details'))
        elif t == 'video':
            url = s.get('youtube_url') or ''
            if url:
                blocks.append(youtube(url))
        elif t == 'button':
            link = (s.get('link') or {}).get('url')
            if link and s.get('text'):
                blocks.append(paragraph('<a href="%s">%s</a>' % (local(link) or link, _html.escape(s['text'])), cls='fp-more'))
        elif t in ('pdfjs_viewer', 'pdf_viewer'):
            f = s.get('pdfjs_file') or s.get('pdf_file') or s.get('pdf_url') or {}
            url = local(f.get('url', ''))
            if url:
                name = _html.escape(url.rsplit('/', 1)[-1].replace('.cleaned', '').rsplit('.', 1)[0].replace('-', ' ').replace('_', ' '))
                a = {'href': url}
                if f.get('id'):
                    a['id'] = int(f['id'])
                blocks.append('<!-- wp:file%s -->\n<div class="wp-block-file"><a href="%s">%s (PDF)</a><a href="%s" class="wp-block-file__button wp-element-button" download>Hent</a></div>\n<!-- /wp:file -->' % (attrs(a), url, name, url))
        elif t == 'html':
            if s.get('html', '').strip():
                blocks.append(raw_html(s['html'].strip()))
        else:
            blocks.append('<!-- TODO: unconverted widget %s -->' % t)
    flush()
    return blocks, toc

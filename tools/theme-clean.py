#!/usr/bin/env python3
"""One time cleanup: turn the generated shopify/ theme into the hand maintained theme/ with readable editor settings.

Every generated section setting (h5, t12, i3...) becomes a named setting ("heading", "lead", "paragraph_1",
"button_1_label", "image_1") with a plain label, composite html defaults are split into their parts (kicker number
and text, heading lines, list item title and body, FAQ ticket number and question), Astro scoping attributes are
stripped, and button links move into the template JSON as url settings so they can be changed in the editor.
"""
import json, os, re, glob, shutil, html
from bs4 import BeautifulSoup, NavigableString, Comment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'shopify')
OUT = os.path.join(ROOT, 'theme')

NAMES = {
    'home-top': 'Home · Hero', 'home-2': 'Home · Intro marquee', 'home-box': 'Home · Lineup', 'home-file': 'Home · Polaroids',
    'home-list': 'Home · Deal and register', 'play-1': 'How to play · Hero', 'play-watch': 'How to play · Watch',
    'play-setup': 'How to play · Setup', 'play-modes': 'How to play · Modes', 'play-score': 'How to play · Scoring',
    'sb-1': 'Squarebody · Hero', 'sb-expansion': 'Squarebody · Expansion', 'sb-box': 'Squarebody · Booster',
    'sb-legacy': 'Squarebody · Legacy', 'sb-builds': 'Squarebody · Builds', 'sb-tag': 'Squarebody · Tailgate',
    'about-1': 'About · Story', 'about-2': 'About · Accuracy', 'about-3': 'About · Final call',
    'faq-1': 'FAQ · Hero', 'faq-2': 'FAQ · Tickets', 'faq-3': 'FAQ · Register',
    'nominate-1': 'Nominate · Hero', 'nominate-2': 'Nominate · Form', 'contact-1': 'Contact · Hero', 'contact-2': 'Contact · Form',
    'shipping-1': 'Shipping · Hero', 'shipping-2': 'Shipping · Details', 'correction-1': 'Correction · Hero',
    'correction-2': 'Correction · Form', 'shops-1': 'Shops · Hero', 'shops-2': 'Shops · Form',
    'rarity-1': 'Rarity · Hero', 'rarity-2': 'Rarity · Odds', 'notfound-1': '404 · Not found',
}
ROLE = {  # (tag, class hint) -> (id stem, label)
    'dl': ('kicker', 'Kicker'), 'lead': ('lead', 'Lead text'), 'h1': ('heading', 'Heading'), 'h2': ('heading', 'Heading'),
    'h3': ('subheading', 'Subheading'), 'p': ('paragraph', 'Paragraph'), 'li': ('item', 'List item'), 'dt': ('stat', 'Stat'),
    'dd': ('stat_label', 'Stat label'), 'figcaption': ('caption', 'Caption'), 'summary': ('question', 'Question'),
    'small': ('note', 'Small print'), 'a': ('button', 'Button'), 'button': ('button', 'Button'), 'label': ('field_label', 'Field label'),
    'th': ('column', 'Column heading'), 'td': ('cell', 'Table cell'), 'blockquote': ('quote', 'Quote'),
}
MASK = re.compile(r'^(<span class="mask"><span( class="red")?>(.*?)</span></span>\s*)+$', re.S)
MASK_LINE = re.compile(r'<span class="mask"><span( class="red")?>(.*?)</span></span>', re.S)
KICKER = re.compile(r'^<b>(.*?)</b>\s*(.*)$', re.S)
ITEM3 = re.compile(r'^<i>(.*?)</i><b>(.*?)</b><span>(.*)</span>$', re.S)
ITEM2 = re.compile(r'^<b>(.*?)</b><span>(.*)</span>$', re.S)
SPAN_B = re.compile(r'^<span><b>(.*?)</b>(.*)</span>$', re.S)
DYMO = re.compile(r'^<span>(.*?)</span><span class="dymo">(.*?)</span>$', re.S)
TICKET = re.compile(r'^<span class="stub">(.*?)<b>(.*?)</b></span><span class="q">(.*?)</span><span aria-hidden="true" class="pl">\+</span>$', re.S)
PLAIN_SPAN = re.compile(r'^<span>(.*)</span>$', re.S)
ASTRO = re.compile(r'\s*data-astro-cid-[a-z0-9]+=""')
INLINE_ONLY = re.compile(r'^(?:[^<]|<(?:/?(?:b|i|em|strong|u|a|span|small)\b[^>]*)>)*$', re.S)


def strip_astro(s):
    return ASTRO.sub('', s)


def inline_or_html(s):
    """inline_richtext takes bold/italic/links; anything else stays html."""
    s = strip_astro(s)
    if '<' not in s:
        return 'text' if len(s) <= 110 else 'textarea', html.unescape(s)
    if re.search(r'<(br|span|small)\b', s) or not INLINE_ONLY.match(s):
        return 'html', s
    return 'inline_richtext', s.replace('<b>', '<strong>').replace('</b>', '</strong>').replace('<i>', '<em>').replace('</i>', '</em>')


class Rewriter:
    def __init__(self, sid):
        self.sid = sid
        self.settings = []
        self.counts = {}
        self.urls = {}

    def key(self, stem):
        self.counts[stem] = self.counts.get(stem, 0) + 1
        n = self.counts[stem]
        return stem if n == 1 else f'{stem}_{n}'

    def add(self, kind, sid, label, default=None):
        s = {'type': kind, 'id': sid, 'label': label}
        if default is not None and kind not in ('image_picker', 'url'):
            s['default'] = default
        self.settings.append(s)
        return f'{{{{ section.settings.{sid} }}}}'

    def numbered(self, stem, label):
        k = self.key(stem)
        n = self.counts[stem]
        return k, (label if n == 1 else f'{label} {n}')


def rewrite_section(path):
    src = open(path, encoding='utf-8').read()
    body, rest = src.split('{% schema %}')
    schema = json.loads(rest.split('{% endschema %}')[0])
    ids = [s['id'] for s in schema['settings']]
    sid = os.path.basename(path)[:-7]
    if not ids or not re.match(r'[hti]\d+$', ids[0]):
        return None  # hand written section, copied as is
    soup = BeautifulSoup(body, 'html5lib')
    root = [c for c in soup.body.contents if not isinstance(c, NavigableString) or c.strip()]
    for el in soup.find_all(True):
        for a in list(el.attrs):
            if a.startswith('data-astro-cid'):
                del el.attrs[a]
    rw = Rewriter(sid)
    old = {s['id']: s for s in schema['settings']}
    img_n = 0
    # images
    for img in soup.find_all('img'):
        m = re.search(r'section\.settings\.(i\d+)', img.get('src', ''))
        if not m:
            continue
        img_n += 1
        k = f'image_{img_n}' if img_n > 1 else 'image'
        hint = old[m.group(1)]['label'].split('·')[-1].strip()
        rw.add('image_picker', k, f'Image{"" if img_n == 1 else " " + str(img_n)} ({hint})')
        img['src'] = img['src'].replace(f'section.settings.{m.group(1)}', f'section.settings.{k}')
    # text settings, in schema order
    for oid in ids:
        st = old[oid]
        if st['type'] == 'image_picker':
            continue
        node = soup.find(string=re.compile(r'\{\{ section\.settings\.' + oid + r' \}\}'))
        if node is None:
            continue
        el = node.parent
        tag = el.name
        cls = el.get('class') or []
        default = st.get('default', '')
        hint = 'dl' if 'dl' in cls else ('lead' if 'lead' in cls else tag)
        stem, label = ROLE.get(hint, ('text', 'Text'))
        if tag in ('a', 'button') and 'btn' not in cls and 'link' not in cls:
            stem, label = 'link', 'Link'
        d = strip_astro(default)

        def put(markup):
            node.replace_with(NavigableString(''))
            el.clear()
            el.append(BeautifulSoup(markup, 'html.parser'))

        if st['type'] == 'html':
            m = TICKET.match(d)
            if m:
                k, lab = rw.numbered('ticket', 'Ticket number')
                q, qlab = rw.numbered('question', 'Question')
                rw.add('text', k, lab, m.group(2)); rw.add('text', q, qlab, html.unescape(m.group(3)))
                put(f'<span class="stub">{m.group(1)}<b>{{{{ section.settings.{k} }}}}</b></span><span class="q">{{{{ section.settings.{q} }}}}</span><span aria-hidden="true" class="pl">+</span>')
                continue
            if MASK.match(d):
                lines = MASK_LINE.findall(d)
                out = ''
                for i, (red, text) in enumerate(lines, 1):
                    k = rw.key('heading_line')
                    k = f'heading_line_{i}'
                    rw.add('text', k, f'Heading line {i}', html.unescape(text))
                    out += f'{{% if section.settings.{k} != blank %}}<span class="mask"><span{red}>{{{{ section.settings.{k} }}}}</span></span>{{% endif %}}'
                if len(lines) < 3:
                    k = f'heading_line_{len(lines) + 1}'
                    rw.add('text', k, f'Heading line {len(lines) + 1} (optional)')
                    out += f'{{% if section.settings.{k} != blank %}}<span class="mask"><span>{{{{ section.settings.{k} }}}}</span></span>{{% endif %}}'
                put(out)
                continue
            m = ITEM3.match(d)
            if m:
                n = rw.counts.get('item', 0) + 1
                a, b, c = f'item_{n}_number', f'item_{n}_title', f'item_{n}_text'
                rw.key('item')
                kind, body_d = inline_or_html(m.group(3))
                rw.add('text', a, f'Item {n} number', m.group(1)); rw.add('text', b, f'Item {n} title', html.unescape(m.group(2))); rw.add(kind, c, f'Item {n} text', body_d)
                put(f'<i>{{{{ section.settings.{a} }}}}</i><b>{{{{ section.settings.{b} }}}}</b><span>{{{{ section.settings.{c} }}}}</span>')
                continue
            m = ITEM2.match(d)
            if m:
                n = rw.counts.get('item', 0) + 1
                rw.key('item')
                b, c = f'item_{n}_title', f'item_{n}_text'
                kind, body_d = inline_or_html(m.group(2))
                rw.add('text', b, f'Item {n} title', html.unescape(m.group(1))); rw.add(kind, c, f'Item {n} text', body_d)
                put(f'<b>{{{{ section.settings.{b} }}}}</b><span>{{{{ section.settings.{c} }}}}</span>')
                continue
            m = DYMO.match(d)
            if m:
                k, lab = rw.numbered('caption', 'Caption')
                t = f'{k}_tag'
                rw.add('text', k, lab, html.unescape(m.group(1))); rw.add('text', t, f'{lab} tag', html.unescape(m.group(2)))
                put(f'<span>{{{{ section.settings.{k} }}}}</span><span class="dymo">{{{{ section.settings.{t} }}}}</span>')
                continue
            m = SPAN_B.match(d)
            if m:
                k, lab = rw.numbered(stem, label)
                rw.add('text', f'{k}_bold', f'{lab} (bold part)', html.unescape(m.group(1))); rw.add('text', k, lab, html.unescape(m.group(2).strip()))
                put(f'<span><b>{{{{ section.settings.{k}_bold }}}}</b> {{{{ section.settings.{k} }}}}</span>')
                continue
            m = PLAIN_SPAN.match(d)
            if m and '<' not in m.group(1):
                k, lab = rw.numbered(stem, label)
                rw.add('text', k, lab, html.unescape(m.group(1)))
                put(f'<span>{{{{ section.settings.{k} }}}}</span>')
                continue
            m = KICKER.match(d)
            if m and 'dl' in cls:
                k, lab = rw.numbered('kicker', 'Kicker')
                rw.add('text', f'{k}_number', f'{lab} number', m.group(1)); rw.add('text', k, lab, html.unescape(m.group(2).strip()))
                put(f'<b>{{{{ section.settings.{k}_number }}}}</b> {{{{ section.settings.{k} }}}}')
                continue
            if m and 'dk-perk' in cls:
                rw.add('text', 'perk_bold', 'Perk (bold word)', m.group(1)); rw.add('text', 'perk', 'Perk text', html.unescape(m.group(2).strip()))
                put('<b>{{ section.settings.perk_bold }}</b>{{ section.settings.perk }}')
                continue
            kind, dd = inline_or_html(d)
            k, lab = rw.numbered(stem, label)
            rw.add(kind, k, lab, dd)
            put(f'{{{{ section.settings.{k} }}}}')
            continue
        # plain text / textarea
        if tag in ('a',) and 'btn' in cls:
            k, lab = rw.numbered('button', 'Button')
            rw.add('text', f'{k}_label', f'{lab} label', default)
            rw.add('url', f'{k}_link', f'{lab} link')
            href = el.get('href', '')
            if href and '{{' not in href:
                rw.urls[f'{k}_link'] = href
                el['href'] = f'{{{{ section.settings.{k}_link | default: "{href}" }}}}'
            node.replace_with(NavigableString(f' {{{{ section.settings.{k}_label }}}} '))
            continue
        if tag == 'button':
            k, lab = rw.numbered('button', 'Button')
            rw.add('text', f'{k}_label', f'{lab} label', default)
            node.replace_with(NavigableString(f' {{{{ section.settings.{k}_label }}}} '))
            continue
        if tag == 'dt':
            n = rw.counts.get('stat', 0) + 1
            rw.key('stat')
            rw.add('text', f'stat_{n}', f'Stat {n} value', default)
            node.replace_with(NavigableString(f'{{{{ section.settings.stat_{n} }}}}'))
            continue
        if tag == 'dd':
            n = rw.counts.get('stat', 0)
            n = max(n, 1)
            k = f'stat_{n}_label' if f'stat_{n}_label' not in [s['id'] for s in rw.settings] else rw.key('stat_label')
            rw.add(st['type'] if st['type'] in ('text', 'textarea') else 'text', k, f'Stat {n} label' if k.startswith('stat_') and k.endswith('_label') else 'Stat label', default)
            node.replace_with(NavigableString(f'{{{{ section.settings.{k} }}}}'))
            continue
        k, lab = rw.numbered(stem, label)
        rw.add(st['type'], k, lab, default)
        node.replace_with(NavigableString(f'{{{{ section.settings.{k} }}}}'))
    body_out = ''.join(str(c) for c in soup.body.contents)
    body_out = body_out.replace('&#39;', "'").replace('&quot;', '"')
    body_out = re.sub(r'\{\{ section\.settings\.(\w+) \| default: "([^"]*)" \}\}', r'{{ section.settings.\1 | default: "\2" }}', body_out)
    name = NAMES.get(sid, schema['name'])
    new_schema = {'name': name, 'settings': rw.settings, 'presets': [{'name': name}]}
    out = body_out.strip() + '\n\n{% schema %}\n' + json.dumps(new_schema, indent=2, ensure_ascii=False) + '\n{% endschema %}\n'
    return out, rw.urls


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    for d in ['assets', 'config', 'layout', 'locales', 'sections', 'snippets', 'templates', 'templates/customers']:
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    urls = {}
    for f in sorted(glob.glob(os.path.join(SRC, 'sections', '*.liquid'))):
        sid = os.path.basename(f)[:-7]
        r = rewrite_section(f)
        if r is None:
            shutil.copy(f, os.path.join(OUT, 'sections', os.path.basename(f)))
            continue
        out, u = r
        open(os.path.join(OUT, 'sections', os.path.basename(f)), 'w', encoding='utf-8').write(out)
        if u:
            urls[sid] = u
    # templates: carry over, inject url values
    for f in glob.glob(os.path.join(SRC, 'templates', '**', '*'), recursive=True):
        if not os.path.isfile(f):
            continue
        rel = os.path.relpath(f, os.path.join(SRC, 'templates'))
        dst = os.path.join(OUT, 'templates', rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if f.endswith('.json'):
            d = json.load(open(f))
            for key, sec in d['sections'].items():
                if sec['type'] in urls:
                    sec.setdefault('settings', {}).update(urls[sec['type']])
            json.dump(d, open(dst, 'w'), indent=2)
        else:
            shutil.copy(f, dst)
    for sub in ('assets', 'config', 'layout', 'locales', 'snippets'):
        for f in glob.glob(os.path.join(SRC, sub, '*')):
            if os.path.isfile(f):
                shutil.copy(f, os.path.join(OUT, sub, os.path.basename(f)))
    print('clean theme written to', OUT, 'url settings:', sum(len(v) for v in urls.values()))


if __name__ == '__main__':
    main()

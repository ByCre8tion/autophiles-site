#!/usr/bin/env python3
"""Port the built Astro demo (dist/) into a Shopify theme under shopify/.

Run `npm run build` first. Hand written Liquid in tools/shopify-src/ is copied over the generated files last.
Every heading, paragraph, list item, button label and image in a page section becomes a section setting with the
current copy as its default, so the client edits in the theme editor and nothing is hard coded.
"""
import json, os, re, shutil, glob, html
from bs4 import BeautifulSoup, NavigableString, Comment
RAW = []


def raw(s):
    RAW.append(s)
    return NavigableString(f'@@RAW{len(RAW) - 1}@@')


def unraw(s):
    return re.sub(r'@@RAW(\d+)@@', lambda m: RAW[int(m.group(1))], s)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, 'dist')
OUT = os.path.join(ROOT, 'shopify')
SRC = os.path.join(ROOT, 'tools', 'shopify-src')

ROUTES = {
    '/shop': '/collections/all', '/how-to-play': '/pages/how-to-play', '/about': '/pages/about', '/faq': '/pages/faq',
    '/squarebody': '/pages/squarebody', '/nominate-your-ride': '/pages/nominate-your-ride', '/contact': '/pages/contact',
    '/pre-order-shipping': '/pages/pre-order-shipping', '/card-correction': '/pages/card-correction', '/shops': '/pages/shops',
    '/rarity-and-odds': '/pages/rarity-and-odds', '/watch-and-play': '/pages/how-to-play#watch',
}
PAGE_SECTIONS = {}
INLINE_CSS = []
CSS_HOLD = []
PRODUCT_HANDLES = []
PAGES = {  # dist file -> (section prefix, template name)
    'index': ('home', 'index'), 'how-to-play': ('play', 'page.how-to-play'), 'squarebody': ('sb', 'page.squarebody'),
    'about': ('about', 'page.about'), 'faq': ('faq', 'page.faq'), 'nominate-your-ride': ('nominate', 'page.nominate-your-ride'),
    'contact': ('contact', 'page.contact'), 'pre-order-shipping': ('shipping', 'page.pre-order-shipping'),
    'card-correction': ('correction', 'page.card-correction'), 'shops': ('shops', 'page.shops'),
    'rarity-and-odds': ('rarity', 'page.rarity-and-odds'), '404': ('notfound', '404'),
}
TEXT_TAGS = {'h1', 'h2', 'h3', 'h4', 'h5', 'p', 'li', 'dt', 'dd', 'figcaption', 'blockquote', 'summary', 'label', 'legend', 'small', 'cite', 'th', 'td', 'button'}
INLINE_OK = {'b', 'i', 'em', 'strong', 'span', 'small', 'br', 'a', 'sup', 'sub', 'u', 's', 'mark', 'abbr', 'time', 'code', 'svg', 'path', 'circle', 'rect', 'line', 'polyline', 'g', 'use', 'defs', 'filter'}


def route(href):
    if not href or href.startswith(('http', '#', 'mailto', 'tel')):
        return href
    path, _, frag = href.partition('#')
    base = ROUTES.get(path.rstrip('/') or '/', path)
    return base + ('#' + frag if frag else '')


MISSING = {'car-modelt.jpg': 'r-bp-1973.jpg', 'car-supra.jpg': 'r-hand-gt.jpg'}


def asset_for(src):
    """Map a /media/... URL to a theme asset name."""
    if src.startswith('/media/gen/'):
        n = src.split('/')[-1]
        return MISSING.get(n, n) if os.path.exists(os.path.join(ROOT, 'public', 'media', 'gen', n)) or n in MISSING else n
    if src.startswith('/media/brand/'):
        return 'brand-' + src.split('/')[-1]
    if src.startswith('/media/'):
        return src.split('/')[-1]
    return None


# Images that live in Shopify Files (Content > Files) rather than theme assets, uploaded by hand from the admin.
FILES = {'r-bp-f40.jpg', 'r-bp-f40b.jpg', 'r-bp-f40c.jpg', 'r-bp-f40d.jpg', 'r-bp-ae86.jpg', 'r-bp-lincoln.jpg', 'r-gt-history.jpg'}


FILE_ALIAS = {'r-bp-f40.jpg': 'r-bp-f40d.jpg'}  # the Files copy that is current in the store


def liquid_asset(name):
    if name in FILES:
        return "{{ '%s' | file_url }}" % FILE_ALIAS.get(name, name)
    return "{{ '%s' | asset_url }}" % name


class Section:
    def __init__(self, sid, label):
        self.id, self.label = sid, label
        self.settings = []
        self.n = 0

    def add(self, kind, label, default, extra=None):
        self.n += 1
        key = f'{kind[0]}{self.n}'
        s = {'type': kind, 'id': key, 'label': label[:60]}
        if default is not None and kind != 'image_picker':
            s['default'] = default
        if extra:
            s.update(extra)
        self.settings.append(s)
        return key


def is_leaf(el):
    for d in el.descendants:
        if isinstance(d, NavigableString):
            continue
        if d.name in TEXT_TAGS or d.name in ('div', 'ul', 'ol', 'dl', 'section', 'form', 'input', 'select', 'textarea', 'img', 'picture', 'script', 'style'):
            return False
        if d.name not in INLINE_OK:
            return False
    return True


def label_for(el, text):
    t = re.sub(r'\s+', ' ', text).strip()
    return f'{el.name} · {t[:40]}' if t else el.name


def convert(section_tag, sec):
    # images first
    for img in section_tag.find_all('img'):
        src = img.get('src', '')
        a = asset_for(src)
        if not a:
            continue
        key = sec.add('image_picker', f'Image · {a}', None)
        alt = img.get('alt', '')
        img['src'] = f"{{% if section.settings.{key} %}}{{{{ section.settings.{key} | image_url: width: 1800 }}}}{{% else %}}{liquid_asset(a)}{{% endif %}}"
        if img.has_attr('srcset'):
            del img['srcset']
    for s in section_tag.find_all('source'):
        s.decompose()
    # demo forms become Shopify contact forms (submissions land in the store email)
    for form in section_tag.find_all('form', attrs={'data-form': True}):
        kind = form['data-form']
        for inp in form.find_all(['input', 'textarea', 'select']):
            if inp.get('type') == 'file':
                lab = inp.find_parent('label') or inp.find_previous_sibling('label')
                inp.decompose()
                if lab and lab.name == 'label' and not lab.find(['input', 'textarea', 'select']):
                    lab.decompose()
                continue
            if inp.get('type') in ('submit', 'button', 'hidden') or not inp.get('name'):
                continue
            inp['name'] = 'contact[%s]' % inp['name']
        ok = form.find(class_='ok')
        if ok:
            ok.replace_with(raw('{% if form.posted_successfully? %}<p class="ok" tabindex="-1">Sent. We will be in touch.</p>{% endif %}{{ form.errors | default_errors }}'))
        cls = ' '.join(form.get('class', []))
        open_tag = raw('{%% form \'contact\', class: \'%s\', id: \'form-%s\' %%}<input type="hidden" name="contact[form]" value="%s">' % (cls, kind, kind))
        form.insert(0, open_tag)
        form.append(raw('{% endform %}'))
        form.unwrap()
    for el in section_tag.find_all(['a', 'img', 'form']):
        if el.name == 'a' and el.has_attr('href'):
            el['href'] = route(el['href'])
        if el.name == 'form' and el.has_attr('action'):
            el['action'] = route(el['action'])
    # text: walk in document order, leaf text elements become settings
    for el in list(section_tag.find_all(list(TEXT_TAGS) + ['a'])):
        if el.name == 'a' and 'btn' not in (el.get('class') or []) and 'link' not in (el.get('class') or []):
            continue
        if el.find_parent('script'):
            continue
        if not is_leaf(el):
            continue
        inner = ''.join(str(c) for c in el.contents).strip()
        if not inner or '{{' in inner or '{%' in inner:
            continue
        plain = el.get_text(' ', strip=True)
        if not plain:
            continue
        has_tags = any(not isinstance(c, NavigableString) for c in el.contents)
        if has_tags:
            # keep svg icons as markup, only the text part becomes a setting
            if el.find('svg') and len(plain) < 80 and not el.find(['b', 'i', 'em', 'strong', 'span', 'small']):
                for c in el.contents:
                    if isinstance(c, NavigableString) and c.strip():
                        key = sec.add('text', label_for(el, c), c.strip())
                        c.replace_with(NavigableString(f' {{{{ section.settings.{key} }}}} '))
                continue
            key = sec.add('html', label_for(el, plain), inner)
            el.clear(); el.append(NavigableString(f'{{{{ section.settings.{key} }}}}'))
        else:
            kind = 'textarea' if len(plain) > 110 else 'text'
            key = sec.add(kind, label_for(el, plain), html.unescape(plain))
            el.clear(); el.append(NavigableString(f'{{{{ section.settings.{key} }}}}'))


def liquidify(s):
    # BeautifulSoup escapes { } nowhere, but it entity encodes quotes inside attribute values; undo for liquid tags
    s = re.sub(r"\{\{ '([^']+)' \| asset_url \}\}", lambda m: "{{ '%s' | asset_url }}" % m.group(1), s)
    s = s.replace('&#39;', "'").replace('&quot;', '"')
    return s


def port_page(name, prefix, template):
    soup = BeautifulSoup(open(os.path.join(DIST, name + '.html'), encoding='utf-8'), 'html5lib')
    raw_html = open(os.path.join(DIST, name + '.html'), encoding='utf-8').read()
    for css in re.findall(r'<style>(.*?)</style>', raw_html, re.S):
        css = re.sub(r'\[data-astro-cid-[a-z0-9]+\]', '', css)
        if css not in INLINE_CSS:
            INLINE_CSS.append(css)
    main = soup.find('main')
    sections = [c for c in main.find_all(recursive=False) if not isinstance(c, (NavigableString, Comment))]
    order, entries = [], {}
    PAGE_SECTIONS[name] = []
    for i, sec_tag in enumerate(sections, 1):
        sid = f'{prefix}-{sec_tag.get("id") or i}'.lower()
        sid = re.sub(r'[^a-z0-9-]', '-', sid)
        label = f'{prefix.capitalize()} {i} · {sec_tag.get("id") or sec_tag.get("class", [""])[0]}'
        sec = Section(sid, label)
        convert(sec_tag, sec)
        body = unraw(liquidify(str(sec_tag)))
        schema = {'name': label[:25], 'settings': sec.settings, 'presets': [{'name': label[:25]}]}
        out = body + '\n\n{% schema %}\n' + json.dumps(schema, indent=2, ensure_ascii=False) + '\n{% endschema %}\n'
        with open(os.path.join(OUT, 'sections', sid + '.liquid'), 'w', encoding='utf-8') as f:
            f.write(out)
        order.append(sid); entries[sid] = {'type': sid, 'settings': {}}
        PAGE_SECTIONS[name].append(sid)
    tpl = {'sections': entries, 'order': order}
    with open(os.path.join(OUT, 'templates', template + '.json'), 'w', encoding='utf-8') as f:
        json.dump(tpl, f, indent=2)
    return order


HEAD_EXTRA = """
  <link rel="icon" href="{% if settings.favicon %}{{ settings.favicon | image_url: width: 64 }}{% else %}{{ 'brand-icon-32.png' | asset_url }}{% endif %}">
  <link rel="stylesheet" href="{{ 'ap.css' | asset_url }}">
  <script>window.AP_MEDIA = {{ 'hero-cards.jpg' | asset_url | split: 'hero-cards.jpg' | first | json }}; document.documentElement.classList.add('js'); document.addEventListener('DOMContentLoaded', () => { document.querySelectorAll('[data-pump] .wheel[data-d]').forEach(w => { if (w.firstChild) return; const s = document.createElement('div'); s.className = 'strip'; s.dataset.d = w.dataset.d; s.innerHTML = Array.from({ length: 30 }, (_, i) => '<span>' + (i % 10) + '</span>').join(''); w.appendChild(s); }); }); if (!matchMedia('(prefers-reduced-motion: reduce)').matches) { document.documentElement.classList.add('pre'); setTimeout(() => document.documentElement.classList.remove('pre'), 3500); }</script>
  {{ content_for_header }}
"""
NAV_MAIN = '<a href="{{ routes.root_url }}"{% if request.path == "/" %} aria-current="page"{% endif %}><span>Home</span></a>{% for link in linklists[hmenu].links %}<a href="{{ link.url }}"{% if link.active %} aria-current="page"{% endif %}><span>{{ link.title }}</span></a>{% endfor %}'
NAV_SHEET = '<a class="big" href="{{ routes.root_url }}"><small>01</small>Home</a>{% for link in linklists[hmenu].links %}<a class="big" href="{{ link.url }}"><small>{{ forloop.index | plus: 1 | prepend: "0" | slice: -2, 2 }}</small>{{ link.title }}</a>{% endfor %}'
NAV_MORE = '{% for col in linklists[fmenu].links %}{% for link in col.links %}<a href="{{ link.url }}">{{ link.title }}</a>{% endfor %}{% endfor %}'
FOOT_COL = '{%% assign col = linklists[fmenu].links[%d] %%}{%% if col %%}<h3>{{ col.title }}</h3><ul>{%% for link in col.links %%}<li><a href="{{ link.url }}">{{ link.title }}</a></li>{%% endfor %%}</ul>{%% endif %%}'
POLICIES = '{% for policy in shop.policies %}{% if policy.body != blank %}<a href="{{ policy.url }}">{{ policy.title }}</a>{% endif %}{% endfor %}'


def port_layout():
    soup = BeautifulSoup(open(os.path.join(DIST, 'index.html'), encoding='utf-8'), 'html5lib')
    for t in soup.find_all(['script', 'link', 'style']):
        t.decompose()
    for m in soup.find_all('meta'):
        if m.get('name') in ('description', 'robots') or (m.get('property') or '').startswith('og:'):
            m.decompose()
    soup.find('title').string = '{{ page_title }}{% if page_title != shop.name %} | {{ shop.name }}{% endif %}'
    main = soup.find('main'); main.clear(); main.append(NavigableString('{{ content_for_layout }}'))
    body = soup.find('body'); body['class'] = ['template-{{ template.name }}']
    body.insert(0, raw("{% assign hmenu = settings.header_menu | default: 'ap-main' %}{% assign fmenu = settings.footer_menu | default: 'ap-footer' %}"))
    for el in soup.find_all('a'):
        if el.has_attr('href'):
            el['href'] = route(el['href'])
    for img in soup.find_all('img'):
        a = asset_for(img.get('src', ''))
        if a:
            img['src'] = liquid_asset(a)
    nav = soup.find('nav', class_='nav'); nav.clear(); nav.append(raw(NAV_MAIN))
    sheet = soup.find('nav', class_='sheet')
    for a in sheet.find_all('a', class_='big'):
        a.decompose()
    sheet.insert(0, raw(NAV_SHEET))
    more = sheet.find('div', class_='more'); more.clear(); more.append(raw(NAV_MORE))
    for c in soup.find_all(attrs={'data-cart-count': True}):
        c.clear(); c.append(NavigableString('{{ cart.item_count }}'))
    ann = soup.find('div', class_='announce')
    ann.find('span', class_='l').string = '{{ settings.announce }}'
    ann['data-short'] = '{{ settings.announce_short }}'
    for a in soup.find_all('a', class_='btn'):
        if 'Pre-order' in a.get_text():
            a['href'] = "{{ settings.cta_url | default: '/products/general-starter-deck' }}"
            a.string = '{{ settings.cta_label }}' if 'btn-sm' in a.get('class', []) else '{{ settings.cta_label_long }}'
    ftr = soup.find('footer')
    cols = ftr.find('div', class_='ftr-top').find_all('div', recursive=False)
    cols[0].find('p').string = '{{ settings.footer_blurb }}'
    for i, col in enumerate(cols[1:4]):
        col.clear(); col.append(raw(FOOT_COL % i))
    legal = ftr.find('div', class_='legal')
    pol = legal.find('nav'); pol.clear(); pol.append(raw(POLICIES))
    ps = legal.find_all('p'); ps[0].string = '{{ settings.legal }}'; ps[1].string = '© {{ "now" | date: "%Y" }} {{ shop.name }}'
    for a in ftr.find_all('a', href='#'):
        a['href'] = '{{ settings.instagram_url }}'
    soup.find('head').append(raw(HEAD_EXTRA))
    body.append(raw('<script src="{{ \'ap.js\' | asset_url }}" defer></script>\n'))
    out = unraw(liquidify(str(soup))).replace('&amp;', '&').replace('data-zero=""', '{% if cart.item_count == 0 %}data-zero{% endif %}')
    open(os.path.join(OUT, 'layout', 'theme.liquid'), 'w', encoding='utf-8').write(out)


def port_products():
    """Lift each demo product page's buy column extras and content sections into snippets/pdp-<handle>.liquid,
    so the Shopify product page matches the demo without metafields. part: 'buy' or 'body'."""
    for f in sorted(glob.glob(os.path.join(DIST, 'products', '*.html'))):
        handle = os.path.basename(f)[:-5]
        soup = BeautifulSoup(open(f, encoding='utf-8').read(), 'html5lib')
        main = soup.find('main')
        buy = main.select_one('.buy')
        parts = []
        for sel in ('p.lead', 'div.free', 'ul.bullets', 'dl.specs'):
            el = buy.select_one(sel)
            if el is not None:
                parts.append(el)
        body = [sec for sec in main.find_all('section', recursive=False) if 'pdp-cross' not in (sec.get('class') or [])]
        def fix(el):
            for a in el.find_all('a', href=True):
                a['href'] = route(a['href'])
            for img in el.find_all('img', src=True):
                n = asset_for(img['src'])
                if n:
                    img['src'] = raw(liquid_asset(n))
                for k in ('data-gen', 'srcset', 'fetchpriority'):
                    if k in img.attrs:
                        del img[k]
            for b in el.find_all(attrs={'data-add': True}):
                del b['data-add']
            return liquidify(unraw(str(el)))
        out = "{%- if part == 'buy' -%}\n" + '\n'.join(fix(x) for x in parts) + "\n{%- elsif part == 'body' -%}\n" + '\n'.join(fix(x) for x in body) + "\n{%- endif -%}\n"
        open(os.path.join(OUT, 'snippets', f'pdp-{handle}.liquid'), 'w', encoding='utf-8').write(out)
        PRODUCT_HANDLES.append(handle)


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    for d in ['assets', 'config', 'layout', 'locales', 'sections', 'snippets', 'templates', 'templates/customers']:
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    # ---- assets: css
    css = ''
    for f in sorted(glob.glob(os.path.join(DIST, '_astro', '*.css')), key=os.path.getsize, reverse=True):
        css += open(f, encoding='utf-8').read() + '\n'
    css = re.sub(r'url\(/_astro/([^)]+)\)', r'url(\1)', css)
    css = re.sub(r'url\(/media/gen/([^)]+)\)', r'url(\1)', css)
    css = re.sub(r'url\(/media/brand/([^)]+)\)', r'url(brand-\1)', css)
    css = re.sub(r'url\(/media/([^)]+)\)', r'url(\1)', css)
    CSS_HOLD.append(css)
    for f in glob.glob(os.path.join(DIST, '_astro', '*.woff2')):
        shutil.copy(f, os.path.join(OUT, 'assets', os.path.basename(f)))
    # ---- assets: media
    for f in glob.glob(os.path.join(ROOT, 'public', 'media', 'gen', '*')):
        shutil.copy(f, os.path.join(OUT, 'assets', os.path.basename(f)))
    for f in glob.glob(os.path.join(ROOT, 'public', 'media', 'brand', '*')):
        shutil.copy(f, os.path.join(OUT, 'assets', 'brand-' + os.path.basename(f)))
    for f in glob.glob(os.path.join(ROOT, 'public', 'media', '*.*')):
        shutil.copy(f, os.path.join(OUT, 'assets', os.path.basename(f)))
    port_layout()
    port_products()
    # ---- sections + templates
    for name, (prefix, template) in PAGES.items():
        if os.path.exists(os.path.join(DIST, name + '.html')):
            port_page(name, prefix, template)
    css_all = CSS_HOLD[0] + '\n/* page scoped styles (inlined by Astro) */\n' + '\n'.join(INLINE_CSS)
    css_all = re.sub(r'url\(/media/gen/([^)]+)\)', r'url(\1)', css_all)
    open(os.path.join(OUT, 'assets', 'ap.css'), 'w', encoding='utf-8').write(css_all)
    # ---- default page template: pick the section set by page handle, so no template assignment is needed
    cases = ''
    for name, secs in PAGE_SECTIONS.items():
        if name in ('index', '404'):
            continue
        cases += "{%% when '%s' %%}" % (name if name != 'how-to-play' else "how-to-play', 'watch-and-play") + ''.join("{%% section '%s' %%}" % x for x in secs)
    body = ("{% case page.handle %}" + cases + "{% else %}"
            '<section class="dk-sec dk-paper sub-hero"><div class="wrap" style="max-width:800px"><h1 class="h1">{{ page.title }}</h1><div class="lead rte" style="margin-top:24px">{{ page.content }}</div></div></section>'
            "{% endcase %}\n{% schema %}{ \"name\": \"Page\", \"settings\": [] }{% endschema %}\n")
    open(os.path.join(OUT, 'sections', 'main-page.liquid'), 'w', encoding='utf-8').write(body)
    disp = "{% case product.handle %}" + ''.join("{%% when '%s' %%}{%% render 'pdp-%s', part: part %%}" % (h, h) for h in PRODUCT_HANDLES) + "{% else %}{% assign nomatch = true %}{% endcase %}"
    open(os.path.join(OUT, 'snippets', 'pdp-content.liquid'), 'w', encoding='utf-8').write(disp + "\n")
    # ---- hand written files win
    for f in glob.glob(os.path.join(SRC, '**', '*'), recursive=True):
        if os.path.isfile(f):
            rel = os.path.relpath(f, SRC)
            os.makedirs(os.path.dirname(os.path.join(OUT, rel)), exist_ok=True)
            shutil.copy(f, os.path.join(OUT, rel))
    print('theme written to', OUT)


if __name__ == '__main__':
    main()

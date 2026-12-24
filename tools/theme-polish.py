#!/usr/bin/env python3
"""Second pass over theme/sections: plain section names, plain labels,
and a Show subheading toggle on every section that has a subheading.
Idempotent: safe to run again."""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'theme' / 'sections'

NAMES = {
    'home-top': 'Hero', 'home-2': 'Statement', 'home-file': 'Polaroid rows',
    'home-list': 'Deal yourself in', 'home-spotlight': 'Product spotlight',
    'home-grid': 'Product grid',
    'about-1': 'About story', 'about-2': 'Accuracy promise', 'about-3': 'Final call',
    'faq-1': 'FAQ hero', 'faq-2': 'FAQ tickets', 'faq-3': 'Register your deck',
    'contact-1': 'Contact hero', 'contact-2': 'Contact form',
    'correction-1': 'Card correction hero', 'correction-2': 'Card correction form',
    'nominate-1': 'Nominate hero', 'nominate-2': 'Nominate form',
    'shops-1': 'Shops hero', 'shops-2': 'Shops form',
    'shipping-1': 'Shipping hero', 'shipping-2': 'Shipping details',
    'rarity-1': 'Rarity hero', 'rarity-2': 'Rarity odds',
    'play-1': 'How to play hero', 'play-setup': 'Setup', 'play-modes': 'Game modes',
    'play-score': 'Scoring', 'play-watch': 'Watch and play',
    'sb-1': 'Squarebody hero', 'sb-expansion': 'Squarebody expansion',
    'sb-box': 'Squarebody booster', 'sb-builds': 'Squarebody builds',
    'sb-legacy': 'Squarebody legacy', 'sb-tag': 'Squarebody tailgate',
    'notfound-1': 'Not found',
    'product-story': 'Product story', 'product-sample': 'Sample card',
    'product-fineprint': 'Fine print', 'product-cross': 'More products',
    'main-product': 'Product details', 'apps': 'App blocks',
    'main-collection': 'Collection', 'main-cart': 'Cart', 'main-page': 'Page',
}

LABELS = {
    'Kicker number': 'Subheading number', 'Kicker': 'Subheading',
    'Kicker 2 number': 'Subheading 2 number', 'Kicker 2': 'Subheading 2',
    'Card kicker number': 'Card subheading number', 'Card kicker': 'Card subheading',
    'Available kicker': 'Available subheading', 'Coming later kicker': 'Coming later subheading',
    'Lead text': 'Body text', 'Lead': 'Body text',
    'Chip image 1 (Model T)': 'Image 1', 'Chip image 2 (Cybertruck)': 'Image 2',
    'Chip image 3 (table)': 'Image 3',
    'Shop button': 'Button label', 'Image': 'Image 1',
    'Button label': 'Button 1 label', 'Button link': 'Button 1 link',
    'Caption': 'Caption 1', 'Caption tag': 'Caption 1 tag',
    'Paragraph': 'Paragraph 1', 'Subheading': 'Subheading',
    'Stat 1 value': 'Stat 1 value',
}

# toggle wrappers: (number id, text id, toggle id, label)
KICKERS = [
    ('kicker_number', 'kicker', 'show_kicker', 'Show subheading'),
    ('num', 'kicker', 'show_kicker', 'Show subheading'),
    ('kicker_2_number', 'kicker_2', 'show_kicker_2', 'Show subheading 2'),
]

def relabel(st, has_image_2, has_button_2, has_caption_2, has_paragraph_2):
    lab = st.get('label')
    if not lab: return
    if lab == 'Image' and not has_image_2: return          # a lone image stays "Image"
    if lab in ('Button label', 'Button link') and not has_button_2: return
    if lab in ('Caption', 'Caption tag') and not has_caption_2: return
    if lab == 'Paragraph' and not has_paragraph_2: return
    if lab in LABELS: st['label'] = LABELS[lab]

def main():
    for f in sorted(ROOT.glob('*.liquid')):
        s = f.read_text()
        m = re.search(r'{% schema %}(.*?){% endschema %}', s, re.S)
        if not m: continue
        body = s[:m.start()]
        sch = json.loads(m.group(1))
        stem = f.stem
        changed = False

        # 1. section and preset names
        if stem in NAMES and sch.get('name') != NAMES[stem]:
            sch['name'] = NAMES[stem]; changed = True
        for p in sch.get('presets', []):
            if stem in NAMES and p.get('name') != NAMES[stem]:
                p['name'] = NAMES[stem]; changed = True

        # 2. labels
        labels = [x.get('label') for x in sch.get('settings', [])]
        ctx = ('Image 2' in labels, 'Button 2 label' in labels, 'Caption 2' in labels, 'Paragraph 2' in labels)
        before = json.dumps(sch['settings'])
        for st in sch.get('settings', []):
            relabel(st, *ctx)
        for b in sch.get('blocks', []):
            for st in b.get('settings', []):
                relabel(st, True, True, True, True)
        if json.dumps(sch['settings']) != before: changed = True

        # 3. show subheading toggles
        ids = [x.get('id') for x in sch.get('settings', [])]
        for nid, tid, sid, lab in KICKERS:
            if nid not in ids or tid not in ids or sid in ids: continue
            pat = re.compile(r'<p class="dl"[^>]*><b>{{ section\.settings\.' + nid + r' }}</b> {{ section\.settings\.' + tid + r' }}</p>')
            if not pat.search(body): continue
            body = pat.sub(lambda mm: '{% if section.settings.' + sid + ' %}' + mm.group(0) + '{% endif %}', body)
            i = ids.index(nid)
            sch['settings'].insert(i, {'type': 'checkbox', 'id': sid, 'label': lab, 'default': True})
            ids.insert(i, sid)
            changed = True

        if changed:
            f.write_text(body + '{% schema %}\n' + json.dumps(sch, indent=2, ensure_ascii=False) + '\n{% endschema %}\n')
            print('updated', stem)

if __name__ == '__main__':
    main()

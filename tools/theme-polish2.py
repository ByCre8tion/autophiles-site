#!/usr/bin/env python3
"""Third pass: one Heading field, no card-art image pickers, blank-safe
markup, form labels that say what they are, editable ghost words and
form titles. Idempotent."""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent / 'theme'
SEC = ROOT / 'sections'
TPL = ROOT / 'templates'

# image pickers that only ever held card artwork (part of the animation, not a photo slot)
CARD_ART = {
    'home-top': ['image_2', 'image_3', 'image_4'],
    'home-list': ['image', 'image_2', 'image_3', 'image_4', 'image_5', 'image_6'],
    'sb-box': ['image_5', 'image_6', 'image_7', 'image_8', 'image_9', 'image_10', 'image_11', 'image_12', 'image_13'],
}

FORM_LABELS = {
    'paragraph': 'Form subheading', 'heading_2': 'Form heading', 'paragraph_2': 'Form text',
    'field_label': 'Email field label', 'field_label_2': 'Phone field label',
    'note': 'Form number (small print)', 'button_label': 'Submit button label',
}
FORM_LABELS_FAQ3 = dict(FORM_LABELS, heading='Form heading')
CONTACT_LABELS = {
    'note': 'Form number, top right', 'note_2': 'Form number, bottom left', 'button_label': 'Submit button label',
}
FORM_TITLES = {'contact-2': 'Write the shop', 'correction-2': 'Correction slip', 'nominate-2': 'Vehicle file', 'shops-2': 'Wholesale interest'}
GHOSTS = {'home-list': 'Deal', 'home-top': 'Prove it', 'play-modes': 'Modes', 'play-watch': 'Watch', 'sb-box': '52 cards', 'sb-builds': '1973'}

LINE = r'{% if section\.settings\.heading_line_(\d) != blank %}<span class="mask"><span( class="red")?>{{ section\.settings\.heading_line_\d }}</span></span>{% endif %}'

def split_schema(s):
    m = re.search(r'{% schema %}(.*?){% endschema %}', s, re.S)
    return s[:m.start()], json.loads(m.group(1))

def join(body, sch):
    return body + '{% schema %}\n' + json.dumps(sch, indent=2, ensure_ascii=False) + '\n{% endschema %}\n'

def setting(sch, sid):
    for st in sch['settings']:
        if st.get('id') == sid: return st

def main():
    heading_map = {}   # stem -> (new id, [old ids]) for template migration
    for f in sorted(SEC.glob('*.liquid')):
        s = f.read_text(); stem = f.stem
        if '{% schema %}' not in s: continue
        body, sch = split_schema(s)
        ids = [x.get('id') for x in sch['settings']]
        orig = (body, json.dumps(sch))

        # 1. One Heading field (multi line) instead of Heading line 1..3
        if 'heading_line_1' in ids:
            lines = re.findall(LINE, body)
            red = any(r for _, r in lines)
            hid = 'heading' if 'heading' not in ids else 'heading_main'
            old_ids = [f'heading_line_{n}' for n, _ in lines]
            defaults = [setting(sch, i).get('default', '') for i in old_ids]
            if red:   # hero: last line is red
                black = [d for d, (_, r) in zip(defaults, lines) if not r]
                redv = [d for d, (_, r) in zip(defaults, lines) if r]
                new = [{'type': 'textarea', 'id': hid, 'label': 'Heading', 'default': '\n'.join(x for x in black if x), 'info': 'One line per row.'},
                       {'type': 'text', 'id': 'heading_red', 'label': 'Heading, red line', 'default': ' '.join(redv)}]
                render = ('{% assign hl = section.settings.' + hid + ' | strip | newline_to_br | split: "<br />" %}{% for l in hl %}{% if l != blank %}<span class="mask"><span>{{ l | strip }}</span></span>{% endif %}{% endfor %}'
                          '{% if section.settings.heading_red != blank %}<span class="mask"><span class="red">{{ section.settings.heading_red }}</span></span>{% endif %}')
                heading_map[stem] = (hid, old_ids[:-1], 'heading_red', old_ids[-1], dict(zip(old_ids, defaults)))
            else:
                new = [{'type': 'textarea', 'id': hid, 'label': 'Heading', 'default': '\n'.join(x for x in defaults if x), 'info': 'One line per row.'}]
                render = '{% assign hl = section.settings.' + hid + ' | strip | newline_to_br | split: "<br />" %}{% for l in hl %}{% if l != blank %}<span class="mask"><span>{{ l | strip }}</span></span>{% endif %}{% endfor %}'
                heading_map[stem] = (hid, old_ids, None, None, dict(zip(old_ids, defaults)))
            body = re.sub('(?:' + LINE + ')+', render, body, count=1)
            i = ids.index('heading_line_1')
            sch['settings'] = [x for x in sch['settings'] if x.get('id') not in old_ids]
            sch['settings'][i:i] = new
            ids = [x.get('id') for x in sch['settings']]

        # 2. Drop card-art pickers, keep the built in art
        for iid in CARD_ART.get(stem, []):
            pat = re.compile(r"{% if section\.settings\." + iid + r" %}{{ section\.settings\." + iid + r" \| image_url: width: \d+ }}{% else %}({{ '[^']+' \| asset_url }}){% endif %}")
            body = pat.sub(r'\1', body)
            sch['settings'] = [x for x in sch['settings'] if x.get('id') != iid]
        ids = [x.get('id') for x in sch['settings']]
        if stem == 'home-top':
            st = setting(sch, 'image')
            if st: st['label'] = 'Background photo'
        if stem in ('home-list',):
            pass

        # 3. Blank safe: an element that only holds one setting disappears with it
        def wrap(m):
            before = body[max(0, m.start() - 90):m.start()]
            if '{% if section.settings.' in before and '%}' in before[-4:]: return m.group(0)
            return '{% if section.settings.' + m.group(3) + ' != blank %}' + m.group(0) + '{% endif %}'
        body = re.sub(r'(<(p|b|small|span|h2|h3|dt|dd|li|i|figcaption)(?: [^>]*)?>)\{\{ section\.settings\.(\w+) \}\}(</\2>)', wrap, body)
        # buttons: label empty hides the whole button
        body = re.sub(r"(<a class=\"btn[^\"]*\" href=(?:'[^']*'|\"[^\"]*\")[^>]*> ?\{\{ section\.settings\.(\w+) \}\} ?<svg.*?</svg></a>)",
                      lambda m: m.group(0) if body[max(0, m.start() - 60):m.start()].rstrip().endswith('%}') else '{% if section.settings.' + m.group(2) + ' != blank %}' + m.group(1) + '{% endif %}', body)
        # perk: bold word and text each optional, whole line optional
        body = body.replace('<p class="dk-perk" data-hero=""><b>{{ section.settings.perk_bold }}</b>{{ section.settings.perk }}</p>',
                            '{% if section.settings.perk != blank or section.settings.perk_bold != blank %}<p class="dk-perk" data-hero="">{% if section.settings.perk_bold != blank %}<b>{{ section.settings.perk_bold }}</b>{% endif %}{{ section.settings.perk }}</p>{% endif %}')

        # 4. Form labels
        if stem in ('home-list', 'faq-3'):
            labels = FORM_LABELS_FAQ3 if stem == 'faq-3' else FORM_LABELS
            first = True
            for st in sch['settings']:
                if st.get('id') in labels:
                    st['label'] = labels[st['id']]
            # header line before the form fields
            k = ids.index('paragraph')
            if sch['settings'][k - 1].get('type') != 'header' or sch['settings'][k - 1].get('content') != 'Registration form':
                sch['settings'].insert(k, {'type': 'header', 'content': 'Registration form'})
        if stem in CONTACT_LABELS and False: pass
        if stem in FORM_TITLES:
            for st in sch['settings']:
                if st.get('id') in CONTACT_LABELS: st['label'] = CONTACT_LABELS[st['id']]
            if 'form_title' not in ids:
                body = body.replace('<div class="fh"><b>' + FORM_TITLES[stem] + '</b>', '<div class="fh"><b>{{ section.settings.form_title }}</b>')
                k = ids.index('note')
                sch['settings'][k:k] = [{'type': 'header', 'content': 'Form'}, {'type': 'text', 'id': 'form_title', 'label': 'Form title', 'default': FORM_TITLES[stem]}]
                ids = [x.get('id') for x in sch['settings']]

        # 5. Ghost word behind the section
        if stem in GHOSTS and 'ghost' not in ids:
            g = GHOSTS[stem]
            body = re.sub(r'(class="ghost[^"]*">)' + re.escape(g) + '<', r'\1{{ section.settings.ghost }}<', body, count=1)
            sch['settings'].append({'type': 'text', 'id': 'ghost', 'label': 'Big faded word behind the section', 'default': g})

        if (body, json.dumps(sch)) != orig:
            f.write_text(join(body, sch)); print('updated', stem)

    # 6. Templates: fold heading_line_* values into the new heading field
    for t in sorted(TPL.glob('*.json')):
        d = json.loads(t.read_text()); ch = False
        for sec in d.get('sections', {}).values():
            hm = heading_map.get(sec.get('type'))
            if not hm: continue
            st = sec.get('settings', {})
            hid, olds, rid, rold, dfl = hm
            if any(k in st for k in olds):
                vals = [st.pop(k) if k in st else dfl.get(k, '') for k in olds]
                st[hid] = '\n'.join(v for v in vals if v); ch = True
            if rold and rold in st: st[rid] = st.pop(rold); ch = True
            for k in list(st):
                if k.startswith('heading_line_'): st.pop(k); ch = True
        if ch: t.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n'); print('template', t.name)

if __name__ == '__main__':
    main()

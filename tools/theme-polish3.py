#!/usr/bin/env python3
"""Fourth pass: Show on desktop / Show on phones toggles on every content section. Idempotent."""
import json, re, pathlib
SEC = pathlib.Path(__file__).resolve().parent.parent / 'theme' / 'sections'
SKIP = {'header', 'footer', 'announcement-bar', 'apps', 'main-page', 'main-cart', 'main-password', 'main-search',
        'main-account', 'main-activate_account', 'main-addresses', 'main-article', 'main-blog', 'main-list-collections',
        'main-login', 'main-order', 'main-register', 'main-reset_password', 'main-product'}
SNIP = ("{%- unless section.settings.show_desktop -%}<style>@media(min-width:761px){#shopify-section-{{ section.id }}{display:none!important}}</style>{%- endunless -%}"
        "{%- unless section.settings.show_mobile -%}<style>@media(max-width:760px){#shopify-section-{{ section.id }}{display:none!important}}</style>{%- endunless -%}\n")
for f in sorted(SEC.glob('*.liquid')):
    if f.stem in SKIP: continue
    s = f.read_text()
    m = re.search(r'{% schema %}(.*?){% endschema %}', s, re.S)
    if not m: continue
    body, sch = s[:m.start()], json.loads(m.group(1))
    ids = [x.get('id') for x in sch.get('settings', [])]
    if 'show_mobile' in ids: continue
    sch['settings'] = [{'type': 'header', 'content': 'Where this section shows'},
                       {'type': 'checkbox', 'id': 'show_desktop', 'label': 'Show on desktop', 'default': True},
                       {'type': 'checkbox', 'id': 'show_mobile', 'label': 'Show on phones', 'default': True}] + sch['settings']
    f.write_text(SNIP + body + '{% schema %}\n' + json.dumps(sch, indent=2, ensure_ascii=False) + '\n{% endschema %}\n')
    print('toggles', f.stem)

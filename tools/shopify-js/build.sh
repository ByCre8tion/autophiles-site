#!/usr/bin/env bash
# Bundle the site scripts for Shopify with the local demo cart swapped for Shopify's AJAX cart.
set -e
cd "$(dirname "$0")/../.."
T=$(mktemp -d); cp src/scripts/*.js "$T/"
python3 - "$T" <<'PY'
import sys, re, os
t = sys.argv[1]; p = os.path.join(t, 'interactions.js'); s = open(p).read()
a = s.index('// ---------- Cart'); b = s.index('// ---------- Menu')
s = s[:a] + open('tools/shopify-js/cart.js').read() + '\n' + s[b:]
a2 = s.index("$$('form[data-form]')"); b2 = s.index('// Header over the photo hero'); s = s[:a2] + s[b2:]
s = s.replace("`/media/gen/${k}.jpg`", "(window.AP_MEDIA || '/media/gen/') + k + '.jpg'")
open(p, 'w').write(s)
for f in os.listdir(t):
    q = os.path.join(t, f); x = open(q).read().replace("`/media/gen/${k}.jpg`", "(window.AP_MEDIA || '/media/gen/') + k + '.jpg'").replace("'/media/gen/'", "(window.AP_MEDIA || '/media/gen/')")
    open(q, 'w').write(x)
open(os.path.join(t, 'entry.js'), 'w').write("import './interactions.js';\nimport './motion.js';\nimport './retro.js';\nimport './deck.js';\n")
PY
npx esbuild "$T/entry.js" --bundle --minify --format=iife --target=es2019 --outfile=shopify/assets/ap.js --alias:gsap=./node_modules/gsap --alias:lenis=./node_modules/lenis 2>&1 | tail -3
rm -rf "$T"

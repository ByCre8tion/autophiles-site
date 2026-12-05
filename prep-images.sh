#!/bin/bash
# Downloads the Higgsfield stand in photos and saves web sized sRGB JPEGs (about 250 KB each)
# into public/media/gen (source) and dist/media/gen (the built site). Run once before deploying.
# Uses curl and sips, both built into macOS. Skips files you already have.
cd "$(dirname "$0")"
mkdir -p public/media/gen dist/media/gen
CDN="https://d8j0ntlcm91z4.cloudfront.net/user_35tLGLYteZIKJz8NTX4aURcTw1k"
while IFS='|' read -r key id width; do
  [ -z "$key" ] && continue
  out="public/media/gen/$key.jpg"
  if [ ! -f "$out" ]; then
    tmp="$(mktemp -t ap).png"
    if curl -sfL "$CDN/$id.png" -o "$tmp"; then
      sips -m "/System/Library/ColorSync/Profiles/sRGB Profile.icc" -s format jpeg -s formatOptions 72 -Z "$width" "$tmp" --out "$out" >/dev/null && echo "saved $key"
    else echo "FAILED $key"; fi
    rm -f "$tmp"
  else echo "have  $key"; fi
  cp -f "$out" "dist/media/gen/$key.jpg" 2>/dev/null
done < images.txt
echo "Done."

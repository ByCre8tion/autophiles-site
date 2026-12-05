/* Runs in CI before the build. Downloads every Higgsfield stand in photo listed in images.txt
   (key|id|width) from the CDN and writes it as an sRGB JPEG to public/media/gen/<key>.jpg.
   Already present files are kept, so a real photo dropped in public/media/gen wins. */
import fs from 'node:fs/promises';
import sharp from 'sharp';
const CDN = 'https://d8j0ntlcm91z4.cloudfront.net/user_35tLGLYteZIKJz8NTX4aURcTw1k/';
const out = 'public/media/gen'; await fs.mkdir(out, { recursive: true });
const lines = (await fs.readFile('images.txt', 'utf8')).split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#'));
let ok = 0;
for (const line of lines) {
  const [k, id, w] = line.split('|');
  const file = `${out}/${k}.jpg`;
  if (await fs.stat(file).then(() => true, () => false)) { ok++; continue; }
  try {
    const r = await fetch(CDN + id + '.png'); if (!r.ok) throw new Error(r.status);
    await sharp(Buffer.from(await r.arrayBuffer())).resize({ width: +w || 1600, withoutEnlargement: true }).toColorspace('srgb').jpeg({ quality: 78, mozjpeg: true }).toFile(file);
    ok++; console.log('ok', k);
  } catch (e) { console.warn('skip', k, e.message); }
}
console.log(`${ok}/${lines.length} photos ready`);

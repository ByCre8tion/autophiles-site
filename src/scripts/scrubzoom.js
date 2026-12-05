// Pinned zoom section: the card grows to fill the screen, the camera pushes through the stills, then the card settles back.
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

const CDN = 'https://d8j0ntlcm91z4.cloudfront.net/user_35tLGLYteZIKJz8NTX4aURcTw1k/';
const load = k => new Promise(res => {
  const img = new Image(); img.decoding = 'async';
  img.onload = () => res(img);
  img.onerror = () => { const id = (window.AP_GEN || {})[k]; if (id && !img.dataset.fell) { img.dataset.fell = '1'; img.src = CDN + id + '.png'; } else res(null); };
  img.src = `/media/gen/${k}.jpg`;
});

export function scrubZoom(sec) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const canvas = sec.querySelector('canvas'), ctx = canvas.getContext('2d');
  const caps = sec.querySelectorAll('.scrub-caps li');
  const keys = JSON.parse(sec.dataset.stages || '[]');
  let imgs = [], prog = 0;
  // Each still pushes in from 1 to 1.45, and the next one crossfades in over the last fifth
  const drawImg = (img, zoom, alpha) => {
    if (!img) return;
    const W = canvas.width, H = canvas.height, s = Math.max(W / img.width, H / img.height) * zoom;
    ctx.globalAlpha = alpha; ctx.drawImage(img, (W - img.width * s) / 2, (H - img.height * s) / 2, img.width * s, img.height * s);
  };
  const draw = () => {
    const n = keys.length, f = Math.min(n - 1e-4, Math.max(0, prog) * n), i = Math.floor(f), t = f - i;
    ctx.globalAlpha = 1; ctx.fillStyle = '#2B2B2B'; ctx.fillRect(0, 0, canvas.width, canvas.height);
    drawImg(imgs[i], 1 + t * .45, 1);
    if (t > .8 && imgs[i + 1]) drawImg(imgs[i + 1], 1 + (t - .8) * .2, (t - .8) / .2);
    caps.forEach((c, k) => c.classList.toggle('on', k === i));
  };
  const size = () => { const r = canvas.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2); canvas.width = Math.round(r.width * d); canvas.height = Math.round(r.height * d); draw(); };
  Promise.all(keys.map(load)).then(r => { imgs = r; size(); });
  addEventListener('resize', size);
  if (reduce) return;

  gsap.registerPlugin(ScrollTrigger);
  const small = getComputedStyle(sec.querySelector('.scrub-card')).clipPath;
  const tl = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: sec, start: 'top top', end: '+=260%', pin: sec.querySelector('.scrub-pin'), scrub: .6, onUpdate: s => { prog = gsap.utils.clamp(0, 1, (s.progress - .18) / .64); draw(); } } });
  tl.fromTo(sec.querySelector('.scrub-card'), { clipPath: small }, { clipPath: 'inset(0% 0% 0% 0%)', duration: .2, ease: 'power2.inOut' }, 0)
    .to(sec.querySelector('.t1'), { xPercent: -60, opacity: 0, duration: .18 }, 0)
    .to(sec.querySelector('.t2'), { xPercent: 60, opacity: 0, duration: .18 }, 0)
    .to(sec.querySelector('.scrub-hint'), { opacity: 0, duration: .05 }, 0)
    .to([sec.querySelector('.scrub-caps'), sec.querySelector('.scrub-note')], { opacity: 1, duration: .05 }, .18)
    .to({}, { duration: .6 })
    .to([sec.querySelector('.scrub-caps'), sec.querySelector('.scrub-note')], { opacity: 0, duration: .05 }, .8)
    .to(sec.querySelector('.scrub-card'), { clipPath: small, duration: .2, ease: 'power2.inOut' }, .8)
    .to(sec.querySelector('.t1'), { xPercent: 0, opacity: 1, duration: .18 }, .82)
    .to(sec.querySelector('.t2'), { xPercent: 0, opacity: 1, duration: .18 }, .82);
}

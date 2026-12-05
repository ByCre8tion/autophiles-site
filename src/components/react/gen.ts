// Local stand in photo with a fallback to the Higgsfield CDN, same as Photo.astro
const CDN = 'https://d8j0ntlcm91z4.cloudfront.net/user_35tLGLYteZIKJz8NTX4aURcTw1k/';
export const genSrc = (k: string) => `/media/gen/${k}.jpg`;
export const genFallback = (img: HTMLImageElement) => {
  const k = img.dataset.gen; const id = k && (window as any).AP_GEN?.[k];
  if (id && !img.dataset.fell) { img.dataset.fell = '1'; img.src = CDN + id + '.png'; }
};

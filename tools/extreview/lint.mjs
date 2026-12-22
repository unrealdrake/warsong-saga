// stdin: {name: [{w, h, px: [0xRRGGBB or -1]}]} -> stdout: {name: [{orphan, jaggy, pillow, p_orphan, p_jaggy, p_banding}]}
import { lint } from './pxl/lint.ts';
import { Img } from './pxl/image.ts';
import { pack } from './pxl/color.ts';
import { lintImage } from './pixelize/lint.ts';
let s = ''; for await (const c of process.stdin) s += c;
const out = {};
for (const [name, frames] of Object.entries(JSON.parse(s))) out[name] = frames.map(({ w, h, px }) => {
  const img = new Img(w, h, Uint32Array.from(px, (v) => v < 0 ? 0 : pack(v >> 16, v >> 8 & 255, v & 255)));
  const rgba = new Uint8ClampedArray(w * h * 4);
  px.forEach((v, i) => { if (v >= 0) rgba.set([v >> 16, v >> 8 & 255, v & 255, 255], i * 4); });
  const a = lint(img), b = lintImage(rgba, w, h, ['orphan', 'jaggy', 'banding']), at = (r) => a.filter((f) => f.rule === r).flatMap((f) => f.at);
  const k = (r) => b.filter((f) => f.kind === r).map((f) => [f.x, f.y]);
  return { orphan: at('orphan'), jaggy: at('jaggy'), pillow: a.filter((f) => f.rule === 'pillow').length, p_orphan: k('orphan'), p_jaggy: k('jaggy'), p_banding: k('banding') };
});
console.log(JSON.stringify(out));

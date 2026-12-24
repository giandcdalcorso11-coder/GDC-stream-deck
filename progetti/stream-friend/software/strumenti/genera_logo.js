// Genera logo.h (bitmap 1 bit) dal logo SVG. Uso: node genera_logo.js
// Richiede playwright. Scrive ../stream_friend/logo.h
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const W = 240, H = Math.round(240 * 280 / 555);
(async () => {
  const svg = fs.readFileSync(path.join(__dirname, '../../immagini/logo_gdc_master.svg'), 'utf8')
    .replace(/currentColor/g, '#000').replace(/color:#[0-9A-Fa-f]+/, 'color:#000');
  const b = await chromium.launch(); const p = await b.newPage();
  const bits = await p.evaluate(async ([svg, W, H]) => {
    const im = new Image(); im.src = 'data:image/svg+xml;base64,' + btoa(svg); await im.decode();
    const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
    x.drawImage(im, 0, 0, W, H); const d = x.getImageData(0, 0, W, H).data; const out = [];
    for (let y = 0; y < H; y++) for (let bx = 0; bx < Math.ceil(W / 8); bx++) {
      let v = 0; for (let k = 0; k < 8; k++) { const px = bx * 8 + k; v = (v << 1) | (px < W && d[(y * W + px) * 4 + 3] > 127 ? 1 : 0); } out.push(v); }
    return out; }, [svg, W, H]);
  await b.close();
  let s = `// Generato da strumenti/genera_logo.js. Non modificare a mano.\n#pragma once\n#include <Arduino.h>\n#define LOGO_W ${W}\n#define LOGO_H ${H}\nconst uint8_t LOGO_BITMAP[] PROGMEM = {\n`;
  for (let i = 0; i < bits.length; i += 16) s += '  ' + bits.slice(i, i + 16).map(v => '0x' + v.toString(16).padStart(2, '0').toUpperCase()).join(', ') + ',\n';
  fs.writeFileSync(path.join(__dirname, '../stream_friend/logo.h'), s + '};\n'); console.log('logo', W, H, bits.length, 'byte');
})();

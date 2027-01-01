// Đóng gói toàn bộ game thành MỘT file HTML: mở bằng trình duyệt là chạy, không cần cài gì.
//   npm run build        => Tu-Quoc-Tranh-Hung.html
import { build } from 'esbuild';
import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
const root = path.join(import.meta.dirname, '..'), pub = path.join(root, 'public'), out = process.argv[2] || path.join(root, 'Tu-Quoc-Tranh-Hung.html');
const js = (await build({ entryPoints: [path.join(pub, 'js/main.js')], bundle: true, minify: true, format: 'esm', write: false, legalComments: 'none', alias: { three: path.join(pub, 'vendor/three.min.js') } })).outputFiles[0].text;
let fonts = await readFile(path.join(pub, 'css/fonts.css'), 'utf8');
for (const m of fonts.matchAll(/url\(\.\.\/(fonts\/[\w-]+\.woff2)\)/g)) fonts = fonts.replace(m[0], `url(data:font/woff2;base64,${(await readFile(path.join(pub, m[1]))).toString('base64')})`);
const css = (await readFile(path.join(pub, 'css/game.css'), 'utf8')).replace('@import url(./fonts.css);', () => fonts);
let html = await readFile(path.join(pub, 'index.html'), 'utf8');
html = html.replace(/<link rel="stylesheet"[^>]*>/, () => `<style>${css}</style>`).replace(/<script type="importmap">.*?<\/script>\n/, '')
  .replace(/<script type="module" src="[^"]*"><\/script>/, () => `<!-- three.js (c) 2010-2026 three.js authors, giấy phép MIT -->\n<script type="module">${js.replace(/<\/script/gi, '<\\/script')}</script>`);
await writeFile(out, html); console.log(path.basename(out), (html.length / 1024).toFixed(0) + ' KB');

// node shot.js page.html outDir width height [render from to fps] | [times...]
const { chromium } = require('playwright');
const [html, out, w, h, ...rest] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(`file://${html}?w=${w}&h=${h}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
  if (rest[0] === 'render') {
    const fps = +(rest[3] || 30), total = Math.round((await p.evaluate(() => window.DURATION)) * fps);
    const from = +(rest[1] || 0), to = Math.min(+(rest[2] || total), total);
    for (let i = from; i < to; i++) { await p.evaluate((t) => render(t), i / fps); await p.screenshot({ path: `${out}/f${String(i).padStart(5, '0')}.jpg`, quality: 92 }); }
    console.log('frames', from, to);
  } else {
    for (const t of rest) { await p.evaluate((t) => render(t), +t); await p.screenshot({ path: `${out}/${w}x${h}-${String(t).padStart(5, '0')}.jpg`, quality: 80 }); }
  }
  console.log('errors:', errs.length ? errs.slice(0, 5).join(' | ') : 'none');
  await b.close();
})();

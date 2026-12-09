const { chromium } = require('playwright');
const [html, out, fps] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(1000);
  const total = Math.round((await p.evaluate(() => window.DURATION)) * +fps);
  const from = +(process.argv[5] || 0), to = +(process.argv[6] || total);
  for (let i = from; i < Math.min(to, total); i++) {
    await p.evaluate((t) => render(t), i / +fps);
    await p.screenshot({ path: `${out}/f${String(i).padStart(5, '0')}.jpg`, quality: 92 });
  }
  console.log('frames', total);
  await b.close();
})();

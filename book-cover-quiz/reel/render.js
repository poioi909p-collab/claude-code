// 사용법: node reelshot.js <reel.html> <출력폴더> [sample]  — sample 이면 몇 장만
const { chromium } = require('playwright');
(async () => {
  const [, , file, out, mode] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.clock.install({ time: 0 });
  await p.clock.pauseAt(5000); // 실제 시간이 새지 않게 멈춰 두고 프레임마다 직접 넘김
  await p.goto('file://' + file);
  for (let i = 0; i < 200 && !(await p.evaluate(() => window.__ready === true)); i++) await new Promise(r => setTimeout(r, 100));
  const dur = await p.evaluate(() => window.__DURATION);
  await p.clock.runFor(1500); // 예열: 준비 단계에서 건 효과의 등장 연출을 미리 돌려 둠 (타임라인은 __start부터)
  await p.evaluate(() => window.__start());
  const N = Math.round(dur * 30);
  const want = mode === 'sample' ? new Set([20, 75, 150, 215, 260, 330, 400, 470, 560, 640, 700, 800, 840]) : null;
  const pat = [33, 33, 34];
  for (let f = 0; f < N; f++) {
    await p.clock.runFor(pat[f % 3]);
    if (!want || want.has(f)) await p.screenshot({ path: `${out}/f${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 94 });
  }
  console.log('frames', N, 'errors', errs);
  await b.close();
})();

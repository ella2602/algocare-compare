// 지운 라벨 위에 새 문구를 원래 라벨 서체 느낌으로 얹어 원본 해상도로 저장
const { chromium } = require('playwright');
const [,, dir, specJson] = process.argv;
const spec = JSON.parse(specJson);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 900, height: 1250 } });
  for (const s of spec) {
    const lines = s.lines.map((t, i) => `<div style="position:absolute;left:${s.x}px;top:${s.tops[i]}px;font-size:${i ? s.fs2 : s.fs1}px;font-weight:${i ? 700 : 500};letter-spacing:${i ? -0.07 : -0.05}em;color:${s.color};white-space:nowrap;line-height:1;transform:scaleX(${i ? .88 : .93});transform-origin:0 0">${t}</div>`).join('');
    require('fs').writeFileSync(`${dir}/_t.html`, `<html><head><link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css"></head>
      <body style="margin:0"><div style="position:relative;width:900px;height:1250px;background:url(file://${dir}/${s.k}_clean.png);font-family:Pretendard">
      <div style="position:absolute;inset:0;filter:blur(0.4px);opacity:.92;transform:rotate(${s.rot||2.2}deg);transform-origin:${s.x}px 780px">${lines}</div></div></body></html>`); await p.goto(`file://${dir}/_t.html`, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: `${dir}/${s.k}_${s.tag}.png`, clip: { x: 0, y: 0, width: 900, height: 1250 } });
  }
  await b.close();
})();

// 사용법: node tools/render.js <입력.html> <출력.pdf>   (gs-deck 폴더에서 실행, 인터넷 연결 필요: Pretendard 웹폰트)
const path = require('path'), { pathToFileURL } = require('url');
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  await p.goto(pathToFileURL(path.resolve(process.argv[2])).href, { waitUntil: 'networkidle' });
  await p.waitForSelector('body[data-fitted="1"]');
  await p.pdf({ path: process.argv[3], preferCSSPageSize: true, printBackground: true });
  await b.close();
})();

// usage: node render.js preview  -> preview/shot_XX.jpg (mid-frame of each shot)
//        node render.js full     -> pipes all frames to ffmpeg -> video_noaudio.mp4
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const mode = process.argv[2] || 'preview';
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 540, height: 960 } });
  page.on('console', m => console.log('page:', m.text()));
  page.on('pageerror', e => console.log('ERR', e.message));
  const path = require('path');
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.ttf': 'font/ttf' };
  await page.route('http://local.test/**', route => {
    const f = path.join(__dirname, new URL(route.request().url()).pathname);
    route.fulfill({ body: fs.readFileSync(f), contentType: types[path.extname(f)] || 'application/octet-stream' });
  });
  await page.goto('http://local.test/index.html');
  await page.evaluate(() => window.ready);
  const toBuf = d => Buffer.from(d.split(',')[1], 'base64');
  if (mode === 'preview') {
    fs.mkdirSync('preview', { recursive: true });
    const mids = await page.evaluate(() => (window.SHOTS_MID || []));
    const list = process.argv[3] ? process.argv[3].split(',').map(Number) : mids;
    for (let i = 0; i < list.length; i++) {
      const d = await page.evaluate(t => window.frameJPEG(t), list[i]);
      fs.writeFileSync(`preview/p_${String(i).padStart(2, '0')}.jpg`, toBuf(d));
    }
  } else {
    const fps = 30, dur = await page.evaluate(() => window.DURATION), n = Math.round(dur * fps);
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', 'video_noaudio.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < n; f++) {
      const d = await page.evaluate(t => window.frameJPEG(t), f / fps);
      if (!ff.stdin.write(toBuf(d))) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 150 === 0) fs.appendFileSync('progress.log', `frame ${f} / ${n}\n`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await browser.close();
})();

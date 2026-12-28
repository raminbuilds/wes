// Run against an already generated, standalone page. No external sites or system clipboard.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require('playwright');
const file = pathToFileURL(path.resolve(process.argv[2] || '_preview', 'index.html')).href;
const out = process.env.WES_CAPTURE_DIR;
const options = {headless:true, args:['--mute-audio']};
if (process.platform === 'darwin' && !fs.existsSync(chromium.executablePath())) options.channel = 'chrome';

(async () => {
  const browser = await chromium.launch(options);
  try {
    for (const width of [1440, 960, 768, 390, 320]) {
      const mobile = width < 600;
      const page = await browser.newPage({viewport:{width,height:900}, hasTouch:mobile,
        reducedMotion:mobile ? 'reduce' : 'no-preference'});
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.addInitScript(() => {
        Object.defineProperty(navigator, 'clipboard', {
          value:{writeText:async text => {window.copied = text;}}
        });
      });
      page.setDefaultTimeout(6000);
      await page.goto(file);
      const checkFit = async () => assert.ok(await page.evaluate(() =>
        document.documentElement.scrollWidth <= innerWidth+1), 'Horizontal overflow at '+width);
      await checkFit();
      assert.equal(await page.locator('.download').getAttribute('href'),
        await page.locator('article a[download]').first().getAttribute('href'));
      if (out) await page.screenshot({path:path.join(out,'site-'+width+'.png'),fullPage:true});
      if (width === 1440 || width === 390) {
        for (const btn of await page.locator('.tabs button').all()) {
          await btn.click();
          const key = await btn.getAttribute('data-img');
          await page.locator('#screen').evaluate(el=>el.decode());
          assert.equal(await page.locator('#screen').getAttribute('src').then(src=>src.split('/').pop()),key+'.png');
        }
        await page.locator('.zoom').click();
        await page.locator('dialog[open]').waitFor();
        await page.keyboard.press('ArrowRight');
        assert.equal(await page.locator('dialog strong').innerText(),'Standards');
        await page.locator('.prev').click();
        assert.equal(await page.locator('dialog strong').innerText(),'Notes');
        await page.keyboard.press('Escape');
        assert.equal(await page.locator('dialog').isVisible(),false);
        if (mobile) {
          const cdp = await page.context().newCDPSession(page);
          await page.locator('#screen').evaluate(el=>el.scrollIntoView({block:'center'}));
          const box = await page.locator('#screen').boundingBox();
          const touch = (type, x) => cdp.send('Input.dispatchTouchEvent',{type,
            touchPoints:x ? [{x, y:box.y+50}] : []});
          await touch('touchStart',275);
          await touch('touchMove',120);
          await touch('touchEnd');
          await page.locator('[data-img="standards"][aria-pressed="true"]').waitFor();
        }
        for (const btn of await page.locator('[data-audio]').all()) {
          await btn.click();
          const track = await btn.getAttribute('data-audio');
          await page.waitForFunction(track=>{
            const a = document.querySelector('audio');
            return a.currentSrc.endsWith(track) && Number.isFinite(a.duration);
          },track);
          await page.locator('.transport').click();
          await page.waitForFunction(()=>!document.querySelector('audio').paused && document.querySelector('audio').currentTime>0);
          assert.equal(await page.locator('.record').evaluate(el=>getComputedStyle(el).animationName), mobile?'none':'turn');
          await page.locator('.scrub input').press('End');
          await page.waitForFunction(()=>document.querySelector('audio').ended || document.querySelector('audio').currentTime>5);
          await page.locator('audio').evaluate(a=>a.pause());
        }
        const first = page.locator('article').first();
        await first.locator('summary').click();
        await first.locator('.copy').click();
        assert.equal(await page.evaluate(()=>window.copied),await first.locator('code').innerText());
        await page.locator('.support summary').click();
        await checkFit();
      }
      assert.deepEqual(errors,[]);
      await page.close();
      console.log('Passed at',width,'px');
    }
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});

const { chromium } = require('playwright');
const assert = require('node:assert/strict');
(async () => {
  const browser = await chromium.launch();
  const base=process.env.TEST_URL || 'http://127.0.0.1:4173/';
  for (const [width,height] of [[1440,1000],[390,844],[320,720]]) {
    const page = await browser.newPage({viewport:{width,height}});
    const errors = [];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('response',r=>{if(r.status() >= 400) errors.push(r.status()+' '+r.url())});
    for (const path of ['', 'headlines.html','open-mic.html','archive.html','sources.html','site-map.html']) {
      const response=await page.goto(base+path);
      assert.equal(response.status(),200);
      assert.equal(await page.locator('h1').count(),1);
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), width+' overflow '+path);
    }
    await page.goto(base);
    assert.equal(await page.locator('[data-clipping]').count(),3);
    assert(await page.locator('.poster').evaluate(img=>img.complete && img.naturalWidth>0));
    if(width!==320 && process.env.SCREENSHOTS) await page.screenshot({path:process.env.SCREENSHOTS+'/straddie-'+width+'.png',fullPage:true});
    await page.getByRole('link',{name:'Browse all clippings'}).click();
    assert.equal(await page.locator('[data-clipping]:visible').count(),8);
    await page.getByRole('searchbox').fill('biscuit');
    assert.equal(await page.locator('[data-clipping]:visible').count(),1);
    await page.getByLabel('Category').selectOption('Nature');
    assert(await page.getByText('No clippings match.').isVisible());
    await page.getByRole('button',{name:'Clear'}).click();
    await page.waitForFunction(()=>document.querySelector('#results').textContent==='8 reviewed clippings');
    await page.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'Archive'}).click();
    await page.locator('summary').first().click();
    assert.equal(await page.locator('details[open] [data-clipping]').count(),2);
    await page.getByRole('navigation',{name:'Main navigation'}).getByRole('link',{name:'Host a round'}).click();
    await page.getByRole('button',{name:'New pair'}).click();
    assert(await page.getByText('Island ferry timetable nominated for best supporting character.').isVisible());
    await page.clock.install();
    await page.getByRole('button',{name:'Start 30 seconds'}).click();
    await page.clock.fastForward(31000);
    assert(await page.getByText('Time’s up.').isVisible());
    await page.getByRole('button',{name:'Reset'}).click();
    assert.equal(await page.locator('#timer-display').textContent(),'0:30');
    assert.deepEqual(errors,[]);
    await page.close();
  }
  const nojs=await browser.newPage({javaScriptEnabled:false});
  await nojs.goto(base+'open-mic.html');
  assert(await nojs.getByText('Local committee adjourns after someone finds the good biscuits.').isVisible());
  await nojs.goto(base+'headlines.html');
  assert.equal(await nojs.locator('[data-clipping]:visible').count(),8);
  await browser.close();
  console.log('Six routes at 1440, 390 and 320 px; search, no results, reset, archive, prompt cycle, complete/reset timer and no-JS passed.');
})().catch(e=>{console.error(e);process.exit(1)});

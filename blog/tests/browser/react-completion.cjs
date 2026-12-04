/* Real Django test DB, real bundle; synthetic responses only for request races. */
const fs = require('node:fs');
const assert = require('node:assert/strict');
const { chromium } = require(process.env.VC_PLAYWRIGHT_PACKAGE);
const config = JSON.parse(fs.readFileSync(0,'utf8'));

(async()=>{
  const browser=await chromium.launch({headless:true});
  try {
    const context=await browser.newContext({viewport:{width:1440,height:1000}});
    await context.addCookies([{name:config.cookieName,value:config.cookie,url:config.origin}]);
    await context.addInitScript(id=>{
      localStorage.setItem('companion_settings_seen','1');
      localStorage.setItem('companion_tour_seen_u'+id,'1');
    },config.userId);
    const page=await context.newPage();
    page.setDefaultTimeout(12000);
    const errors=[];
    page.on('pageerror',error=>errors.push(error.message));
    async function mounted(key){
      await page.locator('[data-react-page="'+key+'"][data-react-mounted="true"]').waitFor();
    }

    assert((await page.goto(config.origin+config.day)).ok());
    await mounted('event-day');
    const date=page.locator('#day-dash-day');
    const initialDate=await page.locator('input[name="day"]').inputValue();
    await date.click();
    await page.locator('.datepicker-popup .cal').waitFor({state:'visible'});
    await page.locator('.datepicker-popup .cal .day:not(.empty)').first().click();
    assert.equal(await page.locator('.datepicker-popup .cal').isVisible(),false);
    assert.match(await page.locator('input[name="day"]').inputValue(),/^\d{4}-\d{2}-01$/);
    await date.fill('31.02.2026');
    assert.equal(await date.evaluate(el=>el.checkValidity()),false);
    const [y,m,d]=initialDate.split('-');
    await date.fill(d+'.'+m+'.'+y);
    await date.blur();
    assert.equal(await page.locator('input[name="day"]').inputValue(),initialDate);
    const bars=page.locator('.daybars-bar');
    assert.equal(await bars.count(),6);
    const remove=page.locator('[data-react-page="event-day"] .cat-chip-x');
    await remove.first().click();
    assert.equal(await bars.count(),3);
    await remove.first().click();
    await page.getByText('Выберите хотя бы одну функцию.',{exact:true}).waitFor();
    await page.locator('[data-react-page="event-day"] .cat-chip--add').first().click();
    assert.equal(await bars.count(),3);
    await bars.first().focus();
    await page.locator('.daybars-tip').waitFor({state:'visible'});
    assert((await page.locator('.daybars-tip').textContent()).includes('Ожидается'));

    assert((await page.goto(config.origin+config.achievements)).ok());
    await mounted('achievements');
    const card=page.locator('[data-react-page="achievements"] button.achievement').first();
    await card.click();
    await page.locator('.achievement-popup-backdrop').waitFor({state:'visible'});
    await page.keyboard.press('Escape');
    await page.locator('.achievement-popup-backdrop').waitFor({state:'hidden'});
    assert(await card.evaluate(el=>document.activeElement===el),'Focus not restored');
    assert.equal(await page.evaluate(()=>document.body.style.overflow),'');
    await page.setViewportSize({width:390,height:844});

    // A delayed response from an earlier GET cannot replace a newer modal.
    let started;
    const firstStarted=new Promise(resolve=>{started=resolve;});
    let release;
    const delayed=new Promise(resolve=>{release=resolve;});
    await page.route('**/__react_browser_modal_old__',async route=>{
      started();
      await delayed;
      await route.fulfill({status:200,contentType:'text/html',body:'<p id="old-modal">Старое окно</p>'}).catch(()=>{});
    });
    await page.route('**/__react_browser_modal_new__',route=>route.fulfill({
      status:200,contentType:'text/html',body:'<p id="new-modal">Новое окно</p>',
    }));
    await page.evaluate(()=>window.loadModal('/__react_browser_modal_old__','Старое окно'));
    await firstStarted;
    await page.evaluate(()=>window.loadModal('/__react_browser_modal_new__','Новое окно'));
    await page.locator('#new-modal').waitFor();
    release();
    assert.equal(await page.locator('#modal-title').textContent(),'Новое окно');
    assert.equal(await page.locator('#old-modal').count(),0);
    await page.locator('#modal-close').click();
    await page.locator('#modal-backdrop').waitFor({state:'hidden'});

    // Native Django validation response mounts a fresh React form, then
    // successful submit navigates through the original server redirect.
    await page.evaluate(url=>window.loadModal(url,'Новая локация'),config.createLocation);
    await mounted('modal-form');
    const form=page.locator('#modal-body form');
    await form.evaluate(el=>{el.noValidate=true;});
    await form.locator('button[type="submit"]').click();
    await form.locator('.errorlist').first().waitFor();
    await form.locator('[name="name"]').fill('React browser test location');
    const submit=form.locator('button[type="submit"]');
    await Promise.all([
      page.waitForResponse(r=>new URL(r.url()).pathname===config.createLocation&&r.request().method()==='POST'),
      submit.click(),
    ]);
    await page.locator('#modal-backdrop').waitFor({state:'hidden'});
    await page.waitForURL('**/settings/?tab=locations');
    assert.deepEqual(errors,[]);
    console.log('React browser checks: graph, local selection, tooltip, achievement, focus, mobile modal, stale GET, validation, successful POST.');
  } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});

// Uses an existing Playwright installation. Does not install packages or browsers.
const {chromium}=require(process.argv[2]||'playwright');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL,fileURLToPath}=require('node:url');
const root=path.resolve(__dirname,'..');
const files=['index.html','components.html','dashboard-example.html','profile-example.html','manager-example.html'];
const assert=(ok,message)=>{if(!ok)throw new Error(message);};
(async()=>{
 const browser=await chromium.launch({headless:true});
 const errors=[],results=[];
 try{
  const page=await browser.newPage({viewport:{width:1440,height:1100}});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('requestfailed',r=>errors.push(r.url()+': '+r.failure()?.errorText));
  const go=f=>page.goto(pathToFileURL(path.join(root,f)).href);
  for(const width of [1440,768,390,320]){
   await page.setViewportSize({width,height:1000});
   for(const file of files){
    await go(file);
    await page.evaluate(()=>Promise.all([...document.images].map(img=>{img.loading='eager';return img.decode().catch(()=>{});}))); 
    const state=await page.evaluate(()=>({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,broken:[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.src),ids:[...document.querySelectorAll('[id]')].map(e=>e.id),h1:document.querySelectorAll('h1').length,links:[...document.querySelectorAll('a[href]')].map(a=>a.href)}));
    assert(state.scroll<=state.width+1,`${file} overflows at ${width}: ${state.scroll}`);
    const clippedFrames=await page.locator('main .frame').evaluateAll(elements=>elements.filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>innerWidth+1||r.left< -1);}).length);
    assert(clippedFrames===0,`${file} has ${clippedFrames} clipped frames at ${width}`);
    assert(state.broken.length===0,`${file} broken images: ${state.broken}`);
    assert(new Set(state.ids).size===state.ids.length,`${file} duplicate IDs`);
    assert(state.h1===1,`${file} needs one h1`);
    for(const href of state.links){const u=new URL(href);if(u.protocol!=='file:')continue;const target=fileURLToPath(new URL(u.pathname,u));assert(fs.existsSync(target),`Missing link ${target}`);if(u.hash&&target.endsWith('.html')){const text=fs.readFileSync(target,'utf8');assert(text.includes(`id="${decodeURIComponent(u.hash.slice(1))}"`),`Missing anchor ${href}`);}}
    results.push(`${file}: ${width}px OK`);
    if(width===1440)await page.screenshot({path:path.join(root,'previews',file.replace('.html','')+'-desktop.png'),fullPage:true});
    if(width===390&&file==='dashboard-example.html')await page.screenshot({path:path.join(root,'previews','volunteer-mobile.png'),fullPage:true});
   }
  }
  await page.setViewportSize({width:1440,height:1000});
  await go('components.html');
  for(const material of ['limestone','masonry','timber','mossy','obsidian','ember']){
   await page.locator(`[data-material="${material}"]`).first().click();
   assert(await page.locator('dialog').evaluate(el=>el.open),`Dialog ${material}`);
   await page.keyboard.press('Escape');
  }
  await page.locator('#sample-form button[type=submit]').click();
  assert(await page.locator('#sample-name').getAttribute('aria-invalid')==='true','Validation missing');
  await page.locator('#sample-name').fill('Анна');
  await page.locator('#sample-form button[type=submit]').click();
  assert((await page.locator('#form-result').textContent()).includes('Данные никуда'),'Valid form failed');
  await page.locator('[data-event=city]').first().click();
  await page.locator('#join-name').fill('Анна');
  await page.locator('#join-form button').click();
  assert((await page.locator('#dialog-body').textContent()).includes('Заявка принята'),'Demo confirmation failed');
  await page.locator('#join-done').click();
  await go('dashboard-example.html');
  await page.locator('#tasks input').nth(2).check();
  assert(await page.locator('#task-count').textContent()==='3 / 4','Checklist failed');
  await go('profile-example.html');
  await page.locator('#tab-upcoming').focus();await page.keyboard.press('ArrowRight');
  assert(await page.locator('#history').isVisible(),'Keyboard tabs failed');
  await go('manager-example.html');
  await page.locator('#event-filter').selectOption('trail');await page.locator('#manager-filters button').click();
  assert(await page.locator('#people-rows tr:visible').count()===1,'Event filter failed');
  await page.locator('#people-search').fill('неизвестный');
  assert(await page.locator('#no-results').isVisible(),'Empty search state failed');
  await page.locator('#people-search').fill('Дмитрий');
  assert(await page.locator('#people-rows tr:visible').count()===1,'Search recovery failed');
  await page.setViewportSize({width:390,height:844});await go('dashboard-example.html');
  await page.locator('[data-menu]').click();assert(await page.locator('#world-nav').isVisible(),'Mobile navigation failed');
  assert(await page.locator('[data-menu]').getAttribute('aria-expanded')==='true','Menu aria failed');
  assert(errors.length===0,errors.join('\n'));
  console.log(results.join('\n')+'\nInteractions OK. No JS errors or failed requests.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

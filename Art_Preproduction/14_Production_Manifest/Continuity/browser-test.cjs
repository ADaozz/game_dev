'use strict';
const {chromium}=require('playwright');
const {pathToFileURL,fileURLToPath}=require('node:url');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const pagefile=path.resolve(__dirname,'../../03_Characters/Register/index.html');
const root=pathToFileURL(pagefile).href;
async function main(){
  const opts={headless:true};
  if(process.env.CHROME_PATH)opts.executablePath=process.env.CHROME_PATH;
  else if(fs.existsSync('/opt/google/chrome/chrome'))opts.channel='chrome';
  const browser=await chromium.launch(opts);
  try{
    const p=await browser.newPage({offline:true,viewport:{width:1440,height:900}});
    const errors=[];
    p.on('pageerror',err=>errors.push(err.message));
    p.on('requestfailed',req=>{if(req.failure()?.errorText!=='net::ERR_ABORTED')errors.push(req.url())});
    p.on('request',req=>{if(!req.url().startsWith('file:'))errors.push('network '+req.url())});
    await p.goto(root+'#D4');
    await p.waitForSelector('#page h1');
    const data=await p.evaluate(()=>JSON.parse(document.querySelector('#data').textContent));
    const jump=async to=>{
      await p.evaluate(hash=>{history.replaceState(null,'','#'+hash);render()},to);
      await p.evaluate(()=>Promise.all([...document.images].map(x=>x.decode())));
    };
    const all=[...Object.keys(data.alt),...Object.keys(data.scenes),'timeline','cast','gear',...Object.keys(data.cast).map(id=>'cast/'+id),...Object.keys(data.gear).map(id=>'gear/'+id)];
    const links=await p.evaluate(all=>{
      const links=new Set();
      for(const hash of all){
        history.replaceState(null,'','#'+hash);render();
        const missing=[...document.querySelectorAll('[data-cite]')].map(n=>n.dataset.cite).filter(k=>!D.cites[k]);
        if(missing.length)throw Error(hash+' cites '+missing);
        for(const e of document.querySelectorAll('a[href],img[src],image[href]'))links.add(e.getAttribute('href')||e.getAttribute('src'));
        if(!document.querySelector('main').textContent.trim())throw Error('empty '+hash);
      }
      return [...links];
    },all);
    for(const ref of links) {
      if(ref.startsWith('#'))assert.ok(all.includes(ref.slice(1))||ref==='#top','bad route '+ref);
      else{
        const resource=new URL(ref,root);
        assert.equal(resource.protocol,'file:');
        assert.ok(fs.existsSync(fileURLToPath(resource)),'missing '+resource.href);
      }
    }
    for(const w of [1440,390]){
      await p.setViewportSize({width:w,height:w===390?844:900});
      for(const key of ['D0','D1','D2','D3','D4','D5','SB22a','SB23','C0_DRAW','B_DARK','SB33','SB35b','SB36b','cast','gear','gear/B-09','gear/A4.10','timeline']){
        await jump(key);
        const check=await p.evaluate(()=>({title:document.title,overflow:document.documentElement.scrollWidth-innerWidth,broken:[...document.images].filter(i=>!i.naturalWidth).length}));
        assert.equal(check.broken,0,key+' broken images');
        assert.ok(check.overflow<=1,key+' overflow '+w+' +'+check.overflow);
        if(data.alt[key])assert.ok(check.title.startsWith(key+' ·'));
      }
    }
    await jump('D4');
    await p.locator('[data-cite="剧44-47"]').first().click();
    assert.match(await p.locator('dialog').innerText(),/紫矿渣/);
    await p.keyboard.press('Escape');
    await p.locator('a[href="#SB22a"]').first().click();
    await p.waitForFunction(()=>document.title.startsWith('SB22a'));
    await jump('cast');await p.fill('#find','盲抄书吏');assert.equal(await p.locator('#count').innerText(),'1 / '+Object.keys(data.cast).length);
    await jump('gear');await p.selectOption('#wedge','A4 A1 A3 A2');
    assert.match(await p.locator('#compare tbody tr').nth(1).innerText(),/B-09/);
    await jump('timeline');await p.selectOption('#vis','lost');
    assert.ok((await p.locator('#list').innerText()).includes('SB21'));
    assert.deepEqual([...new Set(errors)],[]);
    console.log(JSON.stringify({routes:all.length,links:links.length,sizes:[1440,390],offline:true,errors:0}));
  } finally{await browser.close()}
}
main().catch(err=>{console.error(err);process.exitCode=1});

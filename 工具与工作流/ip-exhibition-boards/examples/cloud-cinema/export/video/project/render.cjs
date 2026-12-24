// Render the local scene into a fresh, deterministic 900-frame sequence.
'use strict';
const path=require('node:path'),fs=require('node:fs'),os=require('node:os');
const {pathToFileURL}=require('node:url');
const mode=process.argv[2] || 'full';
if(!['full','alpha'].includes(mode)) throw Error('Expected full or alpha');
const target=path.join(process.env.FRAME_ROOT || __dirname,mode);
const candidates=[
  process.env.PLAYWRIGHT_CORE,
  path.join(os.homedir(),'.agents','skills','douyin-reader','node_modules','playwright-core'),
  'playwright-core'
].filter(Boolean);
let pw;
for(const p of candidates) {
  try { pw=require(p); break } catch {}
}
if(!pw) throw Error('Install playwright-core or set PLAYWRIGHT_CORE to its module directory');

async function launch(){
  const args=['--disable-gpu','--disable-background-networking','--disable-background-timer-throttling',
    '--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows'];
  const errors=[];
  for(const channel of ['chrome','msedge']){
    try { return await pw.chromium.launch({channel,headless:true,args}) }
    catch(e){errors.push(e.message)}
  }
  throw Error('Unable to start Chrome or Edge. '+errors.join('\n'));
}

async function render(){
  fs.mkdirSync(target);  // Never continue from an older project's sequence.
  const browser=await launch();
  const url=pathToFileURL(path.join(__dirname,'index.html')).href+'?render=1';
  let next=0,stats;
  try{
    const context=await browser.newContext({viewport:{width:1920,height:1080},offline:true});
    await Promise.all(Array.from({length:4},async(_,worker)=>{
      const page=await context.newPage();
      let error;
      page.on('pageerror',e=>{error=e});
      await page.goto(url);
      const meta=await page.evaluate(()=>window.ready);
      if(error) throw error;
      if(!meta?.pieces || !meta.leads?.length) throw Error('Empty animation');
      if(worker===0)stats=meta;
      while(next<900){
        const i=next++;
        const png=await page.evaluate(({i,alpha})=>{
          const canvas=window.draw(i/30,alpha);
          if(canvas.width!==1920 || canvas.height!==1080) throw Error('Wrong frame size');
          return canvas.toDataURL('image/png').split(',')[1];
        },{i,alpha:mode==='alpha'});
        if(error) throw error;
        fs.writeFileSync(path.join(target,String(i).padStart(4,'0')+'.png'),Buffer.from(png,'base64'),{flag:'wx'});
      }
    }));
  }finally{await browser.close()}
  console.log(JSON.stringify(stats));
}
render().catch(e=>{console.error(e);process.exitCode=1});

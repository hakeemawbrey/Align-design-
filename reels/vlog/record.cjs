// Records one app interaction for the vlog B-roll: node reels/vlog/record.cjs deck|match|talk|club
// Serve the beta build on :4175 and the full build on :4176 first (see README).
// record an app interaction at 3x via CDP screencast -> constant 30fps jpg sequence
let chromium; try { ({ chromium } = require('playwright')) } catch { ({ chromium } = require(require('child_process').execSync('npm root -g').toString().trim() + '/playwright')) }
const fs=require('fs'); const {execSync}=require('child_process');
const scenes={
  deck: {port:4175, hash:'deck', act: async(p)=>{
    await p.waitForTimeout(1200);
    const m=p.mouse; await m.move(195,420); await m.down();
    for(let i=1;i<=30;i++){ await m.move(195+i*9,420+i*1.2); await p.waitForTimeout(16); }
    await m.up(); await p.waitForTimeout(1500);
    await m.move(195,420); await m.down();
    for(let i=1;i<=30;i++){ await m.move(195+i*9,420+i*1.2); await p.waitForTimeout(16); }
    await m.up(); await p.waitForTimeout(2500);
  }},
  match: {port:4175, hash:'match', early:true, act: async(p)=>{ await p.waitForTimeout(6000); }},
  talk: {port:4175, hash:'chat', act: async(p)=>{
    await p.waitForTimeout(400);
    await p.click('button[aria-label="Talk cards"]'); await p.waitForTimeout(3400);
    const b=p.locator('[role=dialog] button[aria-pressed]').nth(1); await b.click({timeout:3000}).catch(e=>console.log(e.message)); await p.waitForTimeout(2200);
  }},
  club: {port:4176, hash:'club', act: async(p)=>{
    await p.waitForTimeout(1500);
    await p.mouse.move(195,500); for(let i=0;i<90;i++){ await p.mouse.wheel(0,6); await p.waitForTimeout(40);} await p.waitForTimeout(800);
  }},
};
(async()=>{
 const name=process.argv[2], sc=scenes[name];
 const b=await chromium.launch();
 const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:3});
 const p=await c.newPage();
 if(sc.pre) await sc.pre(p);
 const cdp=await c.newCDPSession(p); const frames=[];
 if(!sc.early){ await p.goto(`http://localhost:${sc.port}/#${sc.hash}`); await p.waitForTimeout(2500);} else { await p.goto(`http://localhost:${sc.port}/#you`); await p.waitForTimeout(2500); await p.goto('about:blank'); }
 cdp.on('Page.screencastFrame',async f=>{ frames.push({t:f.metadata.timestamp,d:f.data}); cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId}).catch(()=>{}); });
 await cdp.send('Page.startScreencast',{format:'jpeg',quality:92,maxWidth:1170,maxHeight:2532,everyNthFrame:1});
 const t0=Date.now()/1000;
 if(sc.early){ await p.goto(`http://localhost:${sc.port}/#${sc.hash}`); }
 await sc.act(p);
 const t1=Date.now()/1000;
 await cdp.send('Page.stopScreencast');
 const dir=require('path').join(__dirname,'../out/vlog/clips',name); fs.rmSync(dir,{recursive:true,force:true}); fs.mkdirSync(dir,{recursive:true});
 // resample to 30fps
 const T=frames.length?frames[0].t:t0; const dur=t1-T; let k=0, n=Math.floor(dur*30);
 for(let i=0;i<n;i++){ const t=T+i/30; while(k+1<frames.length && frames[k+1].t<=t) k++; fs.writeFileSync(`${dir}/${String(i).padStart(4,'0')}.jpg`,Buffer.from(frames[k].d,'base64')); }
 console.log(name,'frames',frames.length,'out',n);
 await b.close();
})();

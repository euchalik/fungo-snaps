const { chromium } = require('playwright');
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:640,height:300}});
 const tag=process.env.TAG; const errs=[]; p.on('pageerror',e=>errs.push(String(e).slice(0,160)));
 await p.goto('http://localhost:8798/index.html?v='+Date.now(),{waitUntil:'domcontentloaded'}); await p.waitForTimeout(3000);
 await p.evaluate((n)=>{ try{localStorage.setItem("fungoNpcs","1");}catch(e){} window.NPCS_ON=true; RSTORY.mode="free"; levelIdx=LEVELS.findIndex(L=>L.name===n); startGame(); }, process.env.LVN);
 await p.waitForFunction(()=>typeof state!=="undefined" && state==="play" && window.__ZF && window.__ZF.state==="ready" && !(typeof ENTRY!=="undefined" && ENTRY.on),null,{timeout:1500000});
 await p.waitForTimeout(3000);
 await p.evaluate(()=>{ document.body.style.visibility='hidden'; for(const c of document.querySelectorAll('canvas')){ const r=c.getBoundingClientRect(); if(r.width>=innerWidth*0.9) c.style.visibility='visible'; } window.__god=setInterval(()=>{ try{ player.inv=9; player.hurtT=0; if(typeof lives!=="undefined") lives=9; }catch(e){} },50); });
 console.log('probe', await p.evaluate(()=>{ try{ const S=window.__b2S; const c=S.crabs[0]; return JSON.stringify({n:S.crabs.length, keys:Object.keys(c).slice(0,30), crabs:S.crabs.map(c=>[c.x!=null?+(c.x/ (c.x>500?TILE:1)).toFixed(1):null, c.hx, c.home, c.bx]).slice(0,12), castle:S.castle&&Object.keys(S.castle).slice(0,20), castleX:S.castle&&(S.castle.x||S.castle.bx||S.castle.cx)}); }catch(e){ return 'err '+e; } }));
 const Wt=await p.evaluate(()=>W); const step=+(process.env.STEP||18); console.log('W',Wt);
 for(let x=4; x<Wt-2; x+=step){
   await p.evaluate((x)=>{ player.x=x*TILE; player.y=Math.max(0,player.y-5*TILE); player.vx=0; player.vy=0; }, x);
   await p.waitForTimeout(3500);
   const at=await p.evaluate(()=>[Math.round(player.x/TILE), Math.round(player.y/TILE)]);
   await p.screenshot({path:`/home/claude/shots/scout/${tag}_${String(x).padStart(3,'0')}.jpg`, quality:70, timeout:300000}); console.log('x',x,at);
 }
 console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); })();

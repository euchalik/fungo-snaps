const { chromium } = require('playwright');
const SP=JSON.parse(require('fs').readFileSync(process.env.SPEC,'utf8'));
(async()=>{ const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:700,height:700}, deviceScaleFactor:1.6}); const errs=[]; p.on("console",m=>{const t=m.text(); if(/^PROBE/.test(t)) console.log(t);}); p.on('pageerror',e=>errs.push(String(e).slice(0,160)));
 await p.goto('http://localhost:8798/index.html?v='+Date.now(),{waitUntil:'domcontentloaded'}); await p.waitForTimeout(3000);
 await p.evaluate((n)=>{ try{localStorage.setItem("fungoChar","fungo");}catch(e){} RSTORY.mode="free"; levelIdx=LEVELS.findIndex(L=>L.name===n); startGame(); }, SP.level);
 await p.waitForFunction(()=>typeof state!=="undefined" && state==="play" && window.__ZF && window.__ZF.state==="ready" && !(typeof ENTRY!=="undefined" && ENTRY.on),null,{timeout:1500000});
 await p.waitForTimeout(3000);
 await p.evaluate(()=>{ document.body.style.visibility='hidden'; for(const c of document.querySelectorAll('canvas')){ const r=c.getBoundingClientRect(); if(r.width>=innerWidth*0.9) c.style.visibility='visible'; }
   window.__god=setInterval(()=>{ try{ player.inv=9; player.hurtT=0; }catch(e){} },50);
   window.__findXY=(kind)=>{ for(const k of Object.keys(window)){ const a=window[k]; if(Array.isArray(a) && a.length && a.length<400){ for(const e of a){ if(e && typeof e==='object' && (e.kind===kind||e.type===kind||e.bd===kind) && typeof e.x==='number') return [e.x/TILE, e.y/TILE, k]; } } } return null; }; });
 for(const F of SP.finds){
  const at=await p.evaluate((F)=>{ let X=F.x; if(typeof X==='string' && X.startsWith('js:')){ try{ X=eval(X.slice(3))+(F.fx||0); }catch(e){ return 'jserr '+e; } } if(X===null){ window.__frz=player.x/TILE; return window.__frz; } if(typeof X==='string'){ const r=window.__findXY(X); if(!r) return 'nofind '+X; X=r[0]+(F.fx||0); }
      
     player.x=X*TILE; player.y=Math.max(0,player.y-4*TILE); player.vx=0; player.vy=0; window.__frz=X; return X; }, F);
  if(typeof at==='string'){ console.log(F.id, at); continue; }
  await p.waitForTimeout(F.settle||2500);
  await p.evaluate((F)=>{ player.x=window.__frz*TILE; player.vx=0; window.__zfPose={n:F.pose,t:(F.t||0),full:(F.full!==false),hold:F.hold}; window.__zfLookAt=()=>F.look; window.ZF3D.faceHold=window.ZF_EXPR_N.indexOf(F.face);
    clearInterval(window.__selT); window.__selT=setInterval(()=>{ try{ const Z=window.__ZF; Z.landT=99; if(Z.w){ Z.w.land=0; Z.w.wave=0; } if(F.gameCam){ window.__camOv=null; return; } const v=new THREE.Vector3(); Z.grp.getWorldPosition(v); const T=TILE, x=v.x/T, y=v.y/T, z=v.z/T; let c=F.cam;
      if(F.obj){ const ox=F.obj[0]-x, oh=F.obj[1], oz=-(F.obj[2]||0); const mx=ox/2, span=Math.max(2.2,Math.hypot(ox,oz)+1.6); const fov=F.fov||36, d=span/2/Math.tan(fov*Math.PI/360)*1.15;
        c={cx:mx+(F.side||-0.25)*d*0.35, dist:d+oz/2, ch:1.0+Math.max(0,oh)*0.3, lx:mx, lz:oz/2, lh:0.7+Math.max(0,oh)*0.4, fov}; }
      const V=window.__camVar; if(V) c=Object.assign({},c,V);
      window.__camOv={ p:[x+c.cx, -(z+c.dist), y+c.ch], l:[x+(c.lx||0), -(z+(c.lz||0)), y+(c.lh||0.8)], fov:c.fov||55 }; }catch(e){} }, 16); }, F);
  await p.waitForTimeout(F.wait||6000);
  const vars=F.vars||[null];
  for(let k=0;k<vars.length;k++){ if(vars[k]){ await p.evaluate((V)=>{ window.__camVar=V; }, vars[k]); await p.waitForTimeout(1500); }
    await p.screenshot({path:`${process.env.OUT||"/home/claude/shots/finds"}/${F.id}${vars.length>1?'_'+k:''}.png`, timeout:600000}); }
  await p.evaluate(()=>{ window.__camVar=null; });
  console.log('ok',F.id, at, JSON.stringify(await p.evaluate(()=>({g:player.grounded, cr:player.crouch||player.ducking||null, st:player.state||null, sc:window.__ZF.grp.scale.toArray().map(v=>+v.toFixed(2)), w:window.__ZF.w?Object.fromEntries(Object.entries(window.__ZF.w).filter(([k,v])=>typeof v==='number'&&v>0.05).map(([k,v])=>[k,+v.toFixed(2)])):null}))));
 }
 console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); })();

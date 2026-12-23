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
    const fn=`${process.env.OUT||"/home/claude/shots/finds"}/${F.id}${vars.length>1?'_'+k:''}`;
    await p.screenshot({path:fn+'.png', timeout:600000});
    if(process.env.MASK){ // for the frame picker: where Fungo is on screen, and a frame without him
      const box=await p.evaluate(()=>{ try{ const Z=window.__ZF, C=window.__cam; if(!C) return null; C.updateMatrixWorld();
        const tf=(e,x,y,z)=>{ const w=e[3]*x+e[7]*y+e[11]*z+e[15]; return [(e[0]*x+e[4]*y+e[8]*z+e[12])/w,(e[1]*x+e[5]*y+e[9]*z+e[13])/w,(e[2]*x+e[6]*y+e[10]*z+e[14])/w]; };
        const pts=[]; Z.grp.updateMatrixWorld(true);
        Z.grp.traverse(o=>{ if(!o.geometry||!o.visible) return; const g=o.geometry; if(!g.boundingBox && g.computeBoundingBox) g.computeBoundingBox(); const B=g.boundingBox; if(!B) return; const e=o.matrixWorld.elements;
          for(const a of [B.min.x,B.max.x]) for(const b of [B.min.y,B.max.y]) for(const c of [B.min.z,B.max.z]) pts.push(tf(e,a,b,c)); });
        if(!pts.length) return {err:'no geometry'};
        const V=C.matrixWorldInverse.elements, Pm=C.projectionMatrix.elements; const xs=[],ys=[];
        for(const q of pts){ const v=tf(V,q[0],q[1],q[2]); if(v[2]>=0) return {behind:true}; const n=tf(Pm,v[0],v[1],v[2]); xs.push((n[0]+1)/2*innerWidth); ys.push((1-n[1])/2*innerHeight); }
        if(!Z.grp.__hk){ const g=Z.grp; let v=g.visible; Object.defineProperty(g,'visible',{configurable:true, get(){ return v && !window.__hideF; }, set(x){ v=x; }}); g.__hk=1; } window.__hideF=true; return {x0:Math.min(...xs),x1:Math.max(...xs),y0:Math.min(...ys),y1:Math.max(...ys),w:innerWidth,h:innerHeight}; }catch(e){ return {err:String(e)}; } });
      await p.waitForTimeout(400); await p.screenshot({path:fn+'_bg.png', timeout:600000});
      await p.evaluate(()=>{ window.__hideF=false; }); await p.waitForTimeout(300);
      require('fs').writeFileSync(fn+'.box.json', JSON.stringify(box)); } }
  await p.evaluate(()=>{ window.__camVar=null; });
  console.log('ok',F.id, at, JSON.stringify(await p.evaluate(()=>({g:player.grounded, cr:player.crouch||player.ducking||null, st:player.state||null, sc:window.__ZF.grp.scale.toArray().map(v=>+v.toFixed(2)), w:window.__ZF.w?Object.fromEntries(Object.entries(window.__ZF.w).filter(([k,v])=>typeof v==='number'&&v>0.05).map(([k,v])=>[k,+v.toFixed(2)])):null}))));
 }
 console.log('errs',JSON.stringify(errs.slice(0,3))); await b.close(); })();

    /* (v1161, Eric: "The shots need to be taken like fungo is taking a selfie photo") the Selfie clips (selfie/selfie.py in Blender):
       window.__zfPose={n:"Selfie"|"SelfieThumb"|"SelfieWave", t:seconds}; the arm reaches out to the lens over 8 frames, then a small bob loops */
    if(window.__zfPose && Z.meta.clips[window.__zfPose.n]){ const P_=window.__zfPose, f=(P_.t||0)*24; if(!Z.sfMask) Z.sfMask=["spine","head","upper_arm.L","forearm.L","hand.L","thumb.L","upper_arm.R","forearm.R","hand.R","thumb.R"].concat(Z.meta.bones.map(b=>b.n).filter(n=>/^frond/.test(n))).map(n=>B[n]).filter(i=>i!=null);
      const cl_=Z.meta.clips[P_.n], nF=cl_.n||(cl_.f&&cl_.f.length)||24, fr_=P_.hold!=null ? P_.hold : (/^Selfie/.test(P_.n) ? (f<8 ? f : 8+((f-8)%15.9)) : f%(nF-1));
      if(P_.full){ if(!Z.allMask) Z.allMask=Z.meta.bones.map((b,i)=>i); zfMixMask(pose, zfClip(P_.n, fr_), 1, Z.allMask); } else zfMixMask(pose, zfClip(P_.n, fr_), 1, Z.sfMask); P_.t=(P_.t||0)+dt; }
    /* ---------- springs on top: the horns and lobe answer the game's real starts, stops and drops ---------- */

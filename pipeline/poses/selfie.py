#!/usr/bin/env python3
"""Selfie clips for Fungo, made in Blender on his own skeleton (art/fungo_zb.json, bone-space q,t,s per frame from rest).
Selfie: his right arm stretches out toward the camera and up (he holds the phone), head tilts toward it, body leans in.
SelfieThumb: same, plus his left fist up by his cheek with the thumb up. SelfieWave: same, left hand up and open.
24 frames: reach over 8, then hold with a small bob. Reference: phone selfie at arm's length, slightly above."""
import bpy, json, base64, math, os, sys, numpy as np
from mathutils import Matrix, Vector, Quaternion
H=os.path.dirname(os.path.abspath(__file__)); SRC='/home/claude/main/art/fungo_zb.json'
J=json.load(open(SRC)); B={b['n']:i for i,b in enumerate(J['bones'])}; PAR=[b['p'] for b in J['bones']]
REST=[Matrix([b['m'][0:4],b['m'][4:8],b['m'][8:12],b['m'][12:16]]) for b in J['bones']]
def trs(p): q=Quaternion((p[0],p[1],p[2],p[3])); return Matrix.Translation(Vector(p[4:7]))@q.to_matrix().to_4x4()@Matrix.Diagonal((p[7],p[8],p[9],1))
def untrs(M): t,q,s=M.decompose(); return [q.w,q.x,q.y,q.z,t.x,t.y,t.z,s.x,s.y,s.z]
base=J['clips']['Idle']['f'][0]
W0=[REST[i]@trs(base[i]) for i in range(len(base))]
FR=[i for i,b in enumerate(J['bones']) if b['n'].startswith('frond')]
def desc(i):
    n=J['bones'][i]['n']
    for a in ('upper_arm','forearm','hand','thumb'):
        if n.startswith(a):
            S_=n[len(a):]; ch=['upper_arm','forearm','hand','thumb']; return [B[c+S_] for c in ch[ch.index(a):]]
    if n=='head': return [i]+FR
    if n=='spine': return [i,B['head']]+FR+[B[c+s] for c in ('upper_arm','forearm','hand','thumb') for s in ('.L','.R')]
    return [i]
head=lambda W: W.to_translation()
def about(Ws, idx, R, piv):
    M=Matrix.Translation(piv)@R.to_matrix().to_4x4()@Matrix.Translation(-piv)
    for i in idx: Ws[i]=M@Ws[i]
side=1.0 if head(W0[B['upper_arm.R']]).x>0 else -1.0
FRONT=Vector((0,-1,0))
def aim(Ws, S_, d1, d2, t, k=1.0, k2=None):
    ua,fa,ha,th=[B[n+S_] for n in ('upper_arm','forearm','hand','thumb')]
    S=head(Ws[ua]); E=head(Ws[fa])
    q=Quaternion().slerp((E-S).normalized().rotation_difference(d1.normalized()),t); about(Ws,desc(ua),q,S)
    E=head(Ws[fa]); Hh=head(Ws[ha])
    q=Quaternion().slerp((Hh-E).normalized().rotation_difference(d2.normalized()),t); about(Ws,desc(fa),q,E)
    k2=k if k2 is None else k2
    for a,b_,k in ((ua,fa,k),(fa,ha,k2)):
        if k!=1.0:
            S=head(Ws[a]); E=head(Ws[b_]); Ws[a]=Ws[a]@Matrix.Diagonal((1,k,1,1)); d=(E-S)*(k-1)
            for i in desc(b_): Ws[i]=Matrix.Translation(d)@Ws[i]
    # open hand: the hand carries on along the forearm, palm to the front
    ha_=B['hand'+S_]; E=head(Ws[fa]); Hh=head(Ws[ha_]); fd=(Hh-E).normalized(); hd=(Ws[ha_].to_3x3()@Vector((0,1,0))).normalized()
    about(Ws,[ha_,B['thumb'+S_]],Quaternion().slerp(hd.rotation_difference(fd),t),Hh)
def fist(Ws, S_, f1, u1, t, cf=0.62, thumb=0.0):
    ha,th=B['hand'+S_],B['thumb'+S_]; Hh=head(Ws[ha])
    m3=Ws[ha].to_3x3(); f0=(m3@Vector((0,1,0))).normalized(); u0=head(Ws[th])-Hh; u0=(u0-f0*u0.dot(f0)).normalized()
    f1=f1.normalized(); u1=(u1-f1*u1.dot(f1)).normalized()
    A=Matrix((f0,u0,f0.cross(u0))).transposed(); Bm=Matrix((f1,u1,f1.cross(u1))).transposed()
    q=Quaternion().slerp((Bm@A.inverted()).to_quaternion(),t); about(Ws,[ha,th],q,Hh)
    c=1-(1-cf)*t; Ws[ha]=Ws[ha]@Matrix.Diagonal((1+0.12*(1-c)/0.38,c,1+0.12*(1-c)/0.38,1))
    if thumb>0:
        T=head(Ws[th]); td=(Ws[th].to_3x3()@Vector((0,1,0))).normalized()
        q=Quaternion().slerp(td.rotation_difference(Vector((0,-0.1,1)).normalized()),min(1,thumb)); about(Ws,[th],q,T)
        Ws[th]=Ws[th]@Matrix.Diagonal((1+0.2*thumb,1+1.4*thumb,1+0.2*thumb,1))
def pose(kind, t, bob=0.0):
    Ws=[M.copy() for M in W0]
    sp=B['spine']; LEAN={'lean':0.30,'cheek':0.18,'both':0.2,'f_catch':0.05,'f_wave':0.0,'f_reach':0.35,'f_point':0.02,'f_peek':0.32,'f_cheer':0.0}.get(kind,0.12); TILT={'cheek':0.30,'up':0.05,'point':-0.08,'both':0.0,'f_catch':0.0,'f_wave':0.12,'f_reach':0.1,'f_point':-0.05,'f_peek':0.22,'f_cheer':0.0}.get(kind,0.13)
    about(Ws,desc(sp),Quaternion(Vector((1,0,0)),-LEAN*t),head(Ws[sp]))
    about(Ws,desc(sp),Quaternion(Vector((0,1,0)),(0.18 if kind=='lean' else 0)*side*t),head(Ws[sp]))          # lean in toward the lens
    about(Ws,desc(sp),Quaternion(Vector((0,0,1)),(0 if kind.startswith('f_') else 0.10)*side*t),head(Ws[sp]))                       # shoulders open to the phone side
    hd=B['head']; about(Ws,desc(hd),Quaternion(Vector((0,1,0)),(TILT+0.03*bob)*side*t),head(Ws[hd]))  # head tilts toward the phone
    about(Ws,desc(hd),Quaternion(Vector((1,0,0)),{'f_catch':0.18,'f_reach':-0.15,'f_peek':-0.12}.get(kind,0.10)*t),head(Ws[hd]))                            # chin up a touch, to the lens
    if kind.startswith('f_'): return findpose(Ws,kind,t,bob)
    R='.R'
    if kind=='both': aim(Ws,R,Vector((0.75*side,-0.65,0.12)),Vector((0.3*side,-0.95,0.18)),0,1)
    aim(Ws,R,Vector((0.75*side,-0.65,0.12)),Vector((0.3*side,-0.95,0.18)),t,1+1.0*t)            # phone arm out to the lens
    fist(Ws,R,Vector((0,-0.2,1)),Vector((-side,0,0)),t,0.7)
    L='.L'; sl=-side
    if kind=='thumb':
        aim(Ws,L,Vector((1.0*sl,-0.15,-0.15)),Vector((0.35*sl,-0.3,1.0)),t,1+0.35*t)
        fist(Ws,L,Vector((-sl,-0.45,0.05)),Vector((0,0,1)),t,0.58,thumb=t*(1.0+0.08*bob))
    elif kind=='up':
        aim(Ws,L,Vector((0.45*sl,-0.1,1.0)),Vector((0.15*sl+0.1*bob*sl,-0.1,1.0)),t,1+0.5*t)
        fist(Ws,L,Vector((0,-0.2,1)),Vector((-sl,0,0)),t,0.75)
    elif kind=='point':
        aim(Ws,L,Vector((1.0*sl,0.35,0.35)),Vector((0.55*sl,0.75,0.45)),t,1+0.55*t)
        fist(Ws,L,Vector((0.55*sl,0.75,0.45)),Vector((0,0,1)),t,0.9)
    elif kind=='cheek':
        aim(Ws,L,Vector((1.0*sl,-0.25,-0.45)),Vector((0.05*sl,-0.75,0.55)),t,1.0)
        fist(Ws,L,Vector((-sl,-0.2,0.6)),Vector((0,-1,0)),t,0.8)
    elif kind=='both':
        aim(Ws,L,Vector((0.75*sl,-0.65,0.12)),Vector((0.3*sl,-0.95,0.18)),t,1+1.0*t)
        fist(Ws,L,Vector((0,-0.2,1)),Vector((-sl,0,0)),t,0.7)
    elif kind=='wave':
        aim(Ws,L,Vector((1.0*sl,-0.1,0.25)),Vector((0.45*sl+0.15*bob*sl,-0.25,1.0)),t,1+0.45*t)
    out=[list(p) for p in base]
    for i in range(len(base)):
        if not (Ws[i]-W0[i]).is_zero if hasattr(Ws[i]-W0[i],'is_zero') else True: pass
        out[i]=untrs(REST[i].inverted()@Ws[i])
    return [[round(v,5) for v in p] for p in out], Ws

def findpose(Ws,kind,t,bob):
    R='.R'; L='.L'; sl=-side
    if kind=='f_catch':   # both hands held out in front at chest height, palms up, to catch falling snow
        aim(Ws,R,Vector((1.0*side,-0.3,-0.1)),Vector((0.85*side,-0.45,0.3)),t,1+0.3*t,1+0.4*t)
        aim(Ws,L,Vector((1.0*sl,-0.3,-0.1)),Vector((0.85*sl,-0.45,0.3)),t,1+0.3*t,1+0.4*t)
    elif kind=='f_wave':  # upper arm out to the side, forearm straight up, open hand beside the face
        aim(Ws,L,Vector((1.0*sl,-0.3,0.3)),Vector((0.12*sl+0.18*bob*sl,-0.25,1.0)),t,1+0.3*t,1+1.2*t)
        aim(Ws,R,Vector((0.9*side,-0.1,-0.45)),Vector((0.7*side,-0.2,-0.65)),t,1.0)
    elif kind=='f_reach': # leans in, both hands forward and low toward something small
        aim(Ws,R,Vector((0.55*side,-0.8,-0.3)),Vector((0.15*side,-0.95,-0.2)),t,1+0.5*t)
        aim(Ws,L,Vector((0.55*sl,-0.8,-0.3)),Vector((0.15*sl,-0.95,-0.2)),t,1+0.5*t)
    elif kind=='f_point': # points ahead and up, other hand at side
        aim(Ws,R,Vector((0.85*side,-0.45,0.35)),Vector((0.8*side,-0.5,0.4)),t,1+0.7*t)
        aim(Ws,L,Vector((0.9*sl,-0.1,-0.45)),Vector((0.7*sl,-0.2,-0.65)),t,1.0)
    elif kind=='f_peek':  # hands behind his back, leaning in to look
        aim(Ws,R,Vector((0.7*side,0.5,-0.5)),Vector((-0.1*side,0.8,-0.4)),t,1.0)
        aim(Ws,L,Vector((0.7*sl,0.5,-0.5)),Vector((-0.1*sl,0.8,-0.4)),t,1.0)
    elif kind=='f_cheer': # fists up, elbows out, beside the head
        aim(Ws,R,Vector((1.0*side,-0.35,0.3)),Vector((0.3*side,-0.3,1.0)),t,1+0.25*t,1+1.0*t)
        aim(Ws,L,Vector((1.0*sl,-0.35,0.3)),Vector((0.3*sl,-0.3,1.0)),t,1+0.25*t,1+1.0*t)
        fist(Ws,R,Vector((0,-0.2,1)),Vector((-side,0,0)),t,0.7); fist(Ws,L,Vector((0,-0.2,1)),Vector((side,0,0)),t,0.7)
    out=[list(p) for p in base]
    for i in range(len(base)): out[i]=untrs(REST[i].inverted()@Ws[i])
    return [[round(v,5) for v in p] for p in out], Ws
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
NAMES={'arm':'Selfie','thumb':'SelfieThumb','wave':'SelfieWave','up':'SelfieCheer','point':'SelfiePoint','cheek':'SelfieCheek','lean':'SelfieLean','both':'SelfieBoth','f_catch':'FindCatch','f_wave':'FindWave','f_reach':'FindReach','f_point':'FindPoint','f_peek':'FindPeek','f_cheer':'FindCheer'}
for kind,nm in NAMES.items():
    fr=[pose(kind, ease(f/8), math.sin(max(0,f-8)/16*2*math.pi))[0] for f in range(24)]
    J['clips'][nm]={'n':24,'loop':False,'f':fr}
json.dump(J,open(H+'/fungo_zb_selfie.json','w'),separators=(',',':'))
if os.environ.get('NOREN'): sys.exit(0)
# ---- check renders: each held pose from the selfie lens (in front, above, wide)
def dec(s,dt,n): return np.frombuffer(base64.b64decode(s),dt).reshape(-1,n)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
COL={'vinyl_red':(0.85,0.42,0.30,1),'eye_dome':(0.02,0.02,0.02,1),'eye_teal':(0.1,0.7,0.7,1),'shoe_black':(0.05,0.05,0.05,1)}
def build(kind, xoff):
    _,Ws=pose(kind,1.0)
    SK=[np.array(Ws[i]@REST[i].inverted()) for i in range(len(REST))]
    for m in J['meshes']:
        if m['name'].startswith('sf_acc') or m['name'].startswith('sf_snkR'): continue
        P=dec(m['P'],np.float32,3).astype(np.float64); Jn=dec(m['J'],np.uint8,4); Wt=dec(m['W'],np.float32,4); I=dec(m['I'],np.uint16,3).astype(np.int64)
        if I.max()>=len(P): I=dec(m['I'],np.uint32,3).astype(np.int64)
        Ph=np.c_[P,np.ones(len(P))]; out=np.zeros((len(P),3))
        for k in range(4):
            Mk=np.stack([SK[j] for j in Jn[:,k]]); out+=Wt[:,k:k+1]*np.einsum('nij,nj->ni',Mk,Ph)[:,:3]
        out[:,0]+=xoff
        me=bpy.data.meshes.new(m['name']+kind); me.from_pydata(out.tolist(),[],I.tolist()); me.update()
        for p in me.polygons: p.use_smooth=True
        o=bpy.data.objects.new(me.name,me); sc.collection.objects.link(o)
        mt=bpy.data.materials.new('m'); mt.use_nodes=True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=COL.get(m['mat'],(0.9,0.9,0.9,1)); me.materials.append(mt)
print('side',side,'head',head(W0[B['head']]))
KS=list(NAMES)
for j,k in enumerate(KS): build(k,(j-3.5)*1.4)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=18
sun=bpy.data.lights.new('s','SUN'); sun.energy=3; so=bpy.data.objects.new('s',sun); sc.collection.objects.link(so); so.rotation_euler=(0.9,0.2,0.4)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.75,0.8,0.88,1)
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.render.resolution_x=420; sc.render.resolution_y=420
hz=head(W0[B['head']]).z
for j,k in enumerate(KS):
    x=(j-3.5)*1.4; tgt=Vector((x+0.1*side,0,hz*0.95)); co.location=Vector((x+0.25*side,-1.05,hz*1.3))
    co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=H+f'/p_{k}.png'; bpy.ops.render.render(write_still=True)

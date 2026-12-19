# Clipping check: arm vertices inside the head's or torso's convex hull, per clip (last frame). Plus front and side renders.
import bpy
import json, base64, sys, numpy as np
from scipy.spatial import Delaunay
from mathutils import Matrix, Vector, Quaternion
J=json.load(open(sys.argv[1])); B={b['n']:i for i,b in enumerate(J['bones'])}
REST=[Matrix([b['m'][0:4],b['m'][4:8],b['m'][8:12],b['m'][12:16]]) for b in J['bones']]
def trs(p): return Matrix.Translation(Vector(p[4:7]))@Quaternion(p[0:4]).to_matrix().to_4x4()@Matrix.Diagonal((p[7],p[8],p[9],1))
def dec(s,dt,n): return np.frombuffer(base64.b64decode(s),dt).reshape(-1,n)
ARM=[B[n+s] for n in ('upper_arm','forearm','hand','thumb') for s in ('.L','.R')]
HEAD=[B['head']]; BODY=[B[n] for n in ('spine','hips') if n in B]
def skin(frame):
    SK=[np.array(REST[i]@trs(frame[i])@REST[i].inverted()) for i in range(len(REST))]
    P_all=[];Wd=[]
    for m in J['meshes']:
        if m['name'].startswith('sf_acc') or m['name'].startswith('sf_snk') or 'eye' in m['name'] or 'shoe' in m['mat']: continue
        P=dec(m['P'],np.float32,3).astype(np.float64); Jn=dec(m['J'],np.uint8,4); Wt=dec(m['W'],np.float32,4)
        Ph=np.c_[P,np.ones(len(P))]; out=np.zeros((len(P),3))
        for k in range(4): out+=Wt[:,k:k+1]*np.einsum('nij,nj->ni',np.stack([SK[j] for j in Jn[:,k]]),Ph)[:,:3]
        wa=sum(Wt[:,k]*np.isin(Jn[:,k],ARM) for k in range(4)); wh=sum(Wt[:,k]*np.isin(Jn[:,k],HEAD) for k in range(4)); wb=sum(Wt[:,k]*np.isin(Jn[:,k],BODY) for k in range(4))
        P_all.append(out); Wd.append(np.c_[wa,wh,wb])
    return np.vstack(P_all), np.vstack(Wd)
for cl in sys.argv[2].split(','):
    F=J['clips'][cl]['f'][-1]; P,W=skin(F)
    arm=P[W[:,0]>0.6]; hd=P[W[:,1]>0.8]; bd=P[W[:,2]>0.8]
    # shrink hulls 6% toward their centre so touching skin isn't counted
    def inside(pts,hull):
        c=hull.mean(0); h=Delaunay(c+(hull-c)*0.94); return int((h.find_simplex(pts)>=0).sum())
    print(cl, 'arm verts',len(arm),'in head',inside(arm,hd),'in body',inside(arm,bd))

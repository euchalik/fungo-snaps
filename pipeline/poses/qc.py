# Render frames of Fungo clips (Blender, front 3/4 view) to pick hold frames that read well.
import bpy, json, base64, sys, os, numpy as np
from mathutils import Matrix, Vector, Quaternion
J=json.load(open('/home/claude/main/selfie/fungo_zb_selfie.json')); REST=[Matrix([b['m'][0:4],b['m'][4:8],b['m'][8:12],b['m'][12:16]]) for b in J['bones']]
def trs(p): return Matrix.Translation(Vector(p[4:7]))@Quaternion(p[0:4]).to_matrix().to_4x4()@Matrix.Diagonal((p[7],p[8],p[9],1))
def dec(s,dt,n): return np.frombuffer(base64.b64decode(s),dt).reshape(-1,n)
MS=[]
for m in J['meshes']:
    if m['name'].startswith('sf_acc') or m['name'].startswith('sf_snkR'): continue
    P=dec(m['P'],np.float32,3).astype(np.float64); Jn=dec(m['J'],np.uint8,4); Wt=dec(m['W'],np.float32,4); I=dec(m['I'],np.uint16,3).astype(np.int64)
    if I.max()>=len(P): I=dec(m['I'],np.uint32,3).astype(np.int64)
    MS.append((m,P,Jn,Wt,I))
COL={'vinyl_red':(0.85,0.3,0.25,1),'eye_dome':(0.02,0.02,0.02,1),'eye_teal':(0.1,0.7,0.7,1),'shoe_black':(0.05,0.05,0.05,1)}
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; cam.ortho_scale=1.6
co.location=(-1.6,-4.2,0.75); co.rotation_euler=(Vector((0,0,0.55))-co.location).to_track_quat('-Z','Y').to_euler()
sun=bpy.data.lights.new('s','SUN'); sun.energy=3; so=bpy.data.objects.new('s',sun); sc.collection.objects.link(so); so.rotation_euler=(0.9,0.2,-0.6)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.8,0.82,0.86,1)
sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'; sc.render.resolution_x=220; sc.render.resolution_y=260
mats={}
def mat(n):
    if n not in mats:
        mt=bpy.data.materials.new(n); mt.diffuse_color=COL.get(n,(0.92,0.92,0.92,1)); mats[n]=mt
    return mats[n]
objs=[]
def show(frame):
    for o in objs: bpy.data.objects.remove(o)
    objs.clear()
    SK=[np.array(REST[i]@trs(frame[i])@REST[i].inverted()) for i in range(len(REST))]
    for m,P,Jn,Wt,I in MS:
        Ph=np.c_[P,np.ones(len(P))]; out=np.zeros((len(P),3))
        for k in range(4):
            Mk=np.stack([SK[j] for j in Jn[:,k]]); out+=Wt[:,k:k+1]*np.einsum('nij,nj->ni',Mk,Ph)[:,:3]
        me=bpy.data.meshes.new('m'); me.from_pydata(out.tolist(),[],I.tolist()); me.materials.append(mat(m['mat']))
        o=bpy.data.objects.new('o',me); sc.collection.objects.link(o); objs.append(o)
for cl in sys.argv[1].split(','):
    F=J['clips'][cl]['f']; n=len(F); picks=[n-1]
    for k in picks:
        show(F[k])
        for vn,loc in (('a',(-1.6,-4.2,0.75)),('b',(0,-4.5,0.75)),('c',(4.4,-0.6,0.75))):
            co.location=loc; co.rotation_euler=(Vector((0,0,0.55))-co.location).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=f'{os.getcwd()}/{cl}_{vn}.png'; bpy.ops.render.render(write_still=True)
    print(cl,n,picks)

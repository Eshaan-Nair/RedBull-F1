import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
A=sys.argv[sys.argv.index('--')+1:]     # blend scene out pct samples
bpy.ops.wm.open_mainfile(filepath=A[0]); sc=A[1]; S=bpy.context.scene; C=bpy.data.collections; T=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/tex/'
def setm(n,base=None,**k):
    b=bsdf(bpy.data.materials[n]); I=b.inputs; mp=dict(metal='Metallic',rough='Roughness',coat='Coat Weight',es='Emission Strength')
    if base: 
        I['Base Color'].default_value=(*base,1)
    for a,v in k.items():
        if a=='emit': I['Emission Color'].default_value=(*v,1)
        else: I[mp[a]].default_value=v
def tint(c):
    for n in bpy.data.materials['glass'].node_tree.nodes:
        if n.type=='BSDF_TRANSPARENT': n.inputs[0].default_value=(*[v**.5 for v in c],1)
def hide(*names):
    for c in C:
        if any(c.name.startswith(n) for n in names): c.hide_render=True
def move(name,d,rot=None,piv=None):
    from mathutils import Matrix,Vector
    for c in C:
        if c.name.startswith(name):
            for o in c.objects:
                m=Matrix.Translation(d)
                if rot: m=m@Matrix.Translation(piv)@Matrix.Rotation(math.radians(rot[1]),4,rot[0])@Matrix.Translation([-p for p in piv])
                o.matrix_world=m@o.matrix_world
def split(name):
    import bmesh
    c=C[name]
    for o in list(c.objects):
        for s,k in((1,'L'),(-1,'R')):
            d=o.copy(); d.data=o.data.copy(); bm=bmesh.new(); bm.from_mesh(d.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().y*s<0],context='FACES'); bm.to_mesh(d.data); bm.free(); collection(name+k).objects.link(d)
        bpy.data.objects.remove(o)
def world(col,s=1): 
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=s; return w
def plane(size,loc,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=(size[0],size[1],1); o.data.materials.append(m); return o
def decal(img,color,size,loc,rot,rough=.5,alpha=1,emit=0):
    m=mat('decal'+img,color,rough=rough); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(T+img); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=alpha
    nt.links.new(t.outputs['Alpha'],mu.inputs[0]); nt.links.new(mu.outputs[0],bsdf(m).inputs['Alpha'])
    if emit: bsdf(m).inputs['Emission Color'].default_value=(*color,1); bsdf(m).inputs['Emission Strength'].default_value=emit
    return plane(size,loc,m,rot)
def cyc(col,rough=.5,back=-9,axis='x',r=3,h=9,w=60,front=30):
    """seamless studio sweep"""
    P=[(front,0)]+[(back+r-r*math.sin(a),r-r*math.cos(a)) for a in np.linspace(0,math.pi/2,24)]+[(back,h)]
    V=[(p,y,z) if axis=='x' else (y,p,z) for p,z in P for y in(-w/2,w/2)]; F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P)-1)]
    m=mat('cyc',col,rough=rough); return mkobj('cyc',V,F,m)
def view(exposure=0,look='AgX - Medium High Contrast',vt='AgX'):
    S.view_settings.view_transform=vt
    try: S.view_settings.look=look
    except Exception as e: print(e)
    S.view_settings.exposure=exposure
def steer(deg):
    from mathutils import Matrix
    for s in 'LR':
        for o in C['wheel_F'+s].objects:
            p=Matrix.Translation((1.38,(.85 if s=='L' else -.85),.352)); o.matrix_world=p@Matrix.Rotation(math.radians(deg),4,'Z')@p.inverted()@o.matrix_world
exec(open(T+'../scene_'+sc.split('_')[0]+'.py').read())
import json
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector as _V
bpy.context.view_layer.update()
def ctr(n):
    c=C[n]; P=[o.matrix_world@_V(b) for o in c.objects if not o.hide_render for b in o.bound_box]; q=sum(P,_V())/len(P); return q
OUT={}
for c in C:
    if c.name!='car' and len(c.objects):
        q=w2c(S,S.camera,ctr(c.name)); OUT[c.name]=[round(q.x*1920),round((1-q.y)*1080)]
for k,p in dict(faxle=(1.38,0,.35),raxle=(-1.3,0,.366),nose=(2.27,0,.35),tail=(-2.13,0,.6),L=(0,1.0,.4),R=(0,-1.0,.4)).items():
    q=w2c(S,S.camera,_V(p)); OUT[k]=[round(q.x*1920),round((1-q.y)*1080)]
json.dump(OUT,open(T+'../raw/'+sc+'.json','w'))
gpu(int(A[4]),(1920,1080),int(A[3])); S.cycles.use_denoising=True
render(A[2])

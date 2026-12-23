import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); hide=A[3].split(',') if len(A)>3 else []
for c in bpy.data.collections:
    if any(c.name.startswith(h) for h in hide if h): c.hide_render=True
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('floor',(.30,.30,.31),rough=.4))
w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.38,.42,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
area((0,0,4),(0,0,0),(5,1.6),350); area((0,6,2.0),(0,0,.5),(7,1.0),250); area((7,-2,2),(0,0,.5),(1,4),200); area((-7,2,2),(0,0,.5),(3,1),150)
gpu(64,(1280,720))
VW={'f34':((6.6,4.3,1.35),(0.0,0,.45),32),'side':((0,9.5,.9),(0,0,.55),29),'r34':((-6.6,4.2,1.7),(0,0,.45),32),'front':((9,0,.8),(0,0,.5),15),'rear':((-9,0,.9),(0,0,.5),15),'hi':((4.5,4,3.6),(0,0,.4),40),'whl':((2.6,3.2,.6),(1.38,.9,.36),18),'lamp':((4.2,1.9,1.0),(1.8,.72,.5),14),'tail':((-4.6,1.6,1.0),(-2,.1,.55),24),'eng':((-3.6,2.0,2.4),(-1.0,0,.5),24),'cab':((2.2,2.4,2.0),(.1,0,.6),30)}
for v in A[2].split(','):
    e,a,f=VW[v]; camera(e,a,f); render(f'{A[1]}/c_{v}.png')

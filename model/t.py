import sys; sys.path.insert(0,".")
from f1mech import *; import time
A=sys.argv[sys.argv.index('--')+1:]; h=float(A[0]); t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); mats();
build(h)
for c in bpy.data.collections:
    if len(A)>3 and any(c.name.startswith(q) for q in A[3].split(",")): c.hide_render=True
print('built',time.time()-t)
if len(A)>2: bpy.ops.wm.save_as_mainfile(filepath=A[2])
W=bpy.data.worlds.new('w'); bpy.context.scene.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); W.node_tree.nodes['Background'].inputs[1].default_value=.6
mkobj('gr',[(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[(0,1,2,3)],mat('gr',(.8,.8,.8),rough=.5))
area((0,3,5),(0,0,.3),(7,2),300); area((0,7,1.6),(0,0,.5),(8,1),150)
V=dict(side=((.25,16,.62),(.25,0,.62),20),q=((4.6,4.2,2.0),(.2,0,.35),42),rq=((-4.4,4.4,1.9),(-.1,0,.35),42),top=((.2,.01,9),(.2,0,0),36))
gpu(40,(1600,900),100); bpy.context.scene.view_settings.view_transform='Standard'
for v in A[1].split(','): camera(*V[v]); render(os.environ['S']+'/v_'+v+'.png')

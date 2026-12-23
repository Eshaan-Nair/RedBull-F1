import sys; sys.path.insert(0,'.')
from lib import *; from mathutils import Matrix,Vector
A=sys.argv[sys.argv.index('--')+1:]  # blend scene out pct samples
bpy.ops.wm.open_mainfile(filepath=A[0]); sc=A[1]; S=bpy.context.scene; C=bpy.data.collections
def mv(n,d):
    for q in n.split():
        for o in C[q].objects: o.location=Vector(o.location)+Vector(d)
def LR(n,x,y,z):
    for q in n.split(): mv(q+'L',(x,y,z)); mv(q+'R',(x,-y,z))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.93,.96,1,1); b.inputs[1].default_value=.42
m=mat('floor_sc',(.8,.8,.8),rough=.6); fl=mkobj('catch',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],m); fl.is_shadow_catcher=True
S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'
S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=.12
area((.2,-.3,4.6),(.2,0,0),(6.5,1.6),190); area((.3,6.5,3.6),(.2,0,.45),(7.5,.5),150); area((4.8,4.5,1.3),(1.5,0,.4),(1.2,2.0),60); area((-5,2.0,2.2),(-1.6,0,.5),(.8,2.2),70); area((0,-5,2.2),(0,0,.6),(7,.8),110).visible_glossy=False
if sc in('side','open'):
    D=14.; W=5.602; camera((.287,1+D,1.5),(.287,0,1.5),math.degrees(2*math.atan(W/2/D)),shift=(0,(1.125-1.5)/W))
if sc=='open':
    mv('cover ears cam',(0,0,1.02)); LR('pod_',0,.0,.60)
    area((-.6,3.2,1.2),(-.8,0,.35),(2.4,.5),45)
if sc=='full':
    for n in('driver','antenna'): C[n].hide_render=True
    u=.42; mv('tub',(.45,0,u)); mv('nose frontwing',(1.15,0,u-.12)); mv('halo',(.95,0,u+.42)); mv('mirrors',(.45,0,u+.28)); mv('seat',(.25,0,u+.70)); mv('wheel',(1.25,0,u+.30))
    mv('cover ears cam',(-.35,0,u+1.28)); mv('pod_L',(-.15,1.10,u-.22)); mv('pod_R',(-.05,-.95,u+.45)); LR('rad_',.05,.18,u); mv('battery',(.12,0,u)); mv('engine',(-.10,0,u+.28)); mv('turbo',(-.30,0,u+.72)); mv('gearbox',(-.62,0,u)); mv('rearwing',(-1.25,0,u-.05)); mv('crash',(-1.0,0,u-.02))
    LR('wheel_F',.75,.75,0); LR('hub_F',.75,.35,.0); LR('susp_F',.62,.12,.10); LR('wheel_R',-.75,.75,0); LR('hub_R',-.75,.38,.0); LR('susp_R',-.68,.12,.12); mv('fw_vanes',(.75,0,.22))
    camera((6.6,11.4,5.4),(.10,.10,.86),33.5); area((1,6.5,2.2),(0,0,.8),(6,1.2),130)
gpu(int(A[4]),(1920,1080),int(A[3])); render(A[2])

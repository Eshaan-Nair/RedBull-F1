"""five poses and the movement between them.  -- blend outdir pct samples what
what: poses | poses:2,3 | move:0:1 (frames from pose 0 to 1)"""
import sys,os; sys.path.insert(0,'.')
from lib import *; from mathutils import Matrix,Vector
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); OUT=A[1]; S=bpy.context.scene; C=bpy.data.collections
N=int(os.environ.get('N','66'))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.93,.96,1,1); b.inputs[1].default_value=.42
fl=mkobj('catch',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],mat('floor_sc',(.8,.8,.8),rough=.6)); fl.is_shadow_catcher=True
S.render.film_transparent=True; S.render.image_settings.color_mode='RGBA'; S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=.12
area((.2,-.3,4.6),(.2,0,0),(6.5,1.6),190); area((.3,6.5,3.6),(.2,0,.45),(7.5,.5),150); area((4.8,4.5,1.3),(1.5,0,.4),(1.2,2.0),60); area((-5,2.0,2.2),(-1.6,0,.5),(.8,2.2),70); area((0,-5,2.2),(0,0,.6),(7,.8),110).visible_glossy=False
La=area((-.6,3.2,1.2),(-.8,0,.35),(2.4,.5),45); Lb=area((1,6.5,2.2),(0,0,.8),(6,1.2),130)
D=14.; W=5.602; SIDE=((.287,1+D,1.5),(.287,0,1.5),math.degrees(2*math.atan(W/2/D)),(1.125-1.5)/W)
def P(**k): return {a:np.array(v,float) for a,v in k.items()}
u=.42
POSE=[
 dict(cam=SIDE,La=0,Lb=0,o={}),
 dict(cam=SIDE,La=45,Lb=0,o=P(cover=(0,0,1.02),ears=(0,0,1.02),cam=(0,0,1.02),pod_L=(0,0,.60),pod_R=(0,0,.60))),
 dict(cam=((.75,4.3,1.95),(-.86,-.02,.40),32,0),La=45,Lb=40,o=P(cover=(0,0,3.6),ears=(0,0,3.6),cam=(0,0,3.6),pod_L=(0,.9,3.0),pod_R=(0,-.6,3.3))),
 dict(cam=((6.3,9.6,3.5),(.08,.10,.52),32.5,0),La=45,Lb=100,o=P(cover=(-.3,0,4.2),ears=(-.3,0,4.2),cam=(-.3,0,4.2),pod_L=(0,1.0,4.2),pod_R=(0,-.6,4.2),wheel_FL=(.10,.85,0),wheel_FR=(.10,-.85,0),wheel_RL=(-.10,.85,0),wheel_RR=(-.10,-.85,0),fw_vanes=(0,0,.30))),
 dict(cam=((6.6,11.4,5.4),(.10,.10,.86),33.5,0),La=0,Lb=130,o=P(tub=(.45,0,u),antenna=(.45,0,u),nose=(1.15,0,u-.12),frontwing=(1.15,0,u-.12),halo=(.95,0,u+.42),mirrors=(.45,0,u+.28),seat=(.25,0,u+.70),driver=(.25,0,u+.70),wheel=(1.25,0,u+.30),
   cover=(-.35,0,u+1.28),ears=(-.35,0,u+1.28),cam=(-.35,0,u+1.28),pod_L=(-.15,1.10,u-.22),pod_R=(-.05,-.95,u+.45),rad_L=(.05,.18,u),rad_R=(.05,-.18,u),battery=(.12,0,u),engine=(-.10,0,u+.28),turbo=(-.30,0,u+.72),gearbox=(-.62,0,u),rearwing=(-1.25,0,u-.05),crash=(-1.0,0,u-.02),
   wheel_FL=(.75,.75,0),wheel_FR=(.75,-.75,0),hub_FL=(.75,.35,0),hub_FR=(.75,-.35,0),susp_FL=(.62,.12,.10),susp_FR=(.62,-.12,.10),wheel_RL=(-.75,.75,0),wheel_RR=(-.75,-.75,0),hub_RL=(-.75,.38,0),hub_RR=(-.75,-.38,0),susp_RL=(-.68,.12,.12),susp_RR=(-.68,-.12,.12),fw_vanes=(.75,0,.22)))]
NAMES=sorted({n for p in POSE for n in p['o']}); Z0=np.zeros(3); HOME={n:[(o,o.location.copy()) for o in C[n].objects] for n in NAMES}
cam=camera(*SIDE[:3],shift=(0,SIDE[3])); cd=cam.data
def ease(t): t=min(1,max(0,t)); return t*t*t*(t*(6*t-15)+10)
# parts leave one after another: small delays, in this order
ORDER=dict(cover=0,ears=0,cam=0,pod_L=.10,pod_R=.10,wheel_FL=0,wheel_FR=0,wheel_RL=.08,wheel_RR=.08,fw_vanes=.05,nose=.02,frontwing=.02,rearwing=.02,crash=.04,halo=.08,mirrors=.06,seat=.10,driver=.10,wheel=.10,engine=.14,turbo=.10,gearbox=.08)
def setpose(a,b,t):
    pa,pb=POSE[a],POSE[b]; e=ease(t)
    for n in NAMES:
        dl=ORDER.get(n,.06); k=ease((t-dl)/.84) if a!=b else 1; d=pa['o'].get(n,Z0)*(1-k)+pb['o'].get(n,Z0)*k
        for o,h in HOME[n]: o.location=h+Vector(d)
    ca,cb=pa['cam'],pb['cam']; at=np.array(ca[1])*(1-e)+np.array(cb[1])*e
    # swing the camera round the car, not straight through it
    va,vb=[np.array(c[0])-np.array(c[1]) for c in(ca,cb)]; ra,rb=[np.hypot(v[0],v[1]) for v in(va,vb)]; ta,tb=[math.atan2(v[1],v[0]) for v in(va,vb)]
    r=math.exp(math.log(ra)*(1-e)+math.log(rb)*e); th=ta*(1-e)+tb*e; eye=at+np.array([r*math.cos(th),r*math.sin(th),va[2]*(1-e)+vb[2]*e])
    ha,hb=[r_*math.tan(math.radians(c[2])/2) for r_,c in((ra,ca),(rb,cb))]; hw=ha*(1-e)+hb*e
    cam.location=eye; cam.rotation_euler=(Vector(at)-Vector(eye)).to_track_quat('-Z','Y').to_euler(); cd.angle=2*math.atan(hw/r); cd.shift_y=ca[3]*(1-e)+cb[3]*e
    La.data.energy=pa['La']*(1-e)+pb['La']*e; Lb.data.energy=pa['Lb']*(1-e)+pb['Lb']*e
gpu(int(A[3]),(1920,1080),int(A[2])); S.render.use_persistent_data=True; S.cycles.seed=3
import time; T=time.time(); os.makedirs(OUT,exist_ok=True)
if A[4].startswith('poses'):
    L=[int(x) for x in A[4].split(':')[1].split(',')] if ':' in A[4] else range(5)
    for i in L: setpose(i,i,1); render(f'{OUT}/pose{i}.png')
else:
    _,a,b=A[4].split(':'); a=int(a);b=int(b)
    for f in range(N+1):
        p=f'{OUT}/{a}{b}_{f:03d}.png'
        if os.path.exists(p): continue      # can be stopped and started again
        setpose(a,b,f/N); render(p)
print('seconds',round(time.time()-T,1))

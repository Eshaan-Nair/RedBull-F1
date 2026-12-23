setm('paint',(.018,.020,.030),metal=.7,rough=.26); setm('roof',(.008,.008,.010)); setm('accent',(.75,.02,.01)); setm('rim',(.03,.03,.034)); setm('red_light',es=26); setm('red_dim',es=2.2); tint((.12,.13,.15)); setm('display',es=0)
world((.10,.16,.26),.05)
m=mat('wet',(.020,.021,.024),rough=.3); n=m.node_tree; tc=n.nodes.new('ShaderNodeTexCoord'); a=n.nodes.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=.55; a.inputs['Detail'].default_value=6; r_=n.nodes.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].position=.42; r_.color_ramp.elements[0].color=(.03,.03,.03,1); r_.color_ramp.elements[1].position=.62; r_.color_ramp.elements[1].color=(.36,.36,.36,1)
n.links.new(tc.outputs['Object'],a.inputs['Vector']); n.links.new(a.outputs[0],r_.inputs[0]); n.links.new(r_.outputs[0],bsdf(m).inputs['Roughness'])
b=n.nodes.new('ShaderNodeTexNoise'); b.inputs['Scale'].default_value=130; b.inputs['Detail'].default_value=6; bp=n.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.004; n.links.new(tc.outputs['Object'],b.inputs['Vector']); n.links.new(b.outputs[0],bp.inputs['Height']); n.links.new(r_.outputs[0],bp.inputs['Strength']); n.links.new(bp.outputs[0],bsdf(m).inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=1); gp=bpy.context.object; gp.data.materials.append(m); gp.data.transform(__import__('mathutils').Matrix.Scale(300,4))
cw=mat('tube',(1,1,1),emit=(.62,.82,1),es=11); con=mat('conc',(.11,.115,.125),rough=.7)
def bx(c,s,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; o.data.materials.append(m); return o
for i in range(-3,16):   # portal frames of light, a tunnel running ahead of the car
    x=-2+5.2*i; 
    for s in(1,-1): bx((x,s*6.2,2.3),(.5,.5,4.6),con); bx((x-.27,s*5.93,2.2),(.03,.05,4.2),cw)
    bx((x,0,4.75),(.5,12.9,.5),con); bx((x-.27,0,4.48),(.03,11.6,.05),cw)
for s in(1,-1): bx((35,s*7.2,2.4),(110,.2,4.8),con)
bx((35,0,5.2),(110,14.5,.2),con)
area((-5.5,4.5,3.2),(-1.5,0,.6),(4,.25),130,(.75,.88,1)); area((-1,0,4.3),(-1,0,0),(5,1.0),150,(.7,.85,1))
for s in((1,-1) if not sc.endswith('full') else ()): area((2.4,s*.7,.5),(9,s*.9,.0),(.12,.05),260,(.9,.95,1),spread=70)
area((-6.5,-1.5,2.6),(-2.1,0,.6),(2.6,1.2),105,(.72,.86,1))
if not sc.endswith('full'): area((-4.2,0,.05),(-2.1,0,.6),(2.2,.3),14,(1,.05,.02))
v=sc.split('_')[1] if '_' in sc else ''
if not v:
    camera((-5.9,2.75,.70),(-.55,-.02,.72),44); view(.45)
else:
    setm('crackle',(.55,.012,.008),rough=.42); setm('accent_leather',(.40,.012,.008)); setm('gold',(.80,.80,.82),metal=1,rough=.18); setm('steel_dark',(.10,.105,.115),metal=.8,rough=.3); setm('leather',(.045,.045,.05)); setm('titanium',(.62,.50,.42),metal=1,rough=.22)
    split('p_door'); split('p_side_glass'); split('mirrors'); hide('p_underlayer')
    front=['p_front_clam','lamps','p_lamp_glass','frontpanel']; rear=['p_rear_clam','tailpanel','wing']; top=['p_canopy','p_screen','p_side_glass','details']; eng=['p_cover','louvres']
    def mv(L,d):
        for n in (L if isinstance(L,list) else [L]): move(n,d)
    if v=='lift':
        mv(front,(.05,0,.98)); mv('p_hood',(.05,0,1.22)); mv(rear,(-.12,0,.98)); mv(top,(0,0,1.02)); mv(eng,(0,0,1.13))
        for k in 'LR': mv(['p_door'+k,'mirrors'+k],(0,0,.98))
        area((-3.6,3.6,1.5),(-.9,0,.55),(2.6,.35),46,(.80,.90,1)); area((-.6,0,1.30),(-.8,0,.4),(2.8,.7),30,(.8,.9,1)); area((-4.6,-1.5,1.0),(-1.4,0,.5),(1.6,.25),35,(1,.25,.18))
        camera((-6.3,3.55,1.75),(-.30,-.05,.98),45)
    else:
        # pulled apart lengthwise, down the tunnel
        mv(rear,(-1.45,0,.16)); mv('diffuser',(-1.0,0,0)); mv('exhaust',(-.75,0,.42)); mv('gearbox',(-.35,0,.05)); mv('engine',(.05,0,.72)); mv(eng,(-.35,0,1.25)); mv('subframe_R',(-.35,0,0))
        mv(top,(1.0,0,1.12)); mv('seats',(1.0,0,.60)); mv('dash',(1.1,0,.50)); mv('tub',(1.0,0,0)); mv('fueltank',(.72,0,0)); mv(front,(3.0,0,.30)); mv('p_hood',(2.6,0,.95)); mv('splitter',(3.0,0,0)); mv('subframe_F',(2.3,0,0))
        for s,k in((1,'L'),(-1,'R')):
            mv(['p_door'+k,'mirrors'+k],(1.05,s*1.10,.15)); mv('wheel_R'+k,(-.35,s*.80,0)); mv('susp_R'+k,(-.35,s*.28,0)); mv('wheel_F'+k,(2.3,s*.80,0)); mv('susp_F'+k,(2.3,s*.28,0))
        for o in C['sills'].objects: o.location.x+=1.0; o.location.y+=.35*np.sign(np.mean([p[1] for p in o.bound_box]))
        for o in C['cooling'].objects:
            q=np.mean(np.array([list(p) for p in o.bound_box]),0)
            if q[0]>.95: o.location.x+=2.9
            elif abs(q[1])>.60: o.location.y+=.40*np.sign(q[1]); o.location.x+=.45
            else: o.hide_render=True
        for o in C['floor'].objects:
            x=np.mean([p[0] for p in o.bound_box]); o.location.x+=2.3 if x>1 else(-.35 if x<-1 else 1.0)
        for x,p in((-2.6,40),(0,50),(2.8,45)): area((x-.8,3.9,2.7),(x,0,.6),(2.2,.4),p,(.80,.90,1))
        area((.5,0,4.3),(.5,0,0),(7,1.2),70,(.75,.88,1)); area((-5.6,-2.2,1.0),(-1.6,0,.6),(1.6,.25),14,(1,.25,.18))
        camera((-6.9,5.35,1.95),(.20,-.25,.90),50)
    view(.45)

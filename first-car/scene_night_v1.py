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
for s in(1,-1): area((2.4,s*.7,.5),(9,s*.9,.0),(.12,.05),260,(.9,.95,1),spread=70)
area((-6.5,-1.5,2.6),(-2.1,0,.6),(2.6,1.2),105,(.72,.86,1)); area((-4.2,0,.05),(-2.1,0,.6),(2.2,.3),14,(1,.05,.02))
camera((-5.9,2.75,.70),(-.55,-.02,.72),44); view(.45)

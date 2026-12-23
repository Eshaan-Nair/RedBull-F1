setm('paint',(.006,.070,.045),metal=.55,rough=.30); setm('roof',(.006,.070,.045),metal=.55,rough=.30)
setm('accent',(.80,.50,.16),metal=1,rough=.3); setm('rim',(.62,.60,.56),metal=1,rough=.24); setm('leather',(.36,.17,.07)); setm('accent_leather',(.55,.40,.25)); tint((.42,.45,.44)); setm('led',es=5)
hide('wing')
w=world((1,1,1),1); nt=w.node_tree; g=nt.nodes.new('ShaderNodeTexGradient'); tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs[2],cr.inputs[0]); nt.links.new(cr.outputs[0],nt.nodes['Background'].inputs[0])
e=cr.color_ramp.elements; e[0].position=0;e[0].color=(1.0,.56,.34,1); e[1].position=.75; e[1].color=(.05,.17,.42,1)
for p,c in((.045,(1.0,.66,.46)),(.095,(.86,.72,.70)),(.165,(.46,.62,.80)),(.34,(.20,.40,.68))): q=e.new(p); q.color=(*c,1)
nt.nodes['Background'].inputs[1].default_value=.75
m=mat('salt',(.80,.72,.68),rough=.55); n=m.node_tree; vo=n.nodes.new('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=.95; tc=n.nodes.new('ShaderNodeTexCoord'); no=n.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=8
ad=n.nodes.new('ShaderNodeMixRGB'); ad.blend_type='ADD'; ad.inputs[0].default_value=.22; n.links.new(tc.outputs['Object'],no.inputs['Vector']); n.links.new(tc.outputs['Object'],ad.inputs[1]); n.links.new(no.outputs['Color'],ad.inputs[2]); n.links.new(ad.outputs[0],vo.inputs['Vector'])
rp=n.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=0; rp.color_ramp.elements[0].color=(1,1,1,1); rp.color_ramp.elements[1].position=.07; rp.color_ramp.elements[1].color=(0,0,0,1); n.links.new(vo.outputs[0],rp.inputs[0])
fine=n.nodes.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value=45; fine.inputs['Detail'].default_value=10; n.links.new(tc.outputs['Object'],fine.inputs['Vector'])
mx=n.nodes.new('ShaderNodeMixRGB'); mx.blend_type='ADD'; mx.inputs[0].default_value=.22; n.links.new(rp.outputs[0],mx.inputs[1]); n.links.new(fine.outputs[0],mx.inputs[2]); bp=n.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.022; bp.inputs['Strength'].default_value=.9; n.links.new(mx.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],bsdf(m).inputs['Normal'])
cm=n.nodes.new('ShaderNodeMixRGB'); cm.inputs[1].default_value=(.74,.62,.56,1); cm.inputs[2].default_value=(.96,.92,.89,1); n.links.new(rp.outputs[0],cm.inputs[0]); n.links.new(cm.outputs[0],bsdf(m).inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=1); gp=bpy.context.object; gp.data.materials.append(m); gp.data.transform(__import__('mathutils').Matrix.Scale(1600,4))
rng=np.random.default_rng(4)
for d,hh,col in((420,30,(.50,.30,.27)),(300,15,(.36,.20,.20))):
    xs=np.linspace(-420,420,500); y=sum(rng.uniform(.4,1)/k**1.05*np.sin(xs*k*.011+rng.uniform(0,6.3)) for k in range(1,60)); y=(y-y.min())/(y.max()-y.min())*hh
    V=np.concatenate([np.stack([xs,np.full(500,-d),np.full(500,-2.)],1),np.stack([xs,np.full(500,-d),y],1)]); F=[(i,i+1,501+i,500+i) for i in range(499)]
    mm=mat(f'mt{d}',(0,0,0),rough=1,emit=col,es=.85); mkobj('mt',V,F,mm); nt=mm.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=hh; cx=nt.nodes.new('ShaderNodeMixRGB'); cx.inputs[1].default_value=(.95,.62,.48,1); cx.inputs[2].default_value=(*col,1); nt.links.new(tc.outputs['Object'],sp.inputs[0]); nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],cx.inputs[0]); nt.links.new(cx.outputs[0],bsdf(mm).inputs['Emission Color'])
decal('salt.png',(.98,.90,.84),(8.6,2.867),(.12,-4.2,2.09),(math.pi/2,0,math.pi),rough=1,emit=.95).visible_shadow=False
sun=bpy.data.lights.new('sun','SUN'); sun.energy=5.2; sun.angle=math.radians(.9); sun.color=(1,.68,.42); so=bpy.data.objects.new('sun',sun); S.collection.objects.link(so)
from mathutils import Vector
so.rotation_euler=(-Vector((.62,.80,.27))).to_track_quat('-Z','Y').to_euler()
area((0,9,5.5),(0,0,.6),(9,2.2),260,(1,.86,.76))
camera((.25,14.5,.78),(.12,0,.93),25); view(.05,'None','Khronos PBR Neutral')

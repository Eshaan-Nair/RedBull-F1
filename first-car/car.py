import parts,panels,mech
from parts import *
def twill():
    n=256; k=8; im=bpy.data.images.new('twill',n,n); y,x=np.mgrid[0:n,0:n]; cx=x*k//n;cy=y*k//n; over=((cx+cy)%4)<2
    fx=(x*k/n)%1;fy=(y*k/n)%1; a=np.where(over,np.sin(np.pi*fy),np.sin(np.pi*fx)); v=np.where(over,.55,.16)*(.35+.65*a)*(.85+.15*np.sin(np.where(over,fy,fx)*2*np.pi*6))
    px=np.ones((n,n,4),F32); px[...,:3]=(v**1.0)[...,None]; im.pixels.foreach_set(px.ravel()); im.pack(); return im
def materials(P):
    """P: per direction overrides {name: kwargs}"""
    D=dict(
    paint=dict(base=(.45,.02,.01),metal=.3,rough=.32,coat=1), roof=dict(base=(.008,.008,.010),rough=.22,coat=1),
    louvre=dict(base=(.008,.008,.010),rough=.25,coat=1), black=dict(base=(.012,.012,.013),rough=.55), black_gloss=dict(base=(.008,.008,.009),rough=.12,coat=1), void=dict(base=(.001,.001,.001),rough=1),
    rubber=dict(base=(.018,.018,.019),rough=.62), rim=dict(base=(.055,.055,.06),metal=.9,rough=.26,coat=.4), disc=dict(base=(.17,.165,.16),metal=.75,rough=.36),
    accent=dict(base=(.75,.02,.01),rough=.28,coat=1), alu=dict(base=(.72,.73,.75),metal=1,rough=.24), alu_dark=dict(base=(.16,.165,.175),metal=1,rough=.36),
    steel=dict(base=(.60,.59,.57),metal=1,rough=.20), steel_dark=dict(base=(.05,.052,.056),metal=.6,rough=.34), cast=dict(base=(.40,.41,.43),metal=1,rough=.48), cast_l=dict(base=(.62,.63,.65),metal=1,rough=.40),
    crackle=dict(base=(.40,.015,.01),rough=.5), titanium=dict(base=(.55,.42,.32),metal=1,rough=.26), gold=dict(base=(.85,.55,.18),metal=1,rough=.22),
    mesh=dict(base=(.02,.02,.022),metal=.6,rough=.35), mirror=dict(base=(.9,.9,.9),metal=1,rough=.01), leather=dict(base=(.022,.020,.019),rough=.55), accent_leather=dict(base=(.32,.05,.02),rough=.6),
    white=dict(base=(.8,.8,.78),rough=.4), display=dict(base=(.005,.005,.008),rough=.08,emit=(.25,.5,1),es=.25),
    red_light=dict(base=(.5,0,0),emit=(1,.03,.01),es=14), red_dim=dict(base=(.25,.0,.0),rough=.15,emit=(1,.02,.01),es=.8), led=dict(base=(1,1,1),emit=(.9,.95,1),es=16), led_dim=dict(base=(1,1,1),emit=(.8,.9,1),es=2.5), led_lens=dict(base=(.6,.65,.7),rough=.03,emit=(.85,.92,1),es=2))
    M.clear()
    for k in D: d=dict(D[k]); d.update(P.get(k,{})); M[k]=mat(k,**d)
    # flakes in the paint
    if P.get('_flake',1):
        nt=M['paint'].node_tree; b=bsdf(M['paint']); n=nt.nodes.new('ShaderNodeTexVoronoi'); n.inputs['Scale'].default_value=1400; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],n.inputs['Vector'])
        nm=nt.nodes.new('ShaderNodeBump'); nm.inputs['Strength'].default_value=.05*P.get('_flake',1); nm.inputs['Distance'].default_value=.0004; nt.links.new(n.outputs['Color'],nm.inputs['Height']); nt.links.new(nm.outputs['Normal'],b.inputs['Normal'])
    # carbon
    m=mat('carbon',(.03,.03,.03),rough=.3,coat=1,coat_rough=.04); nt=m.node_tree; im=nt.nodes.new('ShaderNodeTexImage'); im.image=twill(); im.projection='BOX'; im.projection_blend=.1
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(28,28,28); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],im.inputs[0])
    ml=nt.nodes.new('ShaderNodeMixRGB'); ml.blend_type='MULTIPLY'; ml.inputs[0].default_value=1; ml.inputs[2].default_value=(*P.get('_carbon',(.10,.10,.105)),1); nt.links.new(im.outputs[0],ml.inputs[1]); nt.links.new(ml.outputs[0],bsdf(m).inputs['Base Color']); bsdf(m).inputs['Metallic'].default_value=.35; M['carbon']=m
    for n,s,d in(('crackle',500,.0006),('cast',220,.0006),('leather',420,.0004)):
        nt=M[n].node_tree; x=nt.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=s; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],x.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=d; nt.links.new(x.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],bsdf(M[n]).inputs['Normal'])
    for n,t in(('glass',P.get('_tint',(.30,.32,.34))),('lens',(.92,.94,.96)),('glass_rear',(.55,.57,.6))):
        m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); a=nt.nodes.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value=(*[c**.5 for c in t],1)
        g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.0; g.inputs[0].default_value=(1,1,1,1); fr=nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.12
        nt.links.new(fr.outputs['Fresnel'],mx.inputs[0]); nt.links.new(a.outputs[0],mx.inputs[1]);nt.links.new(g.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0]); M[n]=m
    return M
def build(h=.008,wing=True,mechs=True):
    root=collection('car'); g=lambda n:collection(n,root)
    if not M: materials({})
    c=g('body'); out=panels.build(h,c,M)
    for n in list(out):
        if n!='_S': o=out[n]; k=g('p_'+n); c.objects.unlink(o); k.objects.link(o)
    parts.wheels(g); parts.aero(g)
    if mechs: mech.engine(g); mech.suspension(g); mech.cooling(g)
    mech.tub(g); mech.interior(g)

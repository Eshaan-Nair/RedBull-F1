RED=(.52,.010,.006); v=sc.split('_')[1] if '_' in sc else ''
P_=(.56,.010,.005); setm('paint',P_,metal=.0,rough=.30); setm('roof',P_,rough=.30); setm('louvre',(.02,.004,.004))
G_=(.86,.52,.17)
setm('accent',G_,metal=1,rough=.25); setm('crackle',(.80,.44,.13),metal=1,rough=.40); setm('accent_leather',(.30,.03,.014)); tint((.10,.05,.05))
setm('rim',(.80,.50,.18),metal=1,rough=.26); setm('led',es=8); setm('display',(.005,.005,.005),es=0); setm('white',(.6,.6,.58))
cyc(RED,.62,back=-9,h=16,front=40,w=90); bsdf(bpy.data.materials['cyc']).inputs['Specular IOR Level'].default_value=.15; setm('carbon',rough=.42,coat=.35); setm('leather',(.05,.045,.04)); bsdf(bpy.data.materials['paint']).inputs['Specular IOR Level'].default_value=.55; bsdf(bpy.data.materials['roof']).inputs['Specular IOR Level'].default_value=.55; world(RED,.10); hide('wing')
if not v:
    steer(-14)
    # the word lies on the floor, square to the camera; the car is parked across it
    from mathutils import Vector
    eye=Vector((7.0,5.2,8.0)); at=Vector((.05,.10,.1)); a=math.atan2(eye.y-at.y,eye.x-at.x)
    decal('red.png',(.010,.003,.003),(8.15,2.717*1.95),(-.12,-.05,.003),(0,0,a+math.pi/2),rough=.5); bsdf(bpy.data.materials['decalred.png']).inputs['Specular IOR Level'].default_value=.12
    area((.6,-.4,5.2),(0.2,0,.3),(4.6,1.3),150,(1,.96,.93)); area((-1.5,6.5,3.2),(0,0,.5),(5,1.2),110,(1,.94,.9)); area((-5,-4.5,7.5),(0,0,0),(.5,.5),1250,(1,.94,.90)); area((-6.5,2.5,3.0),(-1.2,0,.7),(1.0,5),150,(1,.93,.88)); area((8,1,2.0),(1.5,0,.4),(4,.5),40)
    camera(eye,at,34); view(.25,'None','Khronos PBR Neutral')
else:
    split('p_door'); split('p_side_glass'); split('mirrors'); hide('p_underlayer')
    front=['p_front_clam','lamps','p_lamp_glass','frontpanel']; rear=['p_rear_clam','tailpanel']; top=['p_canopy','p_screen','p_side_glass']; eng=['p_cover','louvres']
    def mv(L,d,**k):
        for n in (L if isinstance(L,list) else [L]): move(n,d,**k)
    if v=='lift':
        mv(front,(.10,0,.92)); mv('p_hood',(.10,0,1.28)); mv(rear,(-.10,0,.92)); mv(top,(0,0,.98)); mv('details',(0,0,.98)); mv(eng,(0,0,1.10))
        for s,k in((1,'L'),(-1,'R')): mv(['p_door'+k,'mirrors'+k],(0,s*.0,.92))
        cam=((6.4,5.6,2.75),(.05,0,.74),37.5)
    if v=='full':
        mv(front,(1.35,0,.30)); mv('p_hood',(.80,0,1.12)); mv('splitter',(1.35,0,-.0)); mv(rear,(-1.55,0,.42)); mv('diffuser',(-1.55,0,.02)); mv(top,(.10,0,1.45)); mv('details',(.10,0,1.45)); mv(eng,(-.80,0,1.16))
        for s,k in((1,'L'),(-1,'R')):
            mv(['p_door'+k,'mirrors'+k],(.05,s*1.15,.12)); mv('wheel_F'+k,(.42,s*.80,0)); mv('wheel_R'+k,(-.62,s*.85,0)); mv('susp_F'+k,(.42,s*.30,.0)); mv('susp_R'+k,(-.62,s*.32,.0))
        mv('subframe_F',(.42,0,0)); mv('cooling',(0,0,0)); mv('seats',(0,0,.62)); mv('dash',(.05,0,.52)); mv('engine',(-.28,0,.72)); mv('gearbox',(-.62,0,.06)); mv('exhaust',(-.85,0,.42)); mv('subframe_R',(-.62,0,0)); 
        for s in 'x': pass
        for o in C['sills'].objects: 
            y=np.mean([p[1] for p in o.bound_box]); o.location.y+=.35*np.sign(y)
        for o in C['cooling'].objects:
            q=np.mean(np.array([list(p) for p in o.bound_box]),0)
            if q[0]>.95: o.location.x+=.95
            elif abs(q[1])>.60: o.location.y+=.42*np.sign(q[1])
            else: o.hide_render=True
        for o in C['floor'].objects:
            x=np.mean([p[0] for p in o.bound_box]); o.location.x+= .42 if x>1 else(-.62 if x<-1 else 0)
        cam=((8.6,7.2,5.6),(-.02,.0,.70),37)
    area((.6,-.4,6.4),(0.2,0,.3),(6.5,1.6),330,(1,.96,.93)); area((-1.5,7.5,3.6),(0,0,.8),(7,1.6),210,(1,.94,.9)); area((-5,-4.5,8.5),(0,0,0),(.6,.6),1300,(1,.94,.90)).visible_glossy=False; area((-7.5,2.5,3.4),(-1.2,0,.9),(1.0,5),150,(1,.93,.88)); area((3.5,4.5,1.0),(0,0,.45),(3.5,.7),75,(1,.93,.88)).visible_glossy=True; area((9,1,2.4),(1.5,0,.8),(5,.8),110); area((3,3,.6),(0,0,.4),(2,.5),14,(1,.9,.85))
    camera(*cam); view(.25,'None','Khronos PBR Neutral')

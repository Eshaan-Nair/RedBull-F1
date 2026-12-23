import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../first-car']
import car,parts
from parts import *
X=lambda p:(720-p)/233.3
Z=lambda p:(631-p)/226.
XF,XR=1.80,-1.80; RT=.345
def S(*p): return Spl([(X(a),b) for a,b in p])
def SZ(*p): return Spl([(X(a),Z(b)) for a,b in p])
def sec(y,z,t,b,w,n=3.): c=(t+b)/2;h=np.maximum((t-b)/2,.004); w=np.maximum(w,.004); return (((np.abs(y)/w)**n+(np.abs(z-c)/h)**n)**(1/n)-1)*np.minimum(w,h)
# ------- nose
n_t=SZ((58,572),(75,560),(95,549),(130,537),(180,521),(225,511),(265,503)); n_b=SZ((58,582),(75,585),(95,584),(130,575),(180,561),(225,553),(265,547)); n_w=S((58,.045),(75,.080),(95,.098),(130,.112),(180,.128),(225,.142),(265,.155))
def nose(x,y,z): return smax(sec(y,z,n_t(x),n_b(x),n_w(x),2.8),np.maximum(x-X(57),X(262)-x),.012)
# ------- survival cell
t_t=SZ((262,504),(300,496),(378,484),(440,478),(500,473),(545,476),(600,478),(660,472),(735,462)); t_b=SZ((262,548),(300,548),(378,552),(440,575),(500,598),(600,608),(735,608)); t_w=S((262,.155),(300,.168),(378,.200),(440,.232),(500,.268),(560,.315),(620,.335),(735,.32))
def hole(x,y,z,g=0):
    q=np.sqrt(((x-.50)/(.43-g))**2+(np.abs(y)/(.245-.07*sstep(.5,.95,x)-g))**2); return np.maximum((q-1)*.22,.17+g-z)
def tub(x,y,z):
    f=smax(sec(y,z,t_t(x),t_b(x),t_w(x),4.2),np.maximum(x-X(262.8),X(733)-x),.012); return smax(f,-hole(x,y,z),.022)
# ------- engine cover + sidepods
c_t=SZ((733,403),(745,401),(790,401),(860,402),(905,410),(960,427),(1010,445),(1070,472),(1130,500),(1190,520)); a_h=S((733,.26),(790,.30),(860,.34),(960,.34),(1070,.24),(1190,.12)); a_w=S((733,.120),(760,.125),(800,.115),(860,.100),(960,.088),(1070,.080),(1190,.055))
b_t=SZ((655,476),(735,468),(800,466),(900,474),(1000,492),(1100,514),(1190,535)); b_w=S((655,.335),(735,.345),(800,.34),(900,.30),(1000,.245),(1100,.185),(1190,.13)); b_b=SZ((655,628),(1000,624),(1100,600),(1190,565))
p_t=SZ((528,494),(545,491),(600,489),(680,492),(760,500),(850,517),(950,543),(1050,574),(1100,588)); p_b=SZ((528,506),(545,514),(580,528),(640,550),(720,578),(800,594),(900,602),(1100,606)); p_w=S((528,.66),(545,.69),(600,.715),(700,.715),(800,.69),(900,.62),(1000,.50),(1060,.40),(1100,.33))
def cover(x,y,z):
    a=sec(y,z,c_t(x),c_t(x)-a_h(x),a_w(x),2.5); a=smax(a,np.maximum(x-X(733)-.10*(.86-z)*(z<.86),0*z-9),.012); b=smax(sec(y,z,b_t(x),b_b(x),b_w(x),3.),x-X(655),.02)
    f=smin(a,b,.16)
    q=np.sqrt((y/.098)**2+((z-.905)/.080)**2); return smax(f,-np.maximum((q-1)*.08,X(790)-x),.014)
def pod(x,y,z):
    f=smax(sec(y,z,p_t(x),p_b(x),p_w(x),3.4),np.maximum(x-X(529)-.0*y,-1.65-x),.022)
    ay=np.abs(y); q=((np.abs(ay-.51)/.155)**5+(np.abs(z-.585)/.026)**5)**.2; return smax(f,-np.maximum((q-1)*.03,.38-x),.012)
def bodyf(x,y,z): return smin(cover(x,y,z),pod(x,y,z),.10)
# ------- floor
f_t=SZ((412,552),(430,545),(480,548),(540,560),(600,580),(700,600),(800,606),(1000,609),(1100,612)); f_w=S((412,.42),(430,.46),(500,.56),(600,.62),(800,.64),(950,.56),(1050,.42),(1100,.34))
FL=[(1.30,.0),(1.30,.70),(1.24,.76),(.9,.79),(-1.05,.79),(-1.25,.74),(-1.36,.58),(-1.5,.55),(-2.0,.55),(-2.0,0)]
FP=FL+[(a,-b) for a,b in FL[::-1][1:-1]]
def floor(x,y,z):
    rise=.24*sstep(-1.55,-2.12,x)+.05*sstep(1.0,1.3,x)*sstep(.3,.6,np.abs(y)); zz=z-rise
    pl=smax(rpoly(x,y,FP,.03),np.abs(zz-.062)-.010,.008)
    up=smax(sec(y,z,f_t(x),.05,f_w(x),4.),np.maximum(x-1.31,-1.55-x),.02)
    e=smax(np.abs(np.abs(y)-.785)-.006,np.maximum(np.abs(x+.05)-.85,np.abs(z-.075)-.028),.006)
    return smin(smin(pl,up,.05),e,.01)
def iso(name,f,lo,hi,h,m): return solid(name,f,lo,hi,h,m,True) if lo[1]==0 else solid(name,f,lo,hi,h,m)
def foil(c,th=.10,cam=.06,n=18):
    t=(1-np.cos(np.linspace(0,math.pi,n)))/2; y=5*th*(.2969*np.sqrt(t)-.126*t-.3516*t**2+.2843*t**3-.1015*t**4); k=-cam*4*t*(1-t)
    return [(a*c,(b+d)*c) for a,b,d in zip(t,k,y)]+[(a*c,(b-d)*c) for a,b,d in list(zip(t,k,y))[::-1][1:-1]]
def wing(name,ys,le,ch,ang,m,th=.10,cam=.08):
    secs=[]
    for y in ys:
        x0,z0=le(y); a=math.radians(ang(y)); secs.append([(x0-u*math.cos(a)+v*math.sin(a),y,z0+u*math.sin(a)+v*math.cos(a)) for u,v in foil(ch(y),th,cam)])
    return loft(name,secs,m,0)
def plate(name,pts,yf,th,m,b=.0025,n=1):
    return prism(name,pts,lambda x,z:(x,yf(x,z)-th/2,z),lambda x,z:(x,yf(x,z)+th/2,z),m,b)
def rnd(P,r=.02,n=6):
    out=[]; P=[np.array(p,float) for p in P]
    for i in range(len(P)):
        a,b,c=P[i-1],P[i],P[(i+1)%len(P)]; u=(a-b);v=(c-b); k=min(r,np.linalg.norm(u)*.45,np.linalg.norm(v)*.45); p=b+u/np.linalg.norm(u)*k; q=b+v/np.linalg.norm(v)*k
        for t in np.linspace(0,1,n): out.append(tuple((1-t)**2*p+2*t*(1-t)*b+t*t*q))
    return out
def pic(name,uv,L,R=None,rough=.36,coat=.25):
    """paint that is laid on from the side, like a real livery drawing"""
    m=mat(name,(.02,.03,.08),rough=rough,coat=coat,coat_rough=.12); nt=m.node_tree; N=nt.nodes.new; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sp.inputs[0]); cb=N('ShaderNodeCombineXYZ')
    for i,(o,(k,c)) in enumerate(zip((0,2),uv)):
        q=N('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=k; q.inputs[2].default_value=c; nt.links.new(sp.outputs[o],q.inputs[0]); nt.links.new(q.outputs[0],cb.inputs[i])
    def im(f): t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(H+'/tex/'+f,check_existing=True); t.extension='EXTEND'; nt.links.new(cb.outputs[0],t.inputs[0]); return t.outputs[0]
    a=im(L)
    if R:
        g=N('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=0; nt.links.new(sp.outputs[1],g.inputs[0]); mx=N('ShaderNodeMixRGB'); nt.links.new(g.outputs[0],mx.inputs[0]); nt.links.new(im(R),mx.inputs[1]); nt.links.new(a,mx.inputs[2]); a=mx.outputs[0]
    nt.links.new(a,bsdf(m).inputs['Base Color']); return m
def mats():
    car.materials({}); u=((-233.3/1306,723/1306),(226/265.,1-(631-370)/265.))
    M['livery']=pic('livery',u,'bodyL.png','bodyR.png'); M['tubp']=pic('tubp',u,'tubL.png','tubR.png'); M['plates']=pic('plates',u,'plateL.png','plateR.png')
    for n,x in(('tyreF',XF),('tyreR',XR)):
        k=1/(2*RT); M[n]=pic(n,((-k,.5+x*k),(k,0)),'tyre.png','tyre.png',.62,0)
    M['rauch']=pic('rauch',((-1/.31,.5+1.02/.31),(1/.124,.5-.174/.124)),'rauch.png','rauch.png',.3)
    M['navy']=mat('navy',(.0033,.0116,.0497),rough=.36,coat=.25,coat_rough=.12); M['yellow']=mat('yellow',(1,.55,.006),rough=.35,coat=.3); M['red']=mat('red',(.77,.006,.024),rough=.35,coat=.3)
    M['cbn']=mat('cbn',(.013,.013,.015),rough=.30,coat=.6,coat_rough=.10); M['cover_disc']=mat('cover_disc',(.012,.012,.013),rough=.38,coat=.2); M['tread']=mat('tread',(.016,.016,.017),rough=.72)
    M['visor']=mat('visor',(.01,.012,.03),metal=.7,rough=.06,coat=1); M['nomex']=mat('nomex',(.02,.035,.12),rough=.8); M['foil']=mat('foil',(.95,.62,.22),metal=1,rough=.30); M['copper']=mat('copper',(.85,.36,.18),metal=1,rough=.25); M['orange']=mat('orange',(1,.20,.01),rough=.35)
def wheels(g):
    for n,x,yo,W in(('F',XF,1.0,.305),('R',XR,1.0,.405)):
        for s in(1,-1):
            k=n+('L' if s>0 else 'R'); use(g('wheel_'+k)); c=(x,s*yo,RT); ax=(0,-s,0); R=RT
            pr=[(.030,.222),(.012,.232),(.004,.250),(.000,.275),(.003,.300),(.012,.322),(.026,.337),(.045,.344),(.07,.3455)]; back=[(W-a,b) for a,b in pr[::-1]]
            lathe('tyre',c,ax,pr+[(W/2,.3462)]+back+[(W-.03,.215),(.03,.215)],'tyre'+n,160,close=True)
            lathe('rimlip',c,ax,[(.030,.214),(.018,.2235),(.012,.221),(.018,.212),(.040,.205),(W-.04,.205),(W-.04,.214)],'cbn',128,close=True)
            lathe('disc',c,ax,[(.026,.2105),(.0235,.206),(.028,.200),(.034,.17),(.032,.12),(.020,.078),(.010,.060),(.012,.045),(.028,.040),(.040,.038),(.040,0)],'cover_disc',128)
            lathe('step',c,ax,[(.0275,.196),(.0255,.193),(.0265,.190),(.031,.190)],'cbn',128)
            for i in range(12):
                a=2*math.pi*i/12; lathe('fast',(x+.193*math.cos(a),s*(yo-.0285),RT+.193*math.sin(a)),(0,s,0),[(0,.0045),(.0025,.0042),(.003,0)],'steel_dark',12)
            lathe('nutring',(x,s*(yo-.012),RT),(0,s,0),[(0,.043),(.006,.043),(.008,.040),(.008,.033),(0,.031)],'yellow',64,close=True)
            lathe('nut',(x,s*(yo-.030),RT),(0,s,0),[(0,.030),(.014,.028),(.017,.022),(.020,.012),(.020,0)],'steel',12); 
            for i in range(6): a=math.pi*i/3; rod('pin',(x+.020*math.cos(a),s*(yo-.03),RT+.020*math.sin(a)),(x+.020*math.cos(a),s*(yo-.006),RT+.020*math.sin(a)),.0035,'alu',10)
            # brake drum, disc and hub: seen when the wheel comes off
            use(g('hub_'+k)); yi=yo-W+.03
            lathe('drum',(x,s*(yi-.03),RT),(0,s,0),[(0,.10),(.0,.165),(.012,.180),(.13,.184),(.14,.178),(.14,.150),(.12,.146)],'cbn',96); lathe('bdisc',(x,s*(yi+.10),RT),(0,s,0),[(0,.140),(.030,.140),(.030,.085),(0,.085)],'disc',96,close=True)
            for i in range(60):
                a=2*math.pi*i/60; rod('vent',(x+.1385*math.cos(a),s*(yi+.115),RT+.1385*math.sin(a)),(x+.1408*math.cos(a),s*(yi+.115),RT+.1408*math.sin(a)),.0045,'void',8)
            lathe('bell',(x,s*(yi+.08),RT),(0,s,0),[(0,.088),(.055,.084),(.06,.05),(.09,.042),(.14,.036),(.16,.030),(.16,0)],'gold',64); box('caliper',(x-.115 if n=='F' else x+.115,s*(yi+.115),RT+.03),(.055,.075,.15),'red',b=.014)
            tube('duct',[(x+.13,s*(yi-.02),RT+.05),(x+.19,s*(yi-.05),RT+.05),(x+.23,s*(yi-.07),RT+.06)],[.06,.052,.056],'cbn',24)
def rods(g):
    A=lambda n,a,b,c=.052,m='cbn':armf(n,a,b,c,m)
    for s in(1,-1):
        L='L' if s>0 else 'R'; use(g('susp_F'+L)); P=lambda x,y,z:(x,s*y,z)
        A('a',P(1.80,.70,.475),P(1.62,.18,.60)); A('a',P(1.80,.70,.475),P(2.03,.15,.545)); A('a',P(1.80,.70,.215),P(1.58,.19,.435)); A('a',P(1.80,.70,.215),P(2.03,.14,.40)); A('push',P(1.80,.67,.235),P(1.74,.17,.625),.040); A('steer',P(1.93,.69,.37),P(1.93,.15,.47),.036)
        use(g('susp_R'+L)); A('a',P(-1.80,.60,.49),P(-1.45,.12,.51)); A('a',P(-1.80,.60,.49),P(-2.0,.09,.50)); A('a',P(-1.80,.60,.20),P(-1.42,.13,.27)); A('a',P(-1.80,.60,.20),P(-1.98,.09,.26)); A('pull',P(-1.80,.58,.46),P(-1.52,.14,.24),.036); A('toe',P(-1.93,.60,.31),P(-1.98,.09,.33),.036)
        rod('axle',P(-1.80,.10,.355),P(-1.80,.62,.35),.022,'steel',28); lathe('cv',P(-1.80,.11,.355),(0,s,0),[(0,.05),(.04,.052),(.07,.042),(.075,.022)],'rubber',36)
        use(g('fw_vanes'))  # the little winglets over the front tyres
        def arc(u,v,s=s):
            a=math.radians(52+76*u); rr=RT+.030+.012*math.sin(math.pi*u); return (XF+rr*math.cos(math.pi-a) if 0 else XF-rr*math.cos(math.pi-a)*-1*-1,s*(.665+.15*v*(.55+.45*math.sin(math.pi*u))),RT+rr*math.sin(a)+.022*v)
        sheet('vane',arc,np.linspace(0,1,26),np.linspace(0,1,8),'cbn',.007)
        plate('vaneup',rnd([(1.98,.60),(1.96,.72),(1.86,.80),(1.62,.78),(1.60,.70),(1.78,.67)],.03),lambda x,z:s*.665,.008,'cbn')
def armf(name,a,b,c,m):
    a=np.array(a,float);b=np.array(b,float); F=foil(c,.30,0,14); secs=[]
    for t in np.linspace(0,1,8): p=a+(b-a)*t; k=1+.25*(2*t-1)**4; secs.append([(p[0]+c*k*.5-u*k,p[1],p[2]+v*k) for u,v in F])
    return loft(name,secs,m,0)
def aero(g):
    use(g('frontwing')); ys=np.linspace(-.955,.955,61); b=lambda y:1-min(1,abs(y)/.16)**2 if abs(y)<.16 else 0
    ay=lambda y:abs(y)/.955; X0=lambda y:2.985-.29*ay(y)**1.6; k=lambda y:1-.18*ay(y)
    wing('e1',ys,lambda y:(X0(y),.135+.045*math.exp(-(y/.16)**2)+.012*ay(y)),lambda y:.235*k(y),lambda y:7,'cbn')
    wing('e2',ys,lambda y:(X0(y)-.205*k(y),.172+.045*math.exp(-(y/.16)**2)+.012*ay(y)),lambda y:.185*k(y),lambda y:17-5*ay(y),'red')
    for s in(1,-1):
        yy=[s*q for q in np.linspace(.10,.955,34)]
        wing('e3',yy,lambda y:(X0(y)-.360*k(y),.232+.02*ay(y)),lambda y:.155*k(y),lambda y:29-14*ay(y),'navy'); wing('e4',yy,lambda y:(X0(y)-.480*k(y),.312-.02*ay(y)),lambda y:.135*k(y),lambda y:42-20*ay(y),'navy')
        ep=rnd([(X(68),Z(599)),(X(84),Z(578)),(X(104),Z(549)),(X(124),Z(529)),(X(142),Z(521)),(X(176),Z(519)),(X(179),Z(560)),(X(177),Z(603)),(X(130),Z(605))],.05)
        plate('endp',ep,lambda x,z:s*(.965+.030*sstep(2.75,2.35,x)-.03*sstep(.2,.45,z)),.011,'plates'); plate('foot',rnd([(2.80,.115),(2.33,.105),(2.33,.118),(2.80,.128)],.004),lambda x,z:s*.975,.07,'cbn')
        sheet('dive',lambda u,v:(2.62-.36*u,s*(.975+.075*v*math.sin(math.pi*min(1,u*1.15+.1))**.5 if u<.8 else .975+.075*v*.6),.262+.05*u**2+.004*v),np.linspace(0,1,20),np.linspace(0,1,5),'navy',.006)
        for q in(.30,.55,.78): 
            for d in(.20,.35,.47): x=X0(q)-d*k(q); plate('br',rnd([(x+.035,.16+d*.22),(x+.02,.19+d*.33),(x-.045,.19+d*.36),(x-.03,.155+d*.26)],.008),lambda a,c:s*q,.005,'alu_dark',.001)
        plate('pyl',rnd([(2.84,.20),(2.80,.31),(2.60,.38),(2.55,.25),(2.70,.20)],.02),lambda a,c:s*.070,.014,'livery')
    # rear wing
    use(g('rearwing')); ys=np.linspace(-.49,.49,41); bow=lambda y:-.085*(abs(y)/.49)**5
    wing('main',ys,lambda y:(-1.98,.800-.055*(1-(abs(y)/.49)**2)+bow(y)),lambda y:.27,lambda y:13+3*(abs(y)/.49),'cbn',.11,.16); wing('flap',ys,lambda y:(-2.205,.862-.045*(1-(abs(y)/.49)**2)+bow(y)),lambda y:.15,lambda y:46,'navy',.10,.08)
    for s in(1,-1):
        ep=rnd([(X(1163),Z(449)),(X(1190),Z(444)),(X(1287),Z(447)),(X(1277),Z(492)),(X(1266),Z(530)),(X(1218),Z(541)),(X(1205),Z(560)),(X(1187),Z(560)),(X(1192),Z(520)),(X(1181),Z(488))],.035)
        plate('rep',ep,lambda x,z:s*(.500-.03*sstep(.45,.28,z)),.012,'plates')
        wing('beam',[s*q for q in np.linspace(.03,.48,12)],lambda y:(-1.98,.365+.05*abs(y)),lambda y:.17,lambda y:16,'cbn'); wing('beam2',[s*q for q in np.linspace(.03,.48,12)],lambda y:(-2.12,.425+.05*abs(y)),lambda y:.11,lambda y:34,'cbn')
        plate('swan',rnd([(-1.86,.42),(-1.90,.72),(-1.99,.91),(-2.10,.94),(-2.17,.90),(-2.15,.845),(-2.08,.86),(-2.01,.80),(-1.98,.60),(-1.98,.42)],.05),lambda x,z:s*.055,.014,'cbn')
    box('drs',(-2.10,0,.925),(.16,.05,.05),'cbn',b=.02); 
    use(g('crash')); loft('crashbox',[[(x,w*math.copysign(abs(math.cos(a))**.6,math.cos(a)),.33+h*math.copysign(abs(math.sin(a))**.6,math.sin(a))) for a in np.linspace(0,2*math.pi,28,endpoint=False)] for x,w,h in((-1.95,.085,.075),(-2.15,.07,.062),(-2.34,.055,.05),(-2.36,.048,.043))],'cbn',0)
    box('rainlight',(-2.362,0,.33),(.012,.05,.07),'red_light',b=.004)
    lathe('tailpipe',(-1.86,0,.50),(-1,0,-.10),[(0,.055),(.30,.060),(.52,.062),(.52,.056),(.30,.054),(0,.050)],'titanium',56,close=True)
    # fences and floor furniture
    use(g('floor'))
    for s in(1,-1):
        pf=rnd([(X(414),Z(619)),(X(420),Z(538)),(X(432),Z(541)),(X(470),Z(552)),(X(520),Z(570)),(X(562),Z(594)),(X(596),Z(612)),(X(596),Z(619))],.03)
        F_=lambda x,z:s*(.70+.075*sstep(1.3,.9,x)-.05*sstep(.12,.4,z))
        plate('fence',pf,F_,.009,'cbn'); 
        for q,h in((.40,.30),(.50,.33),(.60,.35)): plate('fence2',rnd([(1.38,.06),(1.36,h),(1.20,h+.03),(1.0,.10),(1.0,.06)],.03),lambda x,z:s*(q+.10*sstep(1.4,1.0,x)),.008,'cbn')
        sheet('rauch',lambda u,v:(1.02+.155*u*(1-v**2)**.5 ,F_(1.02+.155*u*(1-v*v)**.5,.174+.062*v)+s*.0058,.174+.062*v),np.linspace(-1,1,40),np.linspace(-.9999,.9999,24),'rauch')
        for i in range(4): plate('strake',rnd([(-1.62,.08),(-1.62,.13),(-2.10,.36),(-2.12,.10)],.015),lambda x,z:s*(.12+.12*i),.006,'cbn')
        plate('diffside',rnd([(-1.45,.05),(-1.50,.12),(-1.95,.34),(-2.17,.40),(-2.20,.06)],.03),lambda x,z:s*.555,.009,'cbn')
        for i in range(5): plate('edge',rnd([(-.2-.17*i,.075),(-.23-.17*i,.125),(-.34-.17*i,.115),(-.35-.17*i,.075)],.012),lambda x,z:s*(.775),.005,'cbn')
    box('plank',(-.2,0,.040),(2.9,.30,.012),'steel_dark',b=.003)
def fin(g):
    use(g('cover')); solid('duct',lambda x,y,z:np.maximum((np.sqrt((y/.096)**2+((z-.905)/.078)**2)-1)*.08,np.abs(x+.20)-.012),(-.23,-.12,.80),(-.17,.12,1.0),.004,'void'); solid('ductin',lambda x,y,z:np.maximum(np.abs((np.sqrt((y/.0955)**2+((z-.905)/.0775)**2)-1)*.08)-.0012,np.maximum(x+.105,-.20-x)),(-.21,-.12,.80),(-.09,.12,1.0),.0025,'cbn')
    use(g('cover')); plate('fin',rnd([(X(870),Z(410)),(X(885),Z(402)),(X(920),Z(406)),(X(1000),Z(428)),(X(1072),Z(456)),(X(1088),Z(486)),(X(1060),Z(480)),(X(960),Z(440))],.03),lambda x,z:0*x,.012,'navy',.004)
def cockpit(g):
    use(g('halo'))
    def hal(x,y,z):
        P=[tuple(q) for q in catmull([(1.02,0,.65),(.93,0,.735),(.80,0,.822),(.66,.02,.878)],8)]; f=9.
        for a,b in zip(P,P[1:]): f=smin(f,cap(x,y*.75,z,(a[0],a[1]*.75,a[2]),(b[0],b[1]*.75,b[2]),.021),.03) if not np.isscalar(f) else cap(x,y*.75,z,a,b,.021)
        Q=catmull([(.70,.0,.868),(.62,.13,.884),(.42,.255,.880),(.15,.315,.845),(-.05,.300,.795),(-.13,.27,.74),(-.17,.25,.69)],14); ay=np.abs(y)
        r=9.
        for a,b in zip(Q,Q[1:]): r=np.minimum(r,cap(x,ay,z,a,b,.029))
        return smin(f,r,.03)
    solid('halo',hal,(-.24,-.38,.62),(1.06,.38,.95),.006,'navy')
    use(g('mirrors'))
    for s in(1,-1):
        solid('mir',lambda x,y,z:smax(sb(x,y*s,z,(.62,.56,.745),(.11,.20,.070),.030),-sb(x,y*s,z,(.55,.56,.745),(.05,.17,.048),.012),.004),(.52,min(s*.42,s*.70),.68),(.72,max(s*.42,s*.70),.81),.004,'navy'); box('mg',(.578,s*.56,.745),(.004,.168,.046),'mirror',b=.001)
        armf('stalk',(.64,s*.47,.72),(.66,s*.27,.665),.05,'cbn'); armf('stalk2',(.62,s*.60,.715),(.66,s*.60,.60),.045,'cbn')
    use(g('cam')); loft('tcam',[[(x,w*math.copysign(abs(math.cos(a))**.5,math.cos(a)),1.06+h*math.copysign(abs(math.sin(a))**.5,math.sin(a))) for a in np.linspace(0,2*math.pi,20,endpoint=False)] for x,w,h in((-.088,.070,.024),(-.094,.080,.030),(-.21,.080,.032),(-.255,.060,.024))],'cbn',.0); box('tpost',(-.17,0,1.03),(.09,.03,.07),'cbn',b=.01)
    for s in(1,-1): box('lens',(-.092,s*.045,1.066),(.012,.028,.028),'visor',b=.006)
    use(g('ears'))
    for s in(1,-1): wing('ear',[s*q for q in np.linspace(.10,.235,8)],lambda y:(X(765)-.12*(abs(y)-.1),.945-.05*(abs(y)-.1)),lambda y:.17-.5*(abs(y)-.1),lambda y:-3,'cbn',.16,0)
    use(g('antenna')); 
    for x,h in((X(417),.13),(X(472),.09)): rod('ant',(x,0,t_t(x)-.01),(x,0,t_t(x)+h),.0028,'steel_dark',8)
    for z in(.03,.055): pass
    use(g('driver'))
    def hel(x,y,z): return smax(np.sqrt(((x-.21)/.150)**2+(y/.125)**2+((z-.715)/.140)**2)*.125-.125,.60-z,.03)
    solid('helmet',hel,(.03,-.15,.58),(.38,.15,.89),.004,'yellow'); solid('visor',lambda x,y,z:np.maximum(np.maximum(hel(x,y,z)-.004,.245-x),np.abs(z-.732)-.032),(.2,-.15,.69),(.40,.15,.81),.004,'visor')
    solid('suit',lambda x,y,z:smin(cap(x,y,z,(.10,-.10,.52),(.10,.10,.52),.11),smin(cap(x,np.abs(y),z,(.14,.17,.50),(.42,.19,.42),.052),cap(x,np.abs(y),z,(.42,.19,.42),(.62,.09,.50),.044),.04),.06),(-.05,-.28,.36),(.70,.28,.66),.006,'nomex')
    use(g('wheel')); solid('swheel',lambda x,y,z:smin(smax(sb(x,y,z,(.665,0,.535),(.028,.20,.115),.012),-sb(x,y,z,(.65,0,.60),(.05,.09,.02),.01),.006),cap(x,np.abs(y),z,(.665,.125,.485),(.665,.125,.585),.019),.012),(.62,-.16,.45),(.71,.16,.62),.0035,'cbn')
    box('lcd',(.649,0,.545),(.004,.085,.045),'display',b=.001); rng=np.random.default_rng(1)
    for y,z,m in((-.07,.565,'red'),(-.07,.53,'yellow'),(-.07,.50,'accent'),(.07,.565,'yellow'),(.07,.53,'red'),(.07,.50,'white'),(-.03,.495,'orange'),(.03,.495,'white')): lathe('btn',(.651,y,z),(-1,0,0),[(0,.0085),(.008,.008),(.010,0)],m,20)
    use(g('seat')); solid('seat',lambda x,y,z:smax(smax(sb(x,y,z,(.30,0,.36),(.72,.44,.42),.10),-smin(cap(x,y,z,(.15,0,.60),(.30,0,.36),.17),cap(x,y,z,(.30,0,.38),(.75,0,.42),.165),.10),.02),z-(.36+.22*sstep(.35,.0,x)),.02),(-.1,-.24,.14),(.70,.24,.62),.007,'cbn')

def panel(name,f,lo,hi,h,cuts,m,t=.006,seam=False):
    V,T=isosurf(f,lo,hi,h); V=project(f,V,4)
    for c in cuts: V,T=clip(V,T,c(*V.T))
    V,T=weld(V,T); N=normals(f,V); k=len(T); V,T,N=shell(V,T,N,t,.0016,seam); o=mkobj(name,V,T,M[m],N,parts.COL); o.data.materials.append(M['cbn']); ix=np.zeros(len(T),np.int32); ix[-k:]=1; o.data.polygons.foreach_set('material_index',ix); return o
def bodywork(g,h):
    lo,hi=(-2.0,-.78,.05),(.92,.78,1.06); T=lambda x,y,z:-tub(x,y,z)-.004      # drop what is buried in the cell
    ln=SZ((733,471),(800,478),(860,482.5),(960,483.5),(1070,485),(1130,503),(1190,521)); CV=lambda x,y,z:np.maximum(ln(x)-z,x+.005); gap=lambda x,y,z:np.minimum(x,.25-np.abs(y)); end=lambda x,y,z:-1.93-x; fl=lambda x,y,z:-floor(x,y,z)-.004
    use(g('cover')); panel('cover',bodyf,lo,hi,h,[T,lambda x,y,z:CV(x,y,z)+.0012,end],'livery')
    for s,k in((1,'L'),(-1,'R')): use(g('pod_'+k)); panel('pod',bodyf,lo,hi,h,[T,lambda x,y,z:-y*s,lambda x,y,z:-CV(x,y,z)+.0012,gap,end,fl],'livery')

def oneside(n):
    for o in bpy.data.objects:
        if o.name.startswith(n):
            o.data.materials.append(M['navy'])
            for p in o.data.polygons:
                if p.normal.y*p.center.y<0: p.material_index=1

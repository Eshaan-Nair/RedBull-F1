from f1 import *
def V3(*a): return np.array(a,float)
def ring(name,c,ax,n,R,r,m='steel',h=.006):
    d,u,v=frame(ax)
    for i in range(n): a=2*math.pi*i/n; lathe(name,V3(*c)+(u*math.cos(a)+v*math.sin(a))*R,ax,[(0,r),(h,r*.95),(h,0)],m,6)
def engine(g):
    use(g('engine')); a0,a1=-.94,-.47; cx=(a0+a1)/2; L=a1-a0; th=math.radians(45); O=.17
    uv=lambda ay,z:(ay*math.sin(th)+(z-O)*math.cos(th),ay*math.cos(th)-(z-O)*math.sin(th))
    def blk(x,y,z):
        ay=np.abs(y); u,v=uv(ay,z); f=sb(x,y,z,(cx,0,.155),(L+.02,.25,.15),.025); f=smin(f,sb(x,v,u,(cx,0,.13),(L,.15,.26),.012),.03)
        for i in range(8): f=smin(f,sb(x,ay,z,(a0+.03+i*(L-.06)/7,.12,.15),(.009,.05,.13),.003),.010)
        return smin(f,sb(x,ay,z,(cx,.09,.095),(L-.02,.12,.03),.008),.015)
    solid('block',blk,(a0-.05,-.34,.05),(a1+.05,.34,.46),.0055,'cast')
    lathe('damper',(a1+.012,0,.17),(1,0,0),[(0,.075),(.018,.075),(.020,.06),(.03,.055),(.03,0)],'steel_dark',48); ring('db',(a1+.042,0,.17),(1,0,0),8,.035,.006)
    for s in(1,-1):
        d=V3(0,s*math.sin(th),math.cos(th)); a=V3(0,s*math.cos(th),-math.sin(th)); lo=(a0-.04,min(0,s*.46),.25);hi=(a1+.04,max(0,s*.46),.64)
        def head(x,y,z):
            u,v=uv(y*s,z); f=sb(x,v,u,(cx,0,.30),(L+.01,.18,.085),.012)
            for i in range(3): f=smin(f,sb(x,v,u,(a0+L*(i+.5)/3,.095,.29),(.085,.03,.055),.01),.012)
            return f
        solid('head',head,lo,hi,.005,'cast_l')
        def cov(x,y,z):
            u,v=uv(y*s,z); f=sb(x,v,u,(cx,0,.36),(L-.01,.165,.06),.02); f=smin(f,smin(sb(x,v,u,(cx,.046,.385),(L-.04,.055,.05),.018),sb(x,v,u,(cx,-.046,.385),(L-.04,.055,.05),.018),.02),.02)
            for i in range(7): f=smax(f,-sb(x,v,u,(a0+.05+i*(L-.1)/6,0,.402),(.009,.30,.018),.003),.004)
            return f
        solid('camcover',cov,lo,hi,.004,'crackle')
        for i in range(3):
            x=a0+L*(i+.5)/3; c=V3(x,0,O)+d*.395; lathe('coil',c,d,[(-.02,.017),(.014,.017),(.016,.012),(.034,.012),(.034,0)],'black_gloss',22); tube('lead',[c+d*.03,c+d*.05+a*.015,c+d*.03-a*.05+V3(.03,0,0),c-a*.10+V3(.05,0,0)],.005,'orange',10,6)
            # exhaust: three pipes, one collector, up to the turbo
            p=V3(x,0,O)+d*.285+a*.105; k=(x-a0)/L; col=V3(-1.02,s*(.235+.028*(i%2)),.30+.045*i)
            tube('hdr',[p-a*.02,p+a*.045,p+a*.075+V3(-.03,0,-.03),V3((x+col[0])/2,s*(.345+.012*i),.24+.045*i),V3(-.96,s*.31,.28+.035*i),col],.021,'titanium',20,10); lathe('hf',p-a*.004,a,[(0,.034),(.009,.034),(.009,.022)],'steel',6)
        tube('coll',[(-1.0,s*.245,.345),(-1.07,s*.20,.385),(-1.10,s*.13,.43),(-1.09,s*.07,.455)],[.056,.044,.040,.040],'titanium',30)
        for i in range(8):
            for q in(1,-1): lathe('cb',V3(a0+.02+i*(L-.04)/7,0,O)+d*.327+a*.084*q,d,[(0,.006),(.006,.0057),(.006,0)],'steel',6)
        rod('rail',(a0+.02,s*.10,.455),(a1-.02,s*.10,.455),.010,'accent',20)
        lathe('oilf',(a1-.10,s*.19,.12),(0,s,0),[(0,.036),(.06,.036),(.066,.030),(.066,0)],'orange',40)
    # plenum in carbon with a red spine
    def plen(x,y,z): return smax(sb(x,y,z,(cx,0,.525),(L-.03,.20-.0*z,.12),.05),-sb(x,y,z,(cx,0,.60),(L-.14,.09,.05),.02),.01)
    solid('plenum',plen,(a0-.02,-.13,.44),(a1+.02,.13,.61),.004,'cbn'); box('plid',(cx,0,.577),(L-.16,.075,.008),'accent',b=.003)
    for i in range(3): 
        for s in(1,-1): x=a0+L*(i+.5)/3; tube('run',[(x,s*.05,.49),(x,s*.085,.445),(x,s*.10,.40)],.026,'cast_l',20)
    # turbo and electric motor
    use(g('turbo')); T=lambda n,x,R,r,w,m:solid(n,lambda X_,y,z:smin(smax(np.sqrt((np.hypot(y,z-.50)-R)**2+(X_-x)**2)-r*(1.05+.35*np.arctan2(z-.5,y)/math.pi),-9+0*y,.01),smax(np.hypot(y,z-.50)-R,np.abs(X_-x)-w,.01),.02),(x-.09,-.19,.31),(x+.09,.19,.69),.0045,m)
    T('turbine',-1.10,.078,.038,.03,'titanium'); T('compressor',-1.00,.085,.034,.03,'alu')
    lathe('mguh',(-1.075,0,.50),(1,0,0),[(0,.06),(.05,.06),(.05,.05)],'copper',48); lathe('cin',(-.985,0,.50),(1,0,0),[(0,.062),(.03,.060),(.034,.054),(.0,.045),(-.02,0)],'alu',56)
    for i in range(11): a=2*math.pi*i/11; box('bl',(-.972,.028*math.cos(a),.50+.028*math.sin(a)),(.012,.044,.0025),'alu_dark',rot=(a+.5,0,0),b=0)
    lathe('tout',(-1.13,0,.50),(-1,0,0),[(0,.066),(.02,.066),(.02,.058)],'steel',56); tube('tpipe',[(-1.14,0,.50),(-1.35,0,.525),(-1.6,0,.52),(-1.87,0,.50)],.053,'titanium',44)
    for x in(-1.25,-1.5,-1.75): lathe('tcl',(x,0,.517+.006*(x>-1.6)),(1,0,0),[(0,.059),(.012,.059),(.012,.053)],'steel',48)
    for s in(1,-1): tube('waste',[(-1.10,s*.08,.56),(-1.25,s*.085,.585),(-1.55,s*.07,.575),(-1.84,s*.05,.555)],.017,'titanium',20)
    tube('charge',[(-1.0,.10,.58),(-.96,.17,.62),(-.80,.20,.62),(-.60,.17,.59),(-.52,.09,.55)],.034,'cbn',28)
    use(g('gearbox'))
    def gb(x,y,z):
        t=np.clip((-.97-x)/.95,0,1); w=.185-.10*t; h=.175-.075*t; c=.255+.075*t; q=(np.abs(y/w)**3+np.abs((z-c)/h)**3)**(1/3); f=smax((q-1)*.10,np.maximum(x+.97,-1.94-x),.018)
        f=smin(f,smax((q-1.13)*.10,np.abs(x+.982)-.012,.004),.01); f=smin(f,smax(np.hypot(x+1.80,z-.355)-.085,np.abs(y)-.125,.015),.03)
        for x0 in(-1.15,-1.33,-1.51,-1.69): f=smin(f,smax((q-1.09)*.10,np.abs(x-x0)-.005,.006),.012)
        return f
    solid('gbox',gb,(-1.97,-.24,.04),(-.94,.24,.50),.0055,'cbn'); ring('gbb',(-.968,0,.255),(1,0,0),16,.178,.008,'gold'); 
    for s in(1,-1): lathe('dcap',(-1.80,s*.120,.355),(0,s,0),[(0,.07),(.012,.07),(.016,.05),(.016,0)],'alu',48); ring('dc',(-1.80,s*.132,.355),(0,s,0),10,.058,.005)
    for s in(1,-1):
        for z in(.30,.24): tube('hyd',[(-1.05,s*.17,z+.03),(-1.25,s*.165,z+.04),(-1.5,s*.135,z+.06),(-1.68,s*.12,z+.07)],.0065,'accent',10)
        box('act',(-1.42,s*.12,.40),(.15,.045,.05),'alu',b=.008); rod('actr',(-1.35,s*.12,.40),(-1.24,s*.12,.40),.008,'steel')
    use(g('battery'))
    solid('cell',lambda x,y,z:smax(sb(x,y,z,(-.285,0,.33),(.29,.56,.52),.05),-sb(x,y,z,(-.20,0,.62),(.10,.4,.14),.03),.01),(-.45,-.30,.05),(-.12,.30,.61),.006,'black')
    for s in(1,-1): box('st',(-.285,s*.17,.335),(.298,.03,.526),'orange',b=.004)
    box('es',(-.285,0,.145),(.302,.44,.12),'alu',b=.008); 
    for i in range(9): box('esf',(-.285,-.18+.045*i,.145),(.310,.006,.10),'alu_dark',b=.001)
    for s in(1,-1): tube('hv',[(-.40,s*.12,.13),(-.46,s*.24,.13),(-.60,s*.25,.12),(-.75,s*.20,.12)],.013,'orange',16)
def cooling(g):
    for s,k in((1,'L'),(-1,'R')):
        use(g('rad_'+k)); R=Matrix.Rotation(math.radians(-s*14),3,'Z')@Matrix.Rotation(math.radians(50),3,'Y'); c=Vector((-.01,s*.462,.435)); w,h,t=.20,.35,.050
        rot=(0,math.radians(50),math.radians(-s*14)); box('core',c,(t*.7,w,h),'alu_dark',rot=rot); V=[];F=[]
        for i in range(100):
            z=-h/2+h*(i+.5)/100; b=len(V)
            for q in((-t/2,-w/2,z-.0011),(t/2,-w/2,z-.0011),(t/2,-w/2,z+.0011),(-t/2,-w/2,z+.0011),(-t/2,w/2,z-.0011),(t/2,w/2,z-.0011),(t/2,w/2,z+.0011),(-t/2,w/2,z+.0011)): V.append(c+R@Vector(q))
            F+=[(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b),(b,b+1,b+2,b+3),(b+4,b+7,b+6,b+5)]
        raw('fins',V,F,'alu',0,flat=True)
        for q in(-1,1): box('tk',c+R@Vector((0,0,q*(h/2+.018))),(t*1.3,w+.03,.038),'cast_l',rot=rot,b=.012); box('rl',c+R@Vector((0,q*(w/2+.005),0)),(t*1.15,.010,h+.03),'alu',rot=rot,b=.002)
        tube('hose',[c+R@Vector((0,0,h/2+.02)),V3(-.14,s*.38,.50),V3(-.30,s*.32,.47),V3(-.46,s*.24,.36)],.022,'accent',22); tube('hose2',[c+R@Vector((0,0,-h/2-.02)),V3(-.24,s*.42,.20),V3(-.38,s*.33,.14),V3(-.52,s*.18,.13)],.022,'rubber',22)
        box('ecu',(-.38,s*.42,.27),(.20,.10,.13),'alu_dark',b=.008); box('eculid',(-.38,s*.473,.27),(.17,.006,.10),'cbn',b=.002)
        for i in range(5): tube('loom',[(-.30,s*(.43+.015*i),.305),(-.26,s*(.40),.34+.01*i),(-.22,s*.32,.36+.012*i)],.004,'black' if i%2 else 'orange',8)
def build(h):
    root=collection('car'); g=lambda n:collection(n,root); mats()
    use(g('nose')); iso('nose',nose,(1.9,-.2,.1),(2.9,.2,.62),h,'livery'); use(g('tub')); iso('tub',tub,(-.12,-.4,.05),(2.0,.4,.78),h,'tubp')
    use(g('floor')); iso('floor',floor,(-2.15,-.84,.02),(1.36,.84,.46),h,'cbn'); bodywork(g,h)
    wheels(g); rods(g); aero(g); fin(g); cockpit(g); engine(g); cooling(g)
    P=Matrix.Translation((-.97,0,.10))@Matrix.Scale(.86,4)@Matrix.Translation((.97,0,-.10))
    for n in('engine','turbo'):
        for o in bpy.data.collections[n].objects: o.data.transform(P)

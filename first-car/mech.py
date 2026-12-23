import parts
from parts import *
def bolts(name,pts,n,r,m='steel',h=.006):
    for p in pts: lathe(name,p,n,[(0,r),(h,r*.95),(h,0)],m,6)
def engine(grp):
    use(grp('engine'))
    CX0,CX1=-1.12,-.56; cx=(CX0+CX1)/2; L=CX1-CX0; th=math.radians(32)
    def bank(x,y,z,s):   # local coords: u outward along the bank, v across
        yy=y*s; dy,dz=yy,z-.30; return dy*math.sin(th)+dz*math.cos(th), dy*math.cos(th)-dz*math.sin(th)
    def blk(x,y,z):
        ay=np.abs(y); f=sb(x,y,z,(cx,0,.27),(L+.02,.27,.20),.03)
        u,v=bank(x,ay,z,1); f=smin(f,sb(x,v,u,(cx,0,.17),(L,.165,.30),.015),.03)
        for i in range(8):  # cast ribs
            xx=CX0+.03+i*(L-.06)/7; f=smin(f,sb(x,ay,z,(xx,.135,.27),(.010,.05,.17),.004),.012)
        f=smin(f,sb(x,ay,z,(cx,.10,.185),(L-.02,.14,.035),.01),.02); return f
    solid('block',blk,(CX0-.05,-.36,.14),(CX1+.05,.36,.62),.006,'cast')
    for s in(1,-1):
        d=np.array([0,s*math.sin(th),math.cos(th)]); a=np.array([0,s*math.cos(th),-math.sin(th)])
        def head(x,y,z,s=s):
            u,v=bank(x,y,z,s); f=sb(x,v,u,(cx,0,.365),(L+.01,.195,.085),.012)
            for i in range(6): f=smin(f,sb(x,v,u,(CX0+L*(i+.5)/6,.10,.355),(.050,.03,.050),.01),.012)
            return f
        solid('head',head,(CX0-.04,min(0,s*.5),.42),(CX1+.04,max(0,s*.5),.80),.005,'cast_l')
        def cover(x,y,z,s=s):
            u,v=bank(x,y,z,s); f=sb(x,v,u,(cx,0,.425),(L-.01,.178,.075),.022)
            f=smin(f,sb(x,v,u,(cx,.052,.455),(L-.05,.055,.045),.018),.02); f=smin(f,sb(x,v,u,(cx,-.052,.455),(L-.05,.055,.045),.018),.02)
            for i in range(9): f=smax(f,-sb(x,v,u,(CX0+.05+i*(L-.1)/8,.0,.468),(.010,.30,.022),.003),.004)
            return f
        solid('camcover',cover,(CX0-.02,min(0,s*.55),.48),(CX1+.02,max(0,s*.55),.86),.004,'crackle')
        for i in range(6):
            x=CX0+L*(i+.5)/6; c=np.array([x,0,.30])+d*.462; lathe('coil',c,d,[(-.02,.016),(.012,.016),(.014,.012),(.030,.012),(.030,0)],'black_gloss',20)
            tube('lead',[c+d*.028,c+d*.045+a*.02,c+d*.035-a*.03+np.array([.02,0,0]),c+d*.022-a*.055+np.array([.035,0,0])],.0045,'accent',8,6)
        bolts('cb',[np.array([CX0+.02+i*(L-.04)/7,0,.30])+d*.392+a*.092*q for i in range(8) for q in(1,-1)],d,.006)
        # headers: six pipes into a collector
        for i in range(6):
            x=CX0+L*(i+.5)/6; p=np.array([x,0,.30])+d*.350+a*.115; col=np.array([-1.18-.03*(i%2),s*(.335+.034*((i//2)%3-1)),.335+.03*(i%2)])
            k=(x-CX0)/L
            tube('header',[p-a*.02,p+a*.05,p+a*.085+np.array([-.03,0,-.05]),np.array([x*.55+col[0]*.45,s*(.415+.02*k),.40-.028*(i-2.5)*.6]),np.array([-1.10,s*(.385),.365+.012*(i-2.5)]),col],.0195,'titanium',18,10)
            lathe('flange',p-a*.004,a,[(0,.030),(.009,.030),(.009,.021)],'steel',6)
        tube('collector',[(-1.17,s*.335,.35),(-1.30,s*.32,.37),(-1.42,s*.27,.41),(-1.55,s*.22,.45)],[.055,.042,.036,.036],'titanium',28)
        # intake runners and trumpets
        for i in range(6):
            x=CX0+L*(i+.5)/6; p=np.array([x,0,.30])+d*.375-a*.09
            tube('runner',[p,p+np.array([0,-s*.022,.045]),np.array([x,s*.062,.735])],[.026,.027,.027],'cast_l',20)
            lathe('throttle',(x,s*.062,.728),(0,0,1),[(0,.032),(.012,.032),(.014,.029),(.035,.029),(.037,.033),(.044,.033),(.044,.028)],'alu',32)
            lathe('trumpet',(x,s*.062,.770),(0,0,1),[(0,.0275),(.045,.0275),(.068,.031),(.082,.038),(.088,.0415),(.090,.041),(.086,.036),(.070,.028),(.045,.025),(0,.025)],'gold',48,close=True)
            lathe('tin',(x,s*.062,.775),(0,0,1),[(0,.026),(.001,0)],'void',24)
        rod('rail',(CX0+.02,s*.125,.70),(CX1-.02,s*.125,.70),.0095,'accent',20)
        for i in range(6): x=CX0+L*(i+.5)/6; rod('inj',(x,s*.125,.70),(x,s*.088,.66),.0075,'black_gloss',14)
    rod('shaft',(CX0,0,.752),(CX1,0,.752),.006,'steel')
    # front drive: pulleys and belt
    X=CX1+.03
    for y,z,r in((0,.27,.075),(.17,.33,.045),(-.17,.30,.05),(.10,.47,.032),(-.11,.45,.036)):
        lathe('pulley',(X,y,z),(1,0,0),[(0,r-.006),(.002,r),(.006,r),(.007,r-.005),(.018,r-.005),(.019,r),(.023,r),(.024,r-.012),(.012,r-.016),(.012,.018),(.030,.014),(.030,0)],'alu',48)
    P=[(0,.27-.077),(.17+.03,.33-.036),(.17+.042,.35),(.10+.025,.47+.022),(0.08,.50),(-.11-.02,.45+.032),(-.17-.05,.31),(-.17-.03,.26)]
    C=[(X+.0135,p[0],p[1]) for p in P+[P[0]]]; loft('belt',[[(X+.006,y,z),(X+.020,y,z),(X+.020,y*.985,.35+(z-.35)*.985),(X+.006,y*.985,.35+(z-.35)*.985)] for _,y,z in catmull(C,8)],'rubber',0,cap=False)
    box('alternator',(CX1-.05,.19,.33),(.11,.09,.09),'cast_l',b=.02); box('ac',(CX1-.06,-.19,.30),(.13,.10,.10),'cast_l',b=.022)
    for s in(1,-1): rod('oil',(cx+.1*s,s*.20,.20),(cx+.1*s,s*.20,.33),.032,'accent',40,.004)
    use(grp('gearbox'))
    def gb_(x,y,z):
        t=np.clip((-1.13-x)/.72,0,1); w=.20-.09*t; h=.19-.055*t; q=np.sqrt((y/w)**2+((z-.33)/h)**2)
        f=smax((q-1)*.13,np.maximum(x+1.13,-1.80-x),.02)
        f=smin(f,np.maximum(np.hypot(y,z-.33)-.235,np.abs(x+1.142)-.012),.012)
        f=smin(f,smax(np.hypot(x+1.30,z-.366)-.105,np.abs(y)-.17,.02),.03)
        for i in range(6): f=smin(f,smax((q-1.10)*.13,np.abs(x+1.40+i*.065)-.005,.006),.01)
        for k in(-1,1): f=smin(f,smax(np.abs(z-.33-k*.05)-.005,np.maximum((q-1.12)*.13,np.maximum(x+1.2,-1.76-x)),.006),.01)
        return f
    solid('gearcase',gb_,(-1.84,-.26,.07),(-1.10,.26,.59),.006,'cast')
    bolts('gb',[(-1.129,.222*math.cos(a),.33+.222*math.sin(a)) for a in np.linspace(0,2*math.pi,18,endpoint=False)],(1,0,0),.008)
    for i in range(10): a=2*math.pi*i/10; bolts('gc',[(-1.30+.085*math.cos(a),s*.172,.366+.085*math.sin(a)) for s in(1,-1)],(0,1,0),.006)
    box('actuator',(-1.52,.0,.49),(.20,.10,.06),'black_gloss',b=.012); 
    for s in(1,-1): tube('gbline',[(-1.44,s*.03,.52),(-1.35,s*.09,.55),(-1.22,s*.11,.53),(-1.15,s*.16,.45)],.007,'accent',10)
    use(grp('exhaust'))
    def muff(x,y,z): return smax(np.sqrt(((x+1.74)/.115)**2+((z-.545)/.085)**2)*.085-.085,np.abs(y)-.33,.03)
    solid('muffler',muff,(-1.9,-.38,.42),(-1.58,.38,.66),.005,'titanium')
    for y in(-.24,-.12,.12,.24): lathe('band',(-1.74,y,.545),(0,1,0),[(-.008,.10),(.008,.10)],'steel',48) if 0 else None
    for s in(1,-1):
        tube('ex',[(-1.55,s*.22,.45),(-1.62,s*.215,.48),(-1.70,s*.21,.52)],.036,'titanium',28); tube('ex2',[(-1.80,s*.10,.555),(-1.92,s*.088,.565),(-2.03,s*.085,.57)],.043,'titanium',32)
        lathe('clamp',(-1.56,s*.219,.454),(-.9,0,.45),[(0,.041),(.016,.041),(.016,.036)],'steel',40)
    tube('ex3',[(-1.79,0,.60),(-1.90,0,.645),(-2.03,0,.655)],.032,'titanium',28)
    use(grp('fueltank'))
    solid('tank',lambda x,y,z:smax(sb(x,y,z,(-.42,0,.42),(.17,1.02,.50),.05),-sb(x,y,z,(-.33,0,.6),(.06,.5,.2),.02),.01),(-.55,-.56,.14),(-.30,.56,.72),.008,'black')
    for s in(1,-1): box('strap',(-.42,s*.30,.42),(.178,.035,.508),'alu',b=.006)
def suspension(grp):
    for n,ax,R,yo,W in(('F',XF,RF,.982,.265),('R',XR,RR,1.004,.345)):
        for s in(1,-1):
            use(grp(f'susp_{n}{"L" if s>0 else "R"}')); yk=yo-W+.045; yi=.40 if n=='F' else .34
            P=lambda x,y,z:(ax+x,s*y,z)
            def up(x,y,z):
                a=ax; f=cap(x,y*s,z,(a,yk,R-.115),(a,yk,R+.135),.026); f=smin(f,smax(np.hypot(x-a,z-R)-.072,np.abs(y*s-yk)-.040,.015),.03)
                f=smin(f,cap(x,y*s,z,(a,yk,R-.02),(a-(.12 if n=='F' else -.12),yk-.01,R-.01),.016),.03); return smax(f,-(np.hypot(x-a,z-R)-.040),.008)
            lo=(ax-.18,min(s*(yk-.1),s*(yk+.1)),R-.2);hi=(ax+.18,max(s*(yk-.1),s*(yk+.1)),R+.22); solid('upright',up,lo,hi,.005,'cast_l')
            for z0,z1,w,r in((R-.125,R-.115,.20,.0145),(R+.150,R+.115,.15,.0125)):
                for q in(1,-1):
                    tube('arm',[P(q*.012,yk,z0),P(q*w*.55,(yk+yi)/2,(z0+z1)/2+.004),P(q*w,yi,z1)],[r,r*1.12,r],'steel_dark',16,8)
                    lathe('bush',P(q*w-.022,yi,z1),(1,0,0),[(0,.021),(.044,.021),(.044,0)],'alu',28); lathe('bushr',P(q*w-.026,yi,z1),(1,0,0),[(0,.012),(.052,.012),(.052,0)],'steel',18)
                tube('cross',[P(-w*.55,(yk+yi)/2,(z0+z1)/2+.004),P(w*.55,(yk+yi)/2,(z0+z1)/2+.004)],r*.8,'steel_dark',14,2,False)
                lathe('ball',P(0,yk,z0-.02),(0,0,1),[(0,.018),(.04,.018),(.046,.010),(.046,0)],'steel',28)
            tx=.12 if n=='R' else -.12
            tube('toe',[P(tx,yk-.01,R-.01),P(tx*1.05,yi-.05,R-.01)],.0095,'steel',14,2,False)
            for e in(.12,.88):
                y=(yk-.01)*(1-e)+(yi-.05)*e; lathe('nutt',P(tx*(1+.05*e),y,R-.01),(0,1,0),[(-.012,.0145),(.012,.0145),(.012,0)],'steel',6)
            # coilover
            a=np.array(P(.045 if n=='F' else -.05,yk-.10,R-.105)); b=np.array(P(.045 if n=='F' else -.05,yi+.05,R+.20 if n=='F' else R+.33)); d=(b-a);Ln=np.linalg.norm(d);d/=Ln; _,u,v=frame(d)
            lathe('damper',a,d,[(0,.0),(0,.016),(.03,.022),(.035,.029),(Ln*.56,.029),(Ln*.57,.024),(Ln*.58,.010),(Ln-.02,.010),(Ln-.02,.018),(Ln,.018),(Ln,0)],'gold',40)
            for h,r,m in((Ln*.26,.052,'alu_dark'),(Ln*.23,.048,'alu_dark'),(Ln*.93,.050,'alu_dark')): lathe('perch',a+d*h,d,[(-.006,r*.6),(-.006,r),(.006,r),(.006,r*.6)],m,40,close=True)
            t=np.linspace(0,1,150); H=[a+d*(Ln*.28+Ln*.63*k)+.0435*(u*math.cos(2*math.pi*7.5*k)+v*math.sin(2*math.pi*7.5*k)) for k in t]
            tube('spring',H,.0068,'accent',12,smooth=False)
            tube('res',[a+u*.07+d*.10,a+u*.07+d*.24],.021,'gold',24,2,False); tube('hose',[a+d*Ln*.5,a+u*.05+d*Ln*.53,a+u*.07+d*.24],.006,'black',10)
            if n=='R':
                rod('axle',P(0,.17,R),P(0,yk,R),.0155,'steel',28)
                for y0,y1,r in((.17,.27,.050),(yk-.12,yk-.02,.046)):
                    prof=[(0,r)]+[((y1-y0)*(k+.5)/5+o,r-.004*k+q) for k in range(5) for o,q in((-.006,0),(0,-.008))]+[(y1-y0,.02)]
                    lathe('cv',P(0,y0,R),(0,s,0),prof,'rubber',36)
            else:
                tube('brakeduct',[P(-.02,yi+.02,R-.02),P(-.05,yk-.14,R+.02),P(0,yk-.05,R+.01)],[.05,.044,.044],'black',24)
            tube('bline',[P(.03,yk,R+.06),P(.07,yk-.08,R+.14),P(.10,yi+.10,R+.12),P(.12,yi,R+.16)],.0045,'accent',8)
            box('sensor',P(.05,yk-.02,R+.06),(.02,.03,.012),'black',b=.002)
        # subframe
        use(grp('subframe_'+n)); yi=.40 if n=='F' else .34
        for s in(1,-1):
            zl=R-.115;zu=R+.115; H_=R+(.215 if n=='F' else .33); Q=lambda x,y,z:(ax+x,s*y,z)
            for x0,x1 in((-.34,.34),):
                rod('lr',Q(x0,yi-.03,zl),Q(x1,yi-.03,zl),.021,'alu'); rod('ur',Q(x0,yi-.03,zu),Q(x1,yi-.03,zu),.019,'alu')
            for x in(-.30,-.02,.30): rod('v',Q(x,yi-.03,zl),Q(x,yi-.03,zu),.015,'alu')
            rod('dg',Q(-.30,yi-.03,zl),Q(-.02,yi-.03,zu),.013,'alu'); rod('dg',Q(.30,yi-.03,zl),Q(-.02,yi-.03,zu),.013,'alu')
            rod('tw',Q(.0,yi-.03,zu),Q(-.02,yi+.05,H_),.014,'alu'); rod('tw',Q(.18,yi-.03,zu),Q(-.0,yi+.05,H_),.012,'alu'); rod('tw',Q(-.2,yi-.03,zu),Q(-.0,yi+.05,H_),.012,'alu')
        for x in(-.34,.34):
            for z in((zl,zu) if n=='F' else (zl,)): rod('xm',(ax+x,-yi+.03,z),(ax+x,yi-.03,z),.018,'alu')
        rod('xt',(ax-.0,-yi-.05,R+(.215 if n=='F' else .33)),(ax-.0,yi+.05,R+(.215 if n=='F' else .33)),.017,'alu')
    use(grp('subframe_F'))
    for s in(1,-1):
        loft('crash',[[(x,s*(y-w),z-w) ,(x,s*(y+w),z-w),(x,s*(y+w),z+w),(x,s*(y-w),z+w)] for x,y,z,w in((1.70,.36,.30,.045),(1.82,.36,.30,.042),(1.98,.35,.295,.036),(2.08,.34,.29,.030))],'carbon',.008)
    box('crossb',(2.09,0,.29),(.035,.95,.075),'alu',b=.01)
    box('steer',(1.22,0,.36),(.05,.62,.05),'cast_l',b=.015); box('abs',(1.12,.22,.47),(.10,.11,.09),'alu',b=.006); 
    for i in range(5): tube('ab',[(1.12+.018*(i-2),.22,.51),(1.13+.018*(i-2),.20,.56),(1.0,.15-.02*i,.55),(.97,.05-.03*i,.48)],.0035,'steel',8)
    rod('master',(.98,.36,.55),(1.13,.36,.55),.022,'alu',24); box('res',(1.06,.36,.605),(.09,.05,.05),'white',b=.01)
    box('battery',(1.55,-.08,.30),(.20,.26,.17),'black',b=.01); box('batlid',(1.55,-.08,.39),(.205,.265,.02),'accent',b=.005)
def cooling(grp):
    use(grp('cooling'))
    def rad(c,s,rot,n):
        R=Matrix.Rotation(rot[2],3,'Z')@Matrix.Rotation(rot[1],3,'Y'); c=Vector(c)
        w,h,t=s; box('core',c,(t*.7,w,h),'alu_dark',rot=rot)
        V=[];F=[]
        for i in range(n):
            y=-w/2+w*(i+.5)/n; b=len(V)
            for q in((-t/2,y-.0012,-h/2),(t/2,y-.0012,-h/2),(t/2,y+.0012,-h/2),(-t/2,y+.0012,-h/2),(-t/2,y-.0012,h/2),(t/2,y-.0012,h/2),(t/2,y+.0012,h/2),(-t/2,y+.0012,h/2)): V.append(c+R@Vector(q))
            F+=[(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b)]
        raw('fins',V,F,'alu',0,flat=True)
        for k in(-1,1):
            q=c+R@Vector((0,k*(w/2+.018),0)); box('tankr',q,(t*1.25,.036,h+.02),'cast_l',rot=rot,b=.010); q=c+R@Vector((0,0,k*(h/2+.004))); box('rail',q,(t*1.1,w+.05,.010),'alu',rot=rot,b=.002)
    for s in(1,-1):
        rad((1.86,s*.66,.29),(.34,.21,.045),(0,.15,s*.42),70); rad((-.86,s*.80,.47),(.22,.34,.05),(0,0,s*1.15),46)
        tube('hoseF',[(1.80,s*.50,.24),(1.60,s*.47,.17),(1.2,s*.55,.16),(.95,s*.60,.16)],.021,'rubber',20); tube('hoseR',[(-.84,s*.70,.585),(-.76,s*.55,.60),(-.60,s*.36,.52),(-.55,s*.20,.47)],.021,'accent',20)
    rad((1.96,0,.235),(.72,.10,.035),(0,.1,0),110)
def tub(grp):
    use(grp('tub'))
    def f(x,y,z):
        ay=np.abs(y); hw=.79-.30*sstep(.45,1.05,x)-.12*sstep(-.25,-.55,x)
        top=.44+.18*sstep(.62,.90,x)+.24*sstep(-.22,-.36,x)*sstep(.62,.30,ay)
        o=smax(smax((ay-hw)*.9,(z-top)*.85,.05),np.maximum(np.maximum(.125-z,x-1.02),-.50-x),.04)
        i=smax(smax(ay-(hw-.19-.02*sstep(.1,.8,x)),.165-z,.05),np.maximum(x-.93,-.32-x),.06)
        o=smax(o,-i,.02); tun=smax(ay-.095,z-.34-.06*sstep(.3,.8,x),.04); tun=np.maximum(tun,np.maximum(-.40-x,x-.98)); return smin(o,np.maximum(tun,.13-z),.03)
    solid('tub',f,(-.56,-.86,.09),(1.08,.86,.78),.009,'carbon')
    for s in(1,-1):
        for k in range(6): lathe('insert',(.70-.2*k,s*.70,.438),(0,0,1),[(0,.013),(.004,.013),(.004,.007),(-.002,0)],'alu',20)
        tube('apillar',[(.96,s*.60,.55),(.66,s*.60,.80),(.32,s*.49,.975),(-.10,s*.47,1.00),(-.42,s*.48,.95),(-.47,s*.50,.66)],.024,'steel_dark',18)
    tube('hoop',[(-.42,-.54,.62),(-.42,-.50,.92),(-.39,-.36,1.00),(-.37,0,1.03),(-.39,.36,1.00),(-.42,.50,.92),(-.42,.54,.62)],.024,'steel_dark',20)
    for s in(1,-1): rod('brace',(-.40,s*.40,1.01),(-.44,-s*.02,.62),.018,'steel_dark')
def interior(grp):
    use(grp('seats'))
    for s in(1,-1):
        c=s*.345
        def seat(x,y,z):
            yy=np.abs(y-c)
            xb=-.04-.42*(z-.24)-.06*np.maximum(z-.7,0)      # back line, leaning back
            w=.225-.05*sstep(.42,.62,z)+.03*sstep(.62,.72,z)-.115*sstep(.76,.93,z)
            sh=np.abs((x-xb)*.92-.16*np.maximum(yy-.09,0)**1.2*2.2*sstep(1.0,.5,z))-.020
            back=smax(smax(sh,yy-w,.03),np.maximum(z-.955,.20-z),.03)
            zp=.225+.10*np.maximum(x-.02,0)+.55*np.maximum(yy-.12,0)**1.4*2.6
            pan=smax(smax(np.abs(z-zp)-.022,yy-(.235-.03*sstep(.2,.45,x)),.03),np.maximum(x-.46,-.10-x),.05)
            f=smin(back,pan,.06)
            hole=np.maximum(np.maximum(np.abs(z-.72)-.022,np.abs(yy-.085)-.045),-1); return smax(f,-hole,.012)
        solid('seat',seat,(-.46,c-.27,.16),(.50,c+.27,.98),.007,'leather')
        for k in(1,-1):
            def pad(x,y,z,k=k):
                yy=y-c; xb=-.04-.42*(z-.24)+.034; f=sb((x-xb)*.92,yy,z,(0,k*.072,.50),(.022,.095,.34),.01)
                f2=sb(x,yy,z-.10*np.maximum(x-.02,0),(.21,k*.080,.262),(.36,.115,.026),.011); return np.minimum(f,f2)
            solid('pad',pad,(-.35,c-.18,.2),(.45,c+.18,.72),.006,'accent_leather')
            tube('belt',[(-.33,c+k*.085,.73),(-.195,c+k*.08,.715),(-.105,c+k*.075,.56),(-.03,c+k*.05,.36),(.02,c,.305)],.006,'accent',8)
        lathe('buckle',(.02,c,.295),(.3,0,1),[(0,.03),(.012,.03),(.015,.025),(.015,0)],'steel',28)
    use(grp('dash'))
    def dash(x,y,z):
        f=smax(sb(x,y,z,(.80,0,.60),(.30,1.24,.15),.05),-(z-.44-.0*x),.02); f=smin(f,cap(x,y,z,(.66,.345,.675),(.90,.345,.68),.055),.05)
        f=smin(f,sb(x,y,z,(.42,0,.42),(.66,.15,.11),.03),.06); return f
    solid('dash',dash,(.02,-.66,.30),(1.02,.66,.78),.008,'leather')
    prism('screen',[(-.105,0),(.105,0),(.10,.055),(-.10,.055)],lambda y,z:(.612-.02*z,.345+y,.645+z),lambda y,z:(.604-.02*z,.345+y,.645+z),'display',.002)
    box('cscreen',(.60,0,.60),(.012,.13,.16),'display',rot=(0,-.35,0))
    c=np.array([.46,.345,.60]); ax=np.array([-.92,0,.40]); d,u,v=frame(ax)
    R=[c+(u*math.cos(a)*.165+v*math.sin(a)*(.165 if math.sin(a)<0 or 1 else .13)) for a in np.linspace(0,2*math.pi,60)]
    tube('swheel',R,.0145,'leather',16,smooth=False); 
    for a in(0,math.pi,math.pi*1.5,math.pi*.5)[:3] : tube('sp',[c-d*.02,c+(u*math.cos(a)+v*math.sin(a))*.16],.012,'carbon',10,2,False)
    lathe('horn',c-d*.03,d,[(0,.05),(.02,.048),(.026,.040),(.026,0)],'carbon',36); rod('column',c-d*.03,c-d*.24,.024,'black')
    for i in range(3): lathe('knob',(.36-.09*i,0,.478),(0,0,1),[(0,.022),(.012,.021),(.014,.018),(.014,0)],'alu',32)
    for y in(.28,.40): box('pedal',(.88,y,.28),(.012,.055,.12),'alu',rot=(0,.3,0)); rod('parm',(.885,y,.32),(.92,y,.46),.007,'alu')

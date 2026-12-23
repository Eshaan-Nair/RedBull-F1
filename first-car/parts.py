from body import *
import bmesh
from mathutils import Vector,Matrix
COL=None; M={}
def use(c): 
    global COL; COL=c
def reg(o,m):
    for c in list(o.users_collection): c.objects.unlink(o)
    COL.objects.link(o)
    if m: o.data.materials.clear(); o.data.materials.append(M[m])
    return o
def bev(o,w=.003,seg=3,ang=35):
    b=o.modifiers.new('b','BEVEL'); b.width=w;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(ang); b.harden_normals=True
    for p in o.data.polygons: p.use_smooth=True
    return o
def raw(name,V,F,m,b=.003,seg=3,ang=35,flat=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); 
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(M[m])
    if b: bev(o,b,seg,ang)
    elif not flat:
        for p in me.polygons:p.use_smooth=True
    return o
def box(name,c,s,m,rot=(0,0,0),b=.004):
    R=Matrix.Rotation(rot[2],3,'Z')@Matrix.Rotation(rot[1],3,'Y')@Matrix.Rotation(rot[0],3,'X')
    V=[Vector(c)+R@Vector((i*s[0]/2,j*s[1]/2,k*s[2]/2)) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    return raw(name,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,b)
def frame(d):
    d=np.array(d,float);d/=np.linalg.norm(d); u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]);u/=np.linalg.norm(u); return d,u,np.cross(d,u)
def lathe(name,c,axis,prof,m,seg=64,b=0,close=False,arc=None,up=None):
    """prof: list of (axial,radius)"""
    d,u,v=frame(axis); c=np.array(c,float); V=[];F=[]; n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for h,r in prof: V.append(c+d*h+(u*math.cos(a)+v*math.sin(a))*r)
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n if close else n-1): F.append((i*n+k,j*n+k,j*n+(k+1)%n,i*n+(k+1)%n))
    if not close:
        if prof[0][1]>1e-6: F.append([i*n for i in range(seg)])
        if prof[-1][1]>1e-6: F.append([i*n+n-1 for i in range(seg)][::-1])
    o=raw(name,V,F,m,b); 
    if not b:
        for e in o.data.edges: pass
        md=o.modifiers.new('e','EDGE_SPLIT'); md.split_angle=math.radians(32)
    return o
def rod(name,a,b,r,m,seg=24,bv=0):
    a=np.array(a,float);b=np.array(b,float); L=np.linalg.norm(b-a)
    return lathe(name,a,b-a,[(0,r),(L,r)],m,seg,bv)
def catmull(P,n=14):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=Q[i-1:i+3]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(P[-1]); return np.array(out)
def tube(name,P,r,m,seg=20,n=12,smooth=True,cap=True):
    C=catmull(P,n) if smooth else np.array(P,float); k=len(C); R=np.interp(np.linspace(0,1,k),np.linspace(0,1,len(r)),r) if np.ndim(r) else np.full(k,r)
    T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True); _,u,_=frame(T[0]); V=[];F=[]
    for i in range(k):
        u=u-T[i]*(u@T[i]);u/=np.linalg.norm(u);v=np.cross(T[i],u)
        for j in range(seg): a=2*math.pi*j/seg; V.append(C[i]+R[i]*(u*math.cos(a)+v*math.sin(a)))
    for i in range(k-1):
        for j in range(seg): F.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j))
    if cap: F+= [list(range(seg))[::-1],[(k-1)*seg+j for j in range(seg)]]
    o=raw(name,V,F,m,0); md=o.modifiers.new('e','EDGE_SPLIT'); md.split_angle=math.radians(50); return o
def prism(name,pts,fn0,fn1,m,b=.003):
    n=len(pts); V=[fn0(*p) for p in pts]+[fn1(*p) for p in pts]
    F=[list(range(n)),list(range(n,2*n))[::-1]]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return raw(name,V,F,m,b)
def loft(name,secs,m,b=.002,cap=True):
    n=len(secs[0]); V=[p for s in secs for p in s]; F=[]
    for i in range(len(secs)-1): F+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    if cap:F+=[list(range(n))[::-1],[(len(secs)-1)*n+j for j in range(n)]]
    return raw(name,V,F,m,b)
def sheet(name,fn,us,vs,m,th=0,smooth=True):
    nu,nv=len(us),len(vs); V=[fn(u,v) for u in us for v in vs]
    F=[(i*nv+j,i*nv+j+1,(i+1)*nv+j+1,(i+1)*nv+j) for i in range(nu-1) for j in range(nv-1)]
    o=raw(name,V,F,m,0,flat=not smooth)
    if th: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; bev(o,min(abs(th)*.3,.003),2,50)
    return o
# SDF helpers
def sb(x,y,z,c,s,r=.01):
    qx=np.abs(x-c[0])-s[0]/2+r;qy=np.abs(y-c[1])-s[1]/2+r;qz=np.abs(z-c[2])-s[2]/2+r
    return np.sqrt(np.maximum(qx,0)**2+np.maximum(qy,0)**2+np.maximum(qz,0)**2)+np.minimum(np.maximum(np.maximum(qx,qy),qz),0)-r
def cap(x,y,z,a,b,r):
    a=np.array(a,float);d=np.array(b,float)-a; t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/(d@d),0,1)
    return np.sqrt((x-a[0]-t*d[0])**2+(y-a[1]-t*d[1])**2+(z-a[2]-t*d[2])**2)-r
def solid(name,f,lo,hi,h,m,mirror_y=False):
    V,T=isosurf(f,lo,hi,h); V=project(f,V,3); N=normals(f,V)
    if mirror_y: V,T,N=join((V,T,N),mirror(V,T,N))
    return mkobj(name,V,T,M[m],N,COL)
def honeycomb(name,inside,fn,lo,hi,m,cell=.022,wall=.003,depth=.012):
    V=[];F=[]; r=cell/math.sqrt(3); y=lo[0]; col=0
    while y<hi[0]:
        z=lo[1]+(cell/2 if col%2 else 0)
        while z<hi[1]:
            if inside(y,z)<cell*.3:
                b=len(V)
                for q in range(6):
                    a=math.pi/3*q; c,s=math.cos(a),math.sin(a); ri=r-wall
                    V+= [fn(y+r*1.02*c,z+r*1.02*s,0),fn(y+ri*c,z+ri*s,0),fn(y+ri*c,z+ri*s,depth)]
                for q in range(6):
                    i=b+3*q;j=b+3*((q+1)%6); F+=[(i,j,j+1,i+1),(i+1,j+1,j+2,i+2)]
            z+=cell
        y+=r*1.5;col+=1
    return raw(name,V,F,m,0,flat=True)
# ================= WHEELS =================
def wheel(name,R,W,rim,caliper_x):
    """local: axis +y is outward, centre at origin; returns objects"""
    h=W/2; before=set(COL.objects)
    s=R-rim
    tp=[(-h+.018,rim-.004),(-h+.004,rim+.012),(-h-.004,rim+s*.45),(-h+.006,rim+s*.78),(-h+.022,R-.006)]
    tread=[]; ng=4; a0,a1=-h+.03,h-.03
    for g in range(ng):
        c=a0+(a1-a0)*(g+.5)/ng; tread+=[(c-.006,R),(c-.005,R-.007),(c+.005,R-.007),(c+.006,R)]
    pr=tp+[(-h+.030,R)]+tread+[(h-.030,R)]+[(-a,r) for a,r in tp[::-1]]+[(h-.03,rim-.012),(-h+.03,rim-.012)]
    lathe('tyre',(0,0,0),(0,1,0),pr,'rubber',160,close=True)
    for rr in (.30,.62): lathe('ring',(0,h+.002-.004*(rr>.5),0),(0,1,0),[(-.003,rim+s*rr-.002),(.0022,rim+s*rr-.001),(.0022,rim+s*rr+.001),(-.003,rim+s*rr+.002)],'rubber',128,close=True)
    # shoulder tread blocks
    V=[];F=[]
    n=96
    lathe('barrel',(0,0,0),(0,1,0),[(-h+.012,rim+.004),(-h+.010,rim-.010),(-h+.05,rim-.026),(h-.07,rim-.032),(h-.028,rim-.022),(h-.012,rim-.012),(h-.004,rim-.004),(h-.003,rim+.006),(h-.010,rim+.010),(h-.02,rim-.004),(h-.07,rim-.024),(-h+.05,rim-.018)],'rim',160,close=True)
    ns=10
    for i in range(ns):
        a=2*math.pi*i/ns
        def P(r,off,dep,w,t):
            out=[]
            for sx,sy in((-1,0),(1,0),(.72,-1),(-.72,-1)):
                th=a+(off+sx*w/2)/r; out.append((r*math.sin(th),dep+sy*t,r*math.cos(th)))
            return out
        hub=h-.075
        for sgn in(-1,1):
            secs=[]
            for u in np.linspace(0,1,9):
                r=.050+(rim-.006-.050)*u; off=sgn*(.0085+rim*.150*u**1.5); dep=hub+.064*u**1.7; 
                secs.append(P(r,off,dep,.0185-.003*u,.036-.012*u))
            loft('spoke',secs,'rim',.0025)
    lathe('hub',(0,h-.075,0),(0,1,0),[(-.05,.078),(-.012,.078),(.002,.070),(.006,.052),(.006,.0)],'rim',64)
    lathe('nut',(0,h-.07,0),(0,1,0),[(0,.036),(.022,.034),(.026,.030),(.026,.021),(.012,.019),(.012,0)],'accent',6*6)
    for q in range(5): a=2*math.pi*q/5; box('dog',(.027*math.sin(a),h-.044,.027*math.cos(a)),(.008,.012,.008),'accent',rot=(0,a,0),b=.001)
    # disc
    dr=rim-.052; y0=h-.150
    lathe('disc',(0,y0,0),(0,1,0),[(-.017,dr),(-.017,dr*.60),(-.006,dr*.60),(-.006,dr*.985),(.006,dr*.985),(.006,dr*.60),(.017,dr*.60),(.017,dr)],'disc',128,close=True)
    V=[];F=[]
    for q in range(48):
        for kk in range(4):
            a=2*math.pi*(q+kk*.33)/48; r=dr*(.67+.085*kk); b=len(V)
            for s6 in range(8): t=2*math.pi*s6/8; V.append((r*math.sin(a)+.0032*math.cos(t),y0+.0174,r*math.cos(a)+.0032*math.sin(t)))
            F.append(list(range(b,b+8)))
    raw('holes',V,F,'void',0,flat=True)
    lathe('bell',(0,y0,0),(0,1,0),[(-.004,dr*.62),(.022,dr*.60),(.045,dr*.46),(.05,.05),(.05,0)],'alu_dark',64)
    for q in range(12):
        a=2*math.pi*q/12; r=dr*.60; rod('bob',(r*math.sin(a),y0+.012,r*math.cos(a)),(r*math.sin(a),y0+.024,r*math.cos(a)),.007,'steel',12)
    # caliper: an arc block
    secs=[]
    for a in np.linspace(-.52,.52,15):
        an=(math.pi/2 if caliper_x>0 else -math.pi/2)+a; tp_=1-.35*abs(a/.52)**4
        sec=[]
        for yy,rr in((-.046,dr*.64),(-.046,dr+.012),(-.030,dr+.026),(.034,dr+.026),(.050*tp_,dr+.008),(.050*tp_,dr*.64)):
            sec.append((rr*math.sin(an),y0+yy,rr*math.cos(an)))
        secs.append(sec)
    loft('caliper',secs,'accent',.005)
    obs=[o for o in COL.objects if o not in before]; return obs
def place(obs,loc,flip):
    X=Matrix.Translation(loc)@(Matrix.Rotation(math.pi,4,'Z') if flip else Matrix())
    for o in obs: o.data.transform(X)
def wheels(grp):
    for n,ax,R,W,rim,yo in(('F',XF,RF,.265,.268,.982),('R',XR,RR,.345,.280,1.004)):
        for s in(1,-1):
            use(grp(f'wheel_{n}{"L" if s>0 else "R"}'))
            cx=-1 if n=='F' else 1
            o=wheel('w',R,W,rim,cx*s); place(o,(ax,s*(yo-W/2),R),s<0)
# ================= AERO / TRIM =================
def aero(grp):
    use(grp('splitter'))
    ys=np.linspace(-1,1,61)
    def plan(y,o): return float(XNose(y,.2))+o
    def sp(u,v):  # u across, v fore-aft
        y=u*.93; x0=plan(y,.050-.05*abs(u)**10); return (x0-(x0-1.02)*v,y,.118+.006*v)
    sheet('splitter',sp,ys,np.linspace(0,1,14),'carbon',.014)
    for s in(1,-1):
        for y in(.46,): box('strake',(plan(y,-.10),s*y,.165),(.20,.006,.09),'carbon',b=.002)
        prism('canard',[(1.98,.0),(1.70,.055),(1.66,.0)],lambda x,o,s=s:(x,s*(float(Side(x,.30))-.03+o*.0-.02),.262),lambda x,o,s=s:(x,s*(float(Side(x,.30))+.004+o),.268+.05*(1.98-x)),'carbon',.0015)
    use(grp('sills'))
    for s in(1,-1):
        xs=np.linspace(.94,-.84,40)
        def pr(x):
            w=float(wm(x)); f=float(sstep(-.35,-.84,x)); g=float(sstep(.70,.94,x))
            out=w+.018-.05*g; return [(x,s*(out-.20),.118),(x,s*(out-.012),.112),(x,s*out,.124),(x,s*(out-.004),.136+.05*f),(x,s*(out-.055),.172+.03*f),(x,s*(out-.13),.205),(x,s*(out-.20),.205)]
        loft('sill',[pr(x) for x in xs],'carbon',.002)
        prism('winglet',[(-.66,.13),(-.85,.13),(-.85,.235),(-.81,.235)],lambda x,z,s=s:(x,s*(float(wm(x))+.012),z),lambda x,z,s=s:(x,s*(float(wm(x))+.017),z),'carbon',.001)
    use(grp('floor'))
    box('floor',(-.05,0,.112),(2.1,1.62,.012),'carbon')
    box('floor2',(1.35,0,.115),(.9,1.18,.012),'carbon'); box('floor3',(-1.35,0,.115),(.8,1.22,.012),'carbon')
    use(grp('diffuser'))
    dz=lambda x: .118+.255*max(0,(-1.62-x)/.60)**1.35
    sheet('diff',lambda x,y:(x,y,dz(x)),np.linspace(-1.55,-2.0,24),np.linspace(-.80,.80,9),'carbon',.010)
    for y in(-.78,-.52,-.27,.27,.52,.78):
        xs=np.linspace(-1.62,-2.02,16)
        o=loft('fin',[[(x,y-.004,dz(x)-.002),(x,y+.004,dz(x)-.002),(x,y+.004,max(.115,dz(x)-(.115 if abs(y)<.7 else .07)*min(1,(-1.6-x)/.35+.02))),(x,y-.004,max(.115,dz(x)-(.115 if abs(y)<.7 else .07)*min(1,(-1.6-x)/.35+.02)))] for x in xs],'carbon',.0015)
    # rain light
    prism('rain',[(-.03,.265),(.03,.265),(.022,.335),(-.022,.335)],lambda y,z:(-1.99,y,z),lambda y,z:(-2.025,y,z),'black'); 
    for i in range(3): box('rl',(-2.026,0,.28+.02*i),(.004,.036,.007),'red_light',b=.001)
    use(grp('tailpanel'))
    XT=lambda y,z,o=.0:float(XTail(y,z))+o
    sheet('tailback',lambda y,z:(XT(y,z,.11),y,z),np.linspace(-.90,.90,31),np.linspace(.34,.87,12),'black')
    ins=lambda y,z:float(rpoly(np.abs(np.array(y)),np.array(z),[(-.4,.40),(.64,.40),(.80,.50),(.895,.70),(.885,.80),(.80,.852),(-.4,.852)],.025))
    honeycomb('tailmesh',ins,lambda y,z,d:(XT(y,z,.045)+d,y,z),(-.91,.38),(.91,.86),'mesh',.030,.0035,.022)
    # light blade: housing + glowing line + inner segments
    def lz(y): return .735+.030*abs(y/.86)**2.2
    ys=np.linspace(-.85,.85,81)
    def blade(name,o0,o1,z0,z1,m,b):
        loft(name,[[(XT(y,.75,o0),y,lz(y)+z0),(XT(y,.75,o1),y,lz(y)+z0),(XT(y,.75,o1),y,lz(y)+z1),(XT(y,.75,o0),y,lz(y)+z1)] for y in ys],m,b)
    blade('lb',.05,.0,-.026,.026,'black_gloss',.004); blade('ll',.004,-.004,-.0045,.0045,'red_light',.001)
    for s in(1,-1):
        for i in range(9):
            y=s*(.50+.040*i); prism('seg',[(y-.012,-.019),(y+.005,-.019),(y+.012,.019),(y-.005,.019)],lambda yy,z:(XT(yy,.75,.001),yy,lz(yy)+z),lambda yy,z:(XT(yy,.75,-.003),yy,lz(yy)+z),'red_dim',.001)
    # exhausts
    for y,z,r in((-.085,.57,.047),(.085,.57,.047),(0,.655,.034)):
        lathe('exh',(XT(y,z,.12),y,z),(-1,0,0),[(0,r-.004),(.14,r-.004),(.150,r-.002),(.152,r+.002),(.146,r+.004),(0,r+.004)],'titanium',64,close=True)
        lathe('exhin',(XT(y,z,.030),y,z),(-1,0,0),[(0,r-.0045),(.001,0)],'void',32)
    use(grp('frontpanel'))
    XN=lambda y,z,o=0:float(XNose(y,z))+o
    di=lambda y,z:float(rpoly(np.abs(np.array(y)),np.array(z),[(.47,.185),(.83,.19),(.885,.30),(.86,.415),(.66,.375),(.50,.30)],.025))
    honeycomb('mL',di,lambda y,z,d:(XN(y,z,-.085)-d,y,z),(.44,.16),(.90,.43),'mesh',.020,.0024,.014); honeycomb('mR',di,lambda y,z,d:(XN(y,z,-.085)-d,y,z),(-.90,.16),(-.44,.43),'mesh',.020,.0024,.014)
    mi=lambda y,z:max(abs(y)-.44,.18-z,z-.30)
    honeycomb('mM',mi,lambda y,z,d:(XN(y,z,-.06)-d,y,z),(-.46,.165),(.46,.30),'mesh',.020,.0024,.014)
    sheet('blk',lambda y,z:(XN(y,z,-.20),y,z),np.linspace(-.92,.92,31),np.linspace(.13,.45,5),'black')
    for s in(1,-1):
        for k in range(3): # horizontal vanes in the corner ducts
            z=.235+.055*k; loft('vane',[[(XN(y,z,-.012),s*y,z),(XN(y,z,-.075),s*y,z+.010),(XN(y,z,-.075),s*y,z+.004)] for y in np.linspace(.53+.045*max(0,k-1),.845,12)],'carbon',.001)
        prism('div',[(.455,.15),(.47,.15),(.50,.31),(.485,.31)],lambda y,z,s=s:(XN(y,z,-.004),s*y,z),lambda y,z,s=s:(XN(y,z,-.10),s*y,z),'carbon',.002)
    # lamp units
    use(grp('lamps'))
    p=[(2.06,.50),(2.09,.56),(1.98,.70),(1.80,.83),(1.50,.905),(1.60,.845),(1.82,.72)]
    Tz=lambda x,y,o=0:float(Top(np.array(x),np.array(y)))+o
    ctr=[(2.055,.535),(1.96,.635),(1.84,.735),(1.72,.815),(1.58,.872)]
    for s in(1,-1):
        g=lambda x,y,o,s=s:(x,s*y,Tz(x,y,o))
        def surf(u,v):
            c=catmull(np.array(ctr),10); i=int(u*(len(c)-1)); q=c[i]; n=c[min(i+1,len(c)-1)]-c[max(i-1,0)]; n=n/np.linalg.norm(n); o=np.array([n[1],-n[0]])
            return q,o,n
        sheet('lampback',lambda u,v:g(*(surf(u,v)[0]+surf(u,v)[1]*v),-.075 if abs(v)<.05 else -.012),np.linspace(0,1,30),[-.075,-.049,-.02,.02,.049,.075],'black_gloss')
        for i,(u) in enumerate((.12,.33,.54)):   # projector modules
            q,o,n=surf(u,0); c=np.array(g(q[0]-.0,q[1],-.052)); ax=np.array([.92,s*.12,.10])
            lathe('proj',c,ax,[(-.02,.030),(.012,.030),(.016,.027),(.012,.024),(-.004,.022)],'alu',40); lathe('lens',c+ax*.0,ax,[(-.004,.022),(.004,.019),(.009,.011),(.011,0)],'led_lens',32)
            lathe('bz',c,ax,[(-.03,.036),(.004,.036),(.006,.033),(-.02,.031)],'black_gloss',40)
            box('fin',c+np.array([-.03,0,-.01]),(.012,.060,.05),'alu_dark',rot=(0,-.3,0),b=.001)
        U=np.linspace(.02,.97,46)
        def strip(name,v,w,o,m,hh=.004):
            secs=[]
            for u in U:
                q,n,t=surf(u,0); a=q+n*(v-w/2);b=q+n*(v+w/2); secs.append([g(*a,o),g(*b,o),g(*b,o-hh),g(*a,o-hh)])
            loft(name,secs,m,.0008)
        strip('drl',.034,.0075,-.010,'led',.006); strip('drlb',.022,.004,-.016,'alu_dark'); strip('inner',-.036,.003,-.020,'led_dim')
    # mirrors, wiper, details
    use(grp('mirrors'))
    for s in(1,):
        mf=lambda x,y,z:smax((((np.abs(x-.655)/.115)**2.4+(np.abs(y-.985)/.108)**3.2+(np.abs(z-.872-.10*(y-.985))/.040)**2.6)**(1/2.6)-1)*.042,(.655-x)*.9,.006)
        solid('mirror',mf,(.60,.85,.80),(.80,1.12,.94),.004,'paint',True)
        st=lambda x,y,z:smin(cap(x,y,z,(.735,.75,.775),(.71,.92,.858),.009),cap(x,y,z,(.69,.75,.775),(.68,.92,.856),.007),.012)
        solid('stalk',st,(.62,.72,.74),(.78,.98,.92),.004,'carbon',True)
    for s in(1,-1): prism('mg',[(.895,.838),(1.075,.852),(1.070,.905),(.900,.890)],lambda y,z,s=s:(.6555,s*y,z),lambda y,z,s=s:(.6535,s*y,z),'mirror',.0008)
    use(grp('details'))
    def scr(z,y,o=0): return (float(wind(z)-.40*y*y-.30*y**4)+.010+o,y,z+.008)
    tube('wiper',[scr(.672,.44),scr(.680,.18,.006),scr(.690,-.10,.006),scr(.715,-.36)],[.008,.007,.006,.004],'black',10)
    tube('wblade',[scr(.678,.30,-.004),scr(.692,-.02,-.004),scr(.725,-.42,-.004)],.004,'rubber',8)
    lathe('wpiv',scr(.665,.45,-.01),(.4,0,.9),[(-.02,.016),(.016,.015),(.02,.010),(.02,0)],'black',24)
    for y in(.30,):  # fuel cap on the right haunch
        x,yy=-.86,-.66; z=float(Top(x,yy)); n=np.array(normals(outer,np.array([[x,yy,z]]))[0]); 
        lathe('fuel',np.array([x,yy,z]),n,[(-.01,.056),(.004,.056),(.006,.052),(.003,.047),(.003,.022),(.010,.020),(.010,0)],'alu',64)
        for q in range(8): a=2*math.pi*q/8; d,u,v=frame(n); c=np.array([x,yy,z])+(u*math.cos(a)+v*math.sin(a))*.0385; lathe('bolt',c,n,[(0,.0045),(.0065,.0042),(.0065,0)],'steel',6)
    # louvres over the engine
    use(grp('louvres'))
    for i in range(9):
        x=-.70-.105*i
        def lv(y,v,x=x):
            zz=float(roof(x)-.13*y*y-.20*y**4); return (x-.085*v,y,zz+.013-.024*v)
        hw=float(Spl([(-.4,.385),(-1.0,.33),(-1.75,.225)])(x))
        sheet('louvre',lv,np.linspace(-hw,hw,25),np.linspace(0,1,5),'louvre',.006)
    for y in(): 
        sheet('spine',lambda x,v:(x,v*.018,float(roof(x))+.018-.012*abs(v)),np.linspace(-.60,-1.70,30),[-1,-.7,0,.7,1],'roof',.02)
    # rear wing: slim active blade
    use(grp('wing'))
    def af(y):
        c=.235-.05*abs(y/.86)**3; x0=-1.86-.05*abs(y/.86)**2; z0=1.055-.035*abs(y/.86)**4; out=[]
        for t in np.linspace(0,1,14): out.append((x0-c*t,y,z0+.055*t**1.6+.016*math.sin(math.pi*t**.6)))
        for t in np.linspace(1,0,14)[1:-1]: out.append((x0-c*t,y,z0+.055*t**1.6-.014*math.sin(math.pi*t**.6)))
        return out
    loft('blade',[af(y) for y in np.linspace(-.86,.86,41)],'carbon',0)
    for s in(1,-1):
        prism('stay',[(-1.80,.86),(-1.92,.86),(-2.06,1.085),(-1.98,1.075)],lambda x,z,s=s:(x,s*.44,z),lambda x,z,s=s:(x,s*.452,z),'carbon',.002)
        prism('endpl',[(-1.86,1.03),(-1.90,.985),(-2.13,1.02),(-2.16,1.13),(-2.10,1.13)],lambda x,z,s=s:(x,s*.858,z),lambda x,z,s=s:(x,s*.866,z),'carbon',.002)

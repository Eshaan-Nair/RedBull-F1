import bpy, numpy as np, math
from concurrent.futures import ThreadPoolExecutor
F32=np.float32
# ---------- maths ----------
class Spl:
    """natural cubic spline, clamped-linear outside"""
    def __init__(s,pts):
        pts=sorted(pts); s.x=np.array([p[0] for p in pts],float); s.y=np.array([p[1] for p in pts],float)
        n=len(pts); h=np.diff(s.x); A=np.eye(n); b=np.zeros(n)
        for i in range(1,n-1):
            A[i,i-1]=h[i-1];A[i,i]=2*(h[i-1]+h[i]);A[i,i+1]=h[i]
            b[i]=6*((s.y[i+1]-s.y[i])/h[i]-(s.y[i]-s.y[i-1])/h[i-1])
        s.m=np.linalg.solve(A,b); s.h=h
    def __call__(s,q):
        q=np.asarray(q); c=np.clip(q,s.x[0],s.x[-1]); i=np.clip(np.searchsorted(s.x,c)-1,0,len(s.x)-2)
        h=s.h[i];a=(s.x[i+1]-c)/h;b=(c-s.x[i])/h
        r=a*s.y[i]+b*s.y[i+1]+((a**3-a)*s.m[i]+(b**3-b)*s.m[i+1])*h*h/6
        d0=(s.y[1]-s.y[0])/s.h[0]-s.h[0]*(2*s.m[0]+s.m[1])/6
        d1=(s.y[-1]-s.y[-2])/s.h[-1]+s.h[-1]*(s.m[-2]+2*s.m[-1])/6
        return r+np.where(q<s.x[0],(q-s.x[0])*d0,0)+np.where(q>s.x[-1],(q-s.x[-1])*d1,0)
def smax(a,b,r):
    h=np.maximum(r-np.abs(a-b),0)/r; return np.maximum(a,b)+h*h*h*r/6
def smin(a,b,r): return -smax(-a,-b,r)
def sstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*t*(t*(6*t-15)+10)
def gauss(x,c,w): return np.exp(-((x-c)/w)**2)
def poly(px,py,pts,r=0.0):
    """signed distance to polygon (neg inside), rounded by r (polygon shrunk then grown)"""
    P=np.array(pts,float); n=len(P)
    d=None; s=None
    for i in range(n):
        a=P[i];b=P[(i+1)%n]; ex,ey=b-a; wx=px-a[0]; wy=py-a[1]
        t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1)
        q=(wx-ex*t)**2+(wy-ey*t)**2
        d=q if d is None else np.minimum(d,q)
        c1=(py>=a[1]);c2=(py<b[1]);c3=(ex*wy>ey*wx)
        f=(c1&c2&c3)|(~c1&~c2&~c3)
        s=f if s is None else s^f
    return np.where(s,-1,1)*np.sqrt(d)
def rpoly(px,py,pts,r):
    """rounded polygon: inset polygon by r, then offset out"""
    P=np.array(pts,float); n=len(P)
    A=0.5*sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)); sg=1 if A>0 else -1
    Q=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u=(b-a)/np.linalg.norm(b-a); v=(c-b)/np.linalg.norm(c-b)
        nu=np.array([-u[1],u[0]])*sg; nv=np.array([-v[1],v[0]])*sg
        k=1+nu@nv; Q.append(b+(nu+nv)*r/max(k,.25))
    return poly(px,py,Q)-r
# ---------- isosurface (surface nets) ----------
def isosurf(f,lo,hi,h,workers=8):
    ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)]; n=[len(a) for a in ax]
    G=np.empty(n,F32); Y=ax[1][None,:,None];Z=ax[2][None,None,:]
    def job(i0):
        i1=min(i0+12,n[0]); G[i0:i1]=f(ax[0][i0:i1][:,None,None],Y,Z)
    with ThreadPoolExecutor(workers) as ex: list(ex.map(job,range(0,n[0],12)))
    S=G<0
    c=np.zeros([k-1 for k in n],np.uint8)
    for a in (0,1):
        for b in (0,1):
            for d in (0,1): c+=S[a:n[0]-1+a,b:n[1]-1+b,d:n[2]-1+d]
    act=np.argwhere((c>0)&(c<8)); idx=np.full(c.shape,-1,np.int32); idx[tuple(act.T)]=np.arange(len(act))
    acc=np.zeros((len(act),3));w=np.zeros(len(act))
    I,J,K=act.T
    for axis in range(3):
        for u in (0,1):
            for v in (0,1):
                o=[0,0,0]; o[(axis+1)%3]=u; o[(axis+2)%3]=v; o2=list(o);o2[axis]=1
                a=G[I+o[0],J+o[1],K+o[2]];b=G[I+o2[0],J+o2[1],K+o2[2]]
                m=(a<0)!=(b<0); t=np.where(m,a/np.where(m,a-b,1),0)
                p=np.tile(np.array(o,float),(len(act),1)); p[:,axis]+=t
                acc+=p*m[:,None]; w+=m
    V=np.array(lo)+h*(act+acc/w[:,None])
    faces=[]
    for axis in range(3):
        u=(axis+1)%3;v=(axis+2)%3
        sl=[slice(None)]*3; sl[axis]=slice(0,n[axis]-1); s2=[slice(None)]*3; s2[axis]=slice(1,n[axis])
        A=S[tuple(sl)];B=S[tuple(s2)]; e=np.argwhere(A!=B)
        ok=(e[:,u]>0)&(e[:,v]>0)&(e[:,u]<n[u]-1)&(e[:,v]<n[v]-1); e=e[ok]
        flip=A[tuple(e.T)]
        def cell(du,dv):
            q=e.copy();q[:,u]-=du;q[:,v]-=dv; return idx[tuple(q.T)]
        q=np.stack([cell(1,1),cell(0,1),cell(0,0),cell(1,0)],1)
        q=np.where(flip[:,None],q,q[:,::-1]); faces.append(q)
    Q=np.concatenate(faces); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
    return V,T
def grad(f,V,e=4e-4):
    x,y,z=V.T; g=np.stack([f(x+e,y,z)-f(x-e,y,z),f(x,y+e,z)-f(x,y-e,z),f(x,y,z+e)-f(x,y,z-e)],1)/(2*e); return g
def pmap(fn,V,k=200000):
    if len(V)<=k: return fn(V)
    with ThreadPoolExecutor(8) as ex: return np.concatenate(list(ex.map(fn,[V[i:i+k] for i in range(0,len(V),k)])))
def project(f,V,it=4,mx=.004):
    for _ in range(it):
        def st(v):
            g=grad(f,v); d=f(*v.T); s=g*(d/np.maximum((g*g).sum(1),1e-6))[:,None]
            l=np.linalg.norm(s,axis=1,keepdims=True); return s*np.minimum(1,mx/np.maximum(l,1e-12))
        V=V-pmap(st,V)
    return V
def normals(f,V):
    g=pmap(lambda v:grad(f,v),V); return g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12)
# ---------- mesh ops ----------
def compact(V,T):
    u,inv=np.unique(T,return_inverse=True); return V[u],inv.reshape(T.shape)
def clip(V,T,s):
    """keep s<0"""
    s=np.where(np.abs(s)<1e-7,-1e-7,s); ins=s<0; k=ins[T].sum(1)
    keep=T[k==3]; out=[keep]; nv=[V]; base=len(V)
    def cut(tri,one):
        nonlocal base
        m=ins[tri] if one else ~ins[tri]; r=m.argmax(1); i=np.arange(len(tri))
        a=tri[i,r];b=tri[i,(r+1)%3];c=tri[i,(r+2)%3]
        E=np.concatenate([np.stack([a,b],1),np.stack([a,c],1)]); Es=np.sort(E,1)
        return a,b,c,Es
    p1=T[k==1];p2=T[k==2]
    a1,b1,c1,E1=cut(p1,True);a2,b2,c2,E2=cut(p2,False)
    E=np.concatenate([E1,E2])
    if len(E):
        ue,inv=np.unique(E,axis=0,return_inverse=True); inv=inv.reshape(-1)
        sa=s[ue[:,0]];sb=s[ue[:,1]];t=(sa/(sa-sb))[:,None]
        nv.append(V[ue[:,0]]*(1-t)+V[ue[:,1]]*t); inv=inv+base
        n1=len(p1);n2=len(p2); ab1=inv[:n1];ac1=inv[n1:2*n1];ab2=inv[2*n1:2*n1+n2];ac2=inv[2*n1+n2:]
        out.append(np.stack([a1,ab1,ac1],1)); out.append(np.stack([ab2,b2,c2],1)); out.append(np.stack([ab2,c2,ac2],1))
    return compact(np.concatenate(nv),np.concatenate(out))
def weld(V,T,e=1e-5):
    k=np.round(V/e).astype(np.int64); _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1)
    T=inv[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; return compact(V[i],T)
def boundary(T):
    E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); k=np.sort(E,1); _,inv,c=np.unique(k,axis=0,return_inverse=True,return_counts=True)
    return E[c[inv.reshape(-1)]==1]
def shell(V,T,N,t=.012,r=.0022,seam=True):
    """give a skin rounded edges and thickness. seam: do not roll edges lying on y=0"""
    E=boundary(T)
    if seam: E=E[~((np.abs(V[E[:,0],1])<2e-5)&(np.abs(V[E[:,1],1])<2e-5))]
    d=V[E[:,1]]-V[E[:,0]]; o=np.zeros_like(V)
    ln=np.linalg.norm(d,axis=1,keepdims=True)
    c=np.cross(d,N[E[:,0]]+N[E[:,1]]); np.add.at(o,E[:,0],c);np.add.at(o,E[:,1],c)
    b=np.unique(E); 
    # smooth the outward direction along the loop a little
    for _ in range(3):
        o2=o.copy(); np.add.at(o2,E[:,0],o[E[:,1]]);np.add.at(o2,E[:,1],o[E[:,0]]); o=o2
    O=o[b]; O-=N[b]*(O*N[b]).sum(1,keepdims=True); O/=np.maximum(np.linalg.norm(O,axis=1,keepdims=True),1e-12)
    if seam:
        m=np.abs(V[b,1])<2e-5; O[m,1]=0
    n=len(V); rings=[]; rn=[]
    for ang in (30,60,90):
        a=math.radians(ang); rings.append(V[b]+O*r*math.sin(a)-N[b]*r*(1-math.cos(a))); rn.append(O*math.sin(a)+N[b]*math.cos(a))
    rings.append(V[b]+O*r-N[b]*t); rn.append(O)
    inner=V-N*t; 
    VV=np.concatenate([V]+rings+[inner]); NN=np.concatenate([N]+rn+[-N])
    mp=np.full(n,-1); mp[b]=np.arange(len(b)); e0=mp[E[:,0]];e1=mp[E[:,1]]; L=len(b); fs=[T]
    prev0,prev1=E[:,0],E[:,1]
    for k in range(4):
        q0=n+k*L+e0;q1=n+k*L+e1
        fs+= [np.stack([prev1,prev0,q0],1),np.stack([prev1,q0,q1],1)]; prev0,prev1=q0,q1
    base=n+4*L; fs+=[np.stack([prev1,prev0,base+E[:,0]],1),np.stack([prev1,base+E[:,0],base+E[:,1]],1)]
    fs.append(T[:,::-1]+base)
    return VV,np.concatenate(fs),NN
def mirror(V,T,N):
    M=np.array([1,-1,1]); return V*M,T[:,::-1],N*M
def join(*ms):
    V=[];T=[];N=[];b=0
    for v,t,n in ms: V.append(v);T.append(t+b);N.append(n);b+=len(v)
    return np.concatenate(V),np.concatenate(T),np.concatenate(N)
def mkobj(name,V,F,mat=None,N=None,col=None,smooth=True):
    me=bpy.data.meshes.new(name); V=np.asarray(V,F32); F=np.asarray(F,np.int32)
    k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',np.full(len(F),smooth))
    if N is not None: me.normals_split_custom_set_from_vertices(np.asarray(N,F32).tolist())
    ob=bpy.data.objects.new(name,me)
    if mat: me.materials.append(mat)
    (col or bpy.context.scene.collection).objects.link(ob); return ob
def collection(name,parent=None):
    c=bpy.data.collections.get(name)
    if not c: c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c
# ---------- materials ----------
def mat(name,base=(.8,.8,.8),metal=0,rough=.4,coat=0,coat_rough=.02,ior=1.5,trans=0,emit=None,es=0,alpha=1,**kw):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); I=b.inputs
    I['Base Color'].default_value=(*base,1);I['Metallic'].default_value=metal;I['Roughness'].default_value=rough
    I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=coat_rough;I['IOR'].default_value=ior
    I['Transmission Weight'].default_value=trans;I['Alpha'].default_value=alpha
    if emit: I['Emission Color'].default_value=(*emit,1);I['Emission Strength'].default_value=es
    m.diffuse_color=(*base,1); return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def gpu(samples=64,res=(1280,720),pct=100):
    s=bpy.context.scene; s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=(d.type=='OPTIX')
    c=s.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.01
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True
    c.max_bounces=10; c.glossy_bounces=6; c.transmission_bounces=8; c.transparent_max_bounces=12; c.sample_clamp_indirect=8
    c.caustics_reflective=False;c.caustics_refractive=False
    s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=pct
    s.render.image_settings.file_format='PNG'
def render(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
def camera(eye,at,fov=30,roll=0,shift=(0,0),dof=None,fstop=2.8):
    from mathutils import Vector,Matrix
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); bpy.context.scene.collection.objects.link(o)
    d=(Vector(at)-Vector(eye)); o.rotation_euler=(d.to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler()
    o.location=eye; c.angle=math.radians(fov); c.shift_x,c.shift_y=shift; c.clip_end=500
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=fstop
    bpy.context.scene.camera=o; return o
def area(loc,at,size,power,color=(1,1,1),name='L',shape='RECTANGLE',spread=180,vis_cam=False):
    from mathutils import Vector
    l=bpy.data.lights.new(name,'AREA'); l.shape=shape; l.size,l.size_y=size; l.energy=power; l.color=color; l.spread=math.radians(spread)
    o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.collection.objects.link(o); o.visible_camera=vis_cam; return o

from body import *
from lib import *
G=.0021  # half gap between panels
def build(h,col,M,t=.013):
    lo,hi=(-2.3,-3*h,.05),(2.4,1.09,1.17)
    def base(f):
        V,T=isosurf(f,lo,hi,h); V=project(f,V,5); V,T=clip(V,T,-V[:,1]); V[np.abs(V[:,1])<2e-4,1]=0; return V,T
    S,Sd=base(outer),base(fdoor); out={}
    def cut(src,fs):
        V,T=src
        for f in fs:
            V,T=clip(V,T,f(*V.T))
        return V,T
    def arch(x,y,z):
        a,b=archr(x,z); return np.where(y>.45,np.maximum(AF-a,AR-b),-1)
    neg=lambda f,g=G:(lambda x,y,z:g-f(x,y,z))
    pos=lambda f,g=G:(lambda x,y,z:f(x,y,z)+g)
    def add(name,src,fs,mat,f=outer,th=t,r=.0026,off=0,both=True):
        V,T=cut(src,fs); N=normals(f,V); 
        if off: V=V+N*off
        a=shell(V,T,N,th,r); m=join(a,mirror(*a)) if both else a
        out[name]=mkobj(name,m[0],m[1],M[mat],m[2],col); return out[name]
    front=lambda x,y,z: xfe(z)-x        # neg = ahead of fender edge
    rear=lambda x,y,z: x-xre(z)
    sill=lambda x,y,z:np.where(x>1.1,.150,.185)-z
    body=lambda x,y,z:.004-cw(x,y,z)
    cab=lambda x,y,z:cw(x,y,z)+.004
    split=lambda x,y,z:np.where(x>1.2,.150-z,-1)
    screen=lambda x,y,z:np.maximum.reduce([dG(x,y,z)+.050,dR(x,y,z)+.040,cw(x,y,z)+.020,.2-x])
    dlo=lambda x,y,z:np.maximum.reduce([dW(x,y,z)+.045,dR(x,y,z)+.050,cw(x,y,z)+.024,-.50+.55*(z-.8)-x,.42-np.abs(y)])
    nocab=[body]
    ap=[neg(o_duct,0),neg(o_mouth,0),neg(o_lamp,.0015),neg(o_hoodvent,0),neg(o_tail,0),arch]
    add('front_clam',S,[pos(front),neg(o_hood),sill,*ap,*nocab],'paint',r=.003)
    add('hood',S,[pos(o_hood),neg(o_hoodvent,0),*nocab],'paint')
    add('door',Sd,[neg(front),neg(rear),sill,*nocab],'paint',f=fdoor)
    add('rear_clam',S,[pos(rear),neg(o_cover),*ap,*nocab,lambda x,y,z:.20+.16*sstep(-1.65,-2.15,x)-z],'paint',r=.003)
    add('canopy',S,[cab,neg(screen,.0015),neg(dlo,.0015),neg(o_cover)],'roof')
    add('screen',S,[pos(screen,.0015)],'glass',th=.004,r=.001)
    add('side_glass',S,[pos(dlo,.0015)],'glass',th=.004,r=.001)
    add('lamp_glass',S,[pos(o_lamp,.0015)],'lens',th=.003,r=.001)
    add('cover',S,[pos(o_cover)],'glass_rear',th=.004,r=.001)
    # dark layer under the door so the overhanging fenders open into black ducts
    add('underlayer',Sd,[lambda x,y,z:x-1.0,lambda x,y,z:-.98-x,lambda x,y,z:z-.70,arch,sill,*nocab],'black',f=fdoor,off=-.016,th=.004,r=.001)
    out['_S']=S; return out

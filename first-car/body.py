"""Body surface of the car, as implicit functions of (x forward, y left, z up), metres."""
from lib import *
XF,XR=1.38,-1.30
RF,RR=.352,.366
AF,AR=.386,.402
zc=Spl([(2.45,.375),(2.1,.47),(1.75,.555),(1.4,.62),(1.0,.685),(.5,.735),(-.2,.785),(-.8,.822),(-1.3,.853),(-1.8,.885),(-2.2,.925)])
zf=Spl([(2.45,.365),(2.15,.505),(1.8,.68),(1.38,.785),(1.0,.765),(.5,.705),(.05,.70),(-.45,.785),(-.9,.885),(-1.28,.925),(-1.75,.912),(-2.2,.925)])
yc=Spl([(2.4,.70),(1.38,.80),(.4,.77),(-.5,.80),(-1.3,.835),(-2.2,.79)])
wm=Spl([(2.45,.90),(1.9,.955),(1.38,.990),(.85,.965),(.3,.945),(-.25,.955),(-.8,.995),(-1.3,1.012),(-1.75,.99),(-2.2,.935)])
rs=Spl([(2.4,.12),(1.4,.13),(.5,.10),(-.3,.09),(-1.3,.12),(-2.2,.10)])
def Top(x,y):
    y=np.abs(y); c=zc(x);f=zf(x);k=yc(x); t=y/k
    b=sstep(.30,1.0,t)
    return c+(f-c)*b-.06*y*y*(1-b)-1.9*np.maximum(y-k,0)**2-7*np.maximum(y-k,0)**3
def archr(x,z): return np.hypot(x-XF,z-RF),np.hypot(x-XR,z-RR)
def scallop(x,z):
    zs=.445+.075*(.35-x)*.8
    env=sstep(1.25,.55,x)*sstep(-1.15,-.55,x)
    d=.120*env*gauss(z,zs,.150)
    # taut upper edge: a crisp line running down the door
    return d
def Side(x,z,door=False):
    w=wm(x)-.70*np.maximum(z-.55,0)**2-.45*np.maximum(.40-z,0)**2
    a,b=archr(x,z)
    w=w+.014*gauss(a,AF,.05)+.016*gauss(b,AR,.055)
    if door: w=w-scallop(x,z)
    return w
def XNose(y,z):
    y=np.abs(y); return 2.27-.26*y**2.2-.16*y**6-1.1*(z-.30)**2
def XTail(y,z):
    y=np.abs(y); return -2.13+.12*y**2.2+.12*y**6+.20*np.maximum(.86-z,0)**1.3
wind=Spl([(.45,1.80),(.55,1.56),(.65,1.33),(.75,1.10),(.85,.865),(.95,.615),(1.03,.39),(1.10,.13),(1.16,-.2)])
roof=Spl([(1.3,.86),(.8,1.03),(.4,1.10),(.1,1.115),(-.3,1.098),(-.8,1.03),(-1.3,.95),(-1.8,.888),(-2.2,.84)])
gb=Spl([(1.5,.80),(1.0,.80),(.5,.775),(0,.735),(-.5,.665),(-1.0,.56),(-1.5,.435),(-2.2,.27)])
def dW(x,y,z): return (x-(wind(z)-.40*y*y-.30*y**4))*.40
def dR(x,y,z): return z-(roof(x)-.13*y*y-.20*y**4)
def dG(x,y,z): return (np.abs(y)-(gb(x)-.48*(z-.78)-.6*np.maximum(z-.78,0)**2))*.87
def lower(x,y,z,door=False):
    ay=np.abs(y)
    t=(z-Top(x,y))*.94; s=ay-Side(x,z,door); n=(x-XNose(y,z)); r=(XTail(y,z)-x)
    f=smax(t,s,rs(x)); f=smax(f,n,.10); f=smax(f,r,.035); return smax(f,.12-z,.03)
def green(x,y,z):
    return smax(green0(x,y,z),XTail(y,z)+.30-x,.02)
def green0(x,y,z):
    f=smax(dW(x,y,z),dR(x,y,z),.07); f=smax(f,dG(x,y,z),.085); return smax(f,.55-z,.02)
def outer(x,y,z): return smin(lower(x,y,z),green(x,y,z),.045)
def fdoor(x,y,z): return smin(lower(x,y,z,True),green(x,y,z),.045)
def cw(x,y,z): return green(x,y,z)-lower(x,y,z)     # <0 on the cabin, >0 on the body
# ---- 2D outlines ----
def o_duct(x,y,z): return np.where(x>1.75,rpoly(np.abs(y),z,[(.47,.185),(.83,.19),(.885,.30),(.86,.415),(.66,.375),(.50,.30)],.025),1.)
def o_mouth(x,y,z): return np.where(x>1.8,rpoly(np.abs(y),z,[(-.4,.18),(.415,.18),(.44,.225),(.40,.285),(-.4,.285)],.02),1.)
def o_lamp(x,y,z):
    p=[(2.06,.50),(2.09,.56),(1.98,.70),(1.80,.83),(1.50,.905),(1.60,.845),(1.82,.72)]
    return np.where((z>.40)&(x>1.2),rpoly(x,np.abs(y),p,.008),1.)
def o_hoodvent(x,y,z):
    return np.where((x>1.0)&(z>.45),rpoly(x,np.abs(y),[(1.72,.10),(1.76,.40),(1.60,.505),(1.45,.52),(1.62,.36),(1.64,.10)],.02),1.)
def o_tail(x,y,z): return np.where(x<-1.85,rpoly(np.abs(y),z,[(-.4,.40),(.64,.40),(.80,.50),(.895,.70),(.885,.80),(.80,.852),(-.4,.852)],.025),1.)
def xfe(z): return np.interp(z,[.05,.22,.42,.60,.70,.80],[.80,.82,.93,.83,.60,.38])*0+ (Spl([(.10,.86),(.25,.86),(.42,.90),(.56,.80),(.66,.62),(.74,.36)])(z))
def xre(z): return Spl([(.10,-.62),(.25,-.62),(.42,-.72),(.58,-.66),(.70,-.44),(.80,-.10)])(z)
def o_cover(x,y,z): 
    ay=np.abs(y); return np.where(z>.7,np.maximum(np.maximum(ay-Spl([(-.4,.43),(-1.0,.375),(-1.75,.27)])(x),x+.60+.12*ay*ay),-1.70-x),1.)
def o_hood(x,y,z):
    ay=np.abs(y); return np.where(z>.35,np.maximum(ay-Spl([(2.1,.42),(1.6,.52),(1.2,.66),(.8,.70)])(x),np.maximum(x-(1.98-.35*ay**2),1.17-x)),1.)

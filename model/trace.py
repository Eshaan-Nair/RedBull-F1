import bpy,numpy as np,os
D='C:/RedBullF1/model/'
i=bpy.data.images.load(D+'ref/side.png'); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1][396:486,728:1012,:3]
K=10; H,W=a.shape[:2]; yy=(np.arange(H*K)+.5)/K-.5; xx=(np.arange(W*K)+.5)/K-.5
def up(c):
    t=np.stack([np.interp(xx,np.arange(W),r) for r in c]); return np.stack([np.interp(yy,np.arange(H),t[:,k]) for k in range(W*K)],1)
def blur(c,s):
    r=int(3*s); g=np.exp(-.5*(np.arange(-r,r+1)/s)**2); g/=g.sum(); p=np.pad(c,r,mode='edge')
    p=np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),0,p); return np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),1,p)
r,g,b=[blur(up(a[...,k]),5.5) for k in range(3)]
st=lambda v,t,s:np.clip((v-t)/s+.5,0,1)
X,Y=np.meshgrid(xx+728,yy+396); col=st(r,.52,.05)*st(.50-b,0,.08)*(Y<np.where((X>835)&(X<965),479.5,483.5))*~((X<788)&(Y>465))*~((X>800)&(X<826)&(Y>469.5)&(Y>467+0*X)&(X<822))*~((X>955)&(Y<428)); win=(X>758)&(X<806)&(Y>409)&(Y<430); front=(X<774)&(Y<466); col=np.where(win|front|((X<797)&(Y<436)),1,col); edge=np.clip((X-(806-23*(Y-402)/30))/.6+.5,0,1); red=col*st(.52-g/np.maximum(r,.05),0,.10)
def save(m,n):
    o=np.ones((H*K,W*K,4),np.float32); o[...,3]=m[::-1]; im=bpy.data.images.new(n,W*K,H*K,alpha=True); im.pixels.foreach_set(o.ravel()); im.filepath_raw=D+'tex/'+n+'.png'; im.file_format='PNG'; im.save()
red=np.where(win,edge,red); red=np.where(front,0,red); save(col,'bull_all'); save(red,'bull_red')

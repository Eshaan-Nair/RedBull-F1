# contact sheet: python sheet.py out cols a.png b.png ... (run inside blender)
import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; ims=[]
for p in A[2:]:
    i=bpy.data.images.load(p); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); ims.append(a.reshape(h,w,4))
c=int(A[1]); H=max(i.shape[0] for i in ims);W=max(i.shape[1] for i in ims); r=-(-len(ims)//c); O=np.zeros((r*H,c*W,4),np.float32);O[...,3]=1
for k,i in enumerate(ims):
    y=(r-1-k//c)*H;x=(k%c)*W;O[y:y+i.shape[0],x:x+i.shape[1]]=i
o=bpy.data.images.new('o',c*W,r*H); o.pixels.foreach_set(O.ravel()); o.filepath_raw=A[0]; o.file_format='PNG'; o.save()

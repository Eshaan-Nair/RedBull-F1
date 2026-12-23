import bpy,sys,os,glob,numpy as np
A=sys.argv[sys.argv.index('--')+1:]
for p in glob.glob(A[0]+'/*.png'):
    i=bpy.data.images.load(p); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h//2,2,w//2,2,4).mean((1,3)); a[...,3]=1
    o=bpy.data.images.new('o',w//2,h//2); o.pixels.foreach_set(a.astype(np.float32).ravel()); o.filepath_raw=A[1]+'/'+os.path.basename(p); o.file_format='PNG'; o.save(); print(os.path.basename(p),w//2,h//2)

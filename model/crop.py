import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; i=bpy.data.images.load(A[0]); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4); x0,y0,x1,y1=map(int,A[2:6]); k=int(A[6])
b=a[h-y1:h-y0,x0:x1].repeat(k,0).repeat(k,1).copy(); o=bpy.data.images.new('o',b.shape[1],b.shape[0]); o.pixels.foreach_set(b.ravel()); o.filepath_raw=A[1]; o.file_format='PNG'; o.save()

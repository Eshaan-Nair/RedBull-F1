import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; i=bpy.data.images.load(A[0]); w,h=i.size; print(w,h); a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1] # top-down
b=np.rot90(a,1)[::-1]; o=bpy.data.images.new('o',b.shape[1],b.shape[0]); o.pixels.foreach_set(b.ravel().copy()); o.filepath_raw=A[1]; o.file_format='PNG'; o.save()

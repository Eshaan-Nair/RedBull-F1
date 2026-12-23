import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import car; from lib import *
A=sys.argv[sys.argv.index('--')+1:]; t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); car.build(float(A[0]))
bpy.ops.wm.save_as_mainfile(filepath=A[1]); print('built',time.time()-t,len(bpy.data.objects))

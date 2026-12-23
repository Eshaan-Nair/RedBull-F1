import sys; sys.path.insert(0,'.')
from f1mech import *; A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); build(float(A[0])); oneside('endp'); oneside('rep'); bpy.ops.wm.save_as_mainfile(filepath=A[1]); print(len(bpy.data.objects))

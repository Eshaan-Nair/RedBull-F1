import bpy,sys,os
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); dg=bpy.context.evaluated_depsgraph_get(); n=0;by={}
for o in bpy.data.objects:
    if o.type=='MESH':
        me=o.evaluated_get(dg).to_mesh(); k=sum(len(p.vertices)-2 for p in me.polygons); n+=k; c=o.users_collection[0].name; by[c]=by.get(c,0)+k
print('TRIS',n,sorted(by.items(),key=lambda x:-x[1])[:8],'objects',len(bpy.data.objects))
bpy.ops.export_scene.gltf(filepath=A[1],export_apply=True,export_draco_mesh_compression_enable=True); print('GLB draco MB',os.path.getsize(A[1])/1e6)

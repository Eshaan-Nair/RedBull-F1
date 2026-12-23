setm('paint',(.56,.57,.57),metal=.55,rough=.30); setm('roof',(.56,.57,.57),metal=.55,rough=.30)
OR=(.95,.16,.01); setm('accent',OR,rough=.3); setm('crackle',(.05,.052,.055),metal=.4,rough=.4); setm('accent_leather',OR,rough=.6); setm('rim',(.09,.09,.095),metal=.9,rough=.3); setm('gold',(.80,.80,.82),metal=1,rough=.18); setm('display',es=0); tint((.12,.13,.14)); setm('led',es=3)
# keep only the left half of everything that is skin
import bmesh
for c in C:
    if c.name.startswith(('p_','louvres','mirrors','details','lamps','wing','frontpanel','tailpanel')):
        for o in c.objects:
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_outer=True)
            nm=None; bm.to_mesh(o.data); bm.free()
hide('sills_') 
m=mat('paper',(.74,.735,.71),rough=.75); plane((40,40),(0,0,0),m); world((.95,.97,1),.55)
area((-1.5,3.2,6.5),(0,0,0),(4,2.6),430,(1,.98,.95)); area((3,-2.5,7),(0,0,0),(1.2,1.2),210); area((0,0,9),(0,0,0),(8,.5),90)
c=camera((0,-.0,16),(0,0,0),21.5); c.rotation_euler=(0,0,math.pi); view(.0,'AgX - Medium High Contrast')

"""frames -> small videos. Top half is the picture, bottom half its see-through mask; the page puts them back together.
also makes the sharp still for each step"""
import bpy,sys,os,glob,numpy as np
from concurrent.futures import ThreadPoolExecutor
A=sys.argv[sys.argv.index('--')+1:]; H=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); F=H+'/frames/'; M=H+'/../media/'; T=A[1]+'/enc/'; os.makedirs(T,exist_ok=True)
S=bpy.context.scene
def px(p):
    i=bpy.data.images.load(p); i.alpha_mode='CHANNEL_PACKED'; i.colorspace_settings.name='Non-Color'; w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h,w,4)
def png(a,p,fmt='PNG'):
    h,w=a.shape[:2]; i=bpy.data.images.new('o',w,h,alpha=True); i.alpha_mode='CHANNEL_PACKED'; i.colorspace_settings.name='Non-Color'; i.pixels.foreach_set(a.astype(np.float32).ravel()); i.filepath_raw=p; i.file_format=fmt; i.save(quality=88) if fmt=='WEBP' else i.save(); bpy.data.images.remove(i)
if A[0]=='stills':
    for k in range(5): png(px(F+f'stills/pose{k}.png'),M+f'step{k}.webp','WEBP')
else:
    m=A[0]; fs=sorted(glob.glob(F+m+'_*.png')); n=len(fs)
    for j,p in enumerate(fs):
        a=px(p); h,w=a.shape[:2]; o=np.ones((h*2,w,4),np.float32); al=a[...,3:4]
        o[h:,:,:3]=a[...,:3]*al           # colour already multiplied by the mask: no pale edges
        o[:h,:,:3]=al; png(o,T+f'{m}_{j:03d}.png')
    S.view_settings.view_transform='Standard'; S.render.resolution_x=1920; S.render.resolution_y=2160; S.render.resolution_percentage=100; S.render.fps=60; S.frame_start=1; S.frame_end=n
    se=S.sequence_editor_create()
    for d in('fwd','rev'):
        for s in list(se.strips): se.strips.remove(s)
        L=[f'{m}_{j:03d}.png' for j in range(n)]; L=L if d=='fwd' else L[::-1]
        s=se.strips.new_image('v',T+L[0],1,1)
        for q in L[1:]: s.elements.append(q)
        s.frame_final_duration=n; s.colorspace_settings.name='sRGB'
        im=S.render.image_settings
        if hasattr(im,'media_type'): im.media_type='VIDEO'
        im.file_format='FFMPEG'; f=S.render.ffmpeg; f.format='MPEG4'; f.codec='H264'; f.constant_rate_factor='CUSTOM' if False else 'HIGH'; f.ffmpeg_preset='GOOD'; f.gopsize=12; f.max_b_frames=0; f.use_max_b_frames=True; f.audio_codec='NONE'
        a,b=(m[0],m[1]) if d=='fwd' else (m[1],m[0]); S.render.use_file_extension=False; S.render.filepath=M+f'move{a}{b}.mp4'; bpy.ops.render.render(animation=True); print(S.render.filepath,os.path.getsize(M+f'move{a}{b}.mp4')//1024,'KB')

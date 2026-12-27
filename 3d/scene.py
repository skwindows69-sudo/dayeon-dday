# 실사형 3D 위젯 장면. pip install bpy (Python 3.13) 후: python scene.py 출력폴더 1 32 D-DAY D-1 D-2 ...
# 같은 폴더에 Noto Sans KR 굵기 700/900 글꼴을 noto700.ttf, noto900.ttf로 둔다.
import bpy, sys, math, os, glob
from mathutils import Vector
W=os.path.dirname(os.path.abspath(__file__))
out, S, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); labels=sys.argv[4:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles
c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.seed=7
sc.render.resolution_x=340*S; sc.render.resolution_y=300*S; sc.render.use_persistent_data=True
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0.1
def lin(h): 
    v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1,)
def mat(n,col,rough,coat=0,bump=0,scale=300,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=col; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat
    for a,v in k.items(): b.inputs[a].default_value=v
    if bump:
        t=nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale
        tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],t.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01
        nt.links.new(t.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
navy=mat('navy',lin('F2453D'),.4,.25,.12,180)
coral=mat('coral',lin('FF7F98'),.32,.4)
dcol=mat('dcol',lin('FFA0AE'),.32,.4)
cream=mat('cream',lin('FFFFFF'),.35,.3)
wall=mat('wall',lin('E2F3F6'),.9)
def wood():
    m=mat('wood',(0,0,0,1),.45,.15); nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED')
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,5,5); L.new(tc.outputs['Object'],mp.inputs[0])
    a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=1.6; a.inputs['Detail'].default_value=8; a.inputs['Distortion'].default_value=.6; L.new(mp.outputs[0],a.inputs['Vector'])
    mp2=N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(1.5,60,60); L.new(tc.outputs['Object'],mp2.inputs[0])
    f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=2; f.inputs['Detail'].default_value=5; L.new(mp2.outputs[0],f.inputs['Vector'])
    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.35; L.new(f.outputs[0],ad.inputs[0]); L.new(a.outputs[0],ad.inputs[2])
    r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.45; e[0].color=lin('CFAE8C'); e[1].position=.9; e[1].color=lin('F1DEC6'); L.new(ad.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.15; bp.inputs['Distance'].default_value=.02; L.new(f.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def slab(n,w,h,d,r,m,bev=.035):
    cu=bpy.data.curves.new(n,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    sp=cu.splines.new('POLY'); pts=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(17):
            a=math.radians(a0+90*i/16); pts.append((cx+r*math.cos(a),cy+r*math.sin(a),0,1))
    sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=q
    sp.use_cyclic_u=True; cu.extrude=d/2-bev; cu.bevel_depth=bev; cu.bevel_resolution=6; cu.offset=-bev
    o=bpy.data.objects.new(n,cu); sc.collection.objects.link(o); cu.materials.append(m); return o
F7=bpy.data.fonts.load(W+'/noto700.ttf'); F9=bpy.data.fonts.load(W+'/noto900.ttf')
def text(s,size,font,m,ext,bev,space=1):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.font=font; cu.size=size; cu.extrude=ext; cu.bevel_depth=bev; cu.bevel_resolution=4; cu.offset=-bev*.5
    cu.space_character=space; cu.resolution_u=16; cu.materials.append(m); o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); bpy.context.view_layer.update()
    xs=[v[0] for v in o.bound_box]; return o,min(xs),max(xs)
H=2.5; D=.42
root=bpy.data.objects.new('root',None); sc.collection.objects.link(root)
root.location=(0,0,H/2+.005); root.rotation_euler=(math.radians(84),0,math.radians(-7))
def put(o,x,y,z): o.parent=root; o.location=(x,y,z)
put(slab('navy',3.1,H,D,.3,navy),0,0,0)
put(slab('coral',3.1,H,.2,.3,coral),.11,0,-(D/2+.1))
Z=D/2
o,a,b=text('2028 수능까지',.80,F7,cream,.014,.005,1.08); put(o,-(a+b)/2,  .72,Z+.012)
o,a,b=text('2027. 11. 18 (목)',.72,F7,cream,.014,.005); put(o,-(a+b)/2,-.96,Z+.012)
SZ=3.4; EX=.09; BV=.022
def number(lab):
    # 숫자 칸 너비를 고정해 자리마다 같은 위치에 놓는다
    obs=[]; x=0; adv={'D':.86,'-':.46,'+':.70,'A':.80,'Y':.76}
    ws=[(adv[ch] if not(i==3 and ch=='A') else .82) if ch in adv else .72 for i,ch in enumerate(lab)]
    k=min(1,2.86/sum(ws)); tot=sum(ws)*k; x=-tot/2+.04
    for i,(ch,w) in enumerate(zip(lab,ws)):
        o,a,b=text(ch,SZ*k,F9,dcol if (i==0) else cream,EX,BV); put(o,x+w*k/2-(a+b)/2,-.43*k,Z+EX+.01); obs.append(o); x+=w*k
    return obs
def add(o,m): o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,0)); add(bpy.context.object,wood())
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,7,0),rotation=(math.radians(90),0,0)); add(bpy.context.object,wall)
# 연필
def cyl(r1,r2,p,q,m,v=6):
    p,q=Vector(p),Vector(q); d=q-p
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r1,radius2=r2,depth=d.length,location=(p+q)/2); o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return add(o,m)
lead=mat('lead',(.02,.02,.02,1),.4); raw=mat('raw',lin('E3BE8E'),.7); 
p=Vector((-1.75,-1.02,.075)); u=Vector((1,-.1,0)).normalized()
cyl(.075,.075,p,p+u*2.5,coral); cyl(.075,.02,p+u*2.5,p+u*2.78,raw,24); cyl(.02,.004,p+u*2.78,p+u*2.86,lead,16)
# 뒤쪽 화분(흐림)
pot=mat('pot',lin('FFFFFF'),.5); leaf=mat('leaf',lin('5DB53C'),.45)
cyl(.38,.5,(-1.75,2.3,0),(-1.75,2.3,.85),pot,48)
import random; random.seed(3)
for i in range(34):
    a=random.uniform(0,6.28); t=random.uniform(.2,1.0); l=random.uniform(.9,1.7)
    b0=Vector((-1.75,2.3,.8)); d=Vector((math.cos(a)*t,math.sin(a)*t,1.1)).normalized()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=b0+d*l*.75); o=bpy.context.object; o.scale=(.13,.03,l*.45); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); add(o,leaf)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(x for x in nt.nodes if x.type=='BACKGROUND')
hd=[f for f in glob.glob(os.path.dirname(bpy.__file__)+"/**/studiolights/world/*.exr",recursive=True) if 'interior' in f]
if hd:
    e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(hd[0]); nt.links.new(e.outputs[0],bg.inputs[0])
bg.inputs[1].default_value=.55
def area(loc,tgt,size,pw,col):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=pw; l.color=col; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-4.5,-3.5,5),(0,0,1.2),1.6,520,(1,.92,.82)); area((4,-5,3),(0,0,1.2),4,90,(.85,.92,1))
cam=bpy.data.cameras.new('c'); cam.lens=78; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(.55,-8.0,2.05); tg=Vector((.03,0,1.2)); co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
cam.dof.use_dof=True; cam.dof.focus_distance=(Vector((0,-.3,1.2))-co.location).length; cam.dof.aperture_fstop=.35
import time
for lab in labels:
    obs=number(lab); sc.render.filepath=f"{out}/{lab}.png"; t=time.time(); bpy.ops.render.render(write_still=True); print(lab,round(time.time()-t,1),flush=True)
    for o in obs: bpy.data.objects.remove(o)

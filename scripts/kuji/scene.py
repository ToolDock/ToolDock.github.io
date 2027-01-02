import bpy,sys,math,random
from mathutils import Vector
which,out,W,H,SP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;C.samples=SP;C.use_denoising=True;C.device='CPU';C.max_bounces=14;C.transmission_bounces=10;C.transparent_max_bounces=12;C.caustics_refractive=False;C.caustics_reflective=False
S.render.resolution_x=W;S.render.resolution_y=H;S.render.filepath=out;S.render.image_settings.file_format='PNG';S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.render.threads_mode='FIXED';S.render.threads=4
random.seed(3)
def mat(n,col=(.8,.8,.8),rough=.5,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,b
def bump(m,b,scale,st,detail=8,typ='NOISE'):
    t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=.0006;c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
def tex(m,b,f):
    t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f);t.links.new(i.outputs[0],b.inputs['Base Color'])
AKA=(.62,.022,.014)
def area(loc,to,size,e,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=col
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def cam(loc,to,lens,fs=None,fd=None):
    c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.camera=o
    if fs:c.dof.use_dof=True;c.dof.aperture_fstop=fs;c.dof.focus_distance=fd or (Vector(to)-Vector(loc)).length
def box(n,loc,dim,m,bev=.0015,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.name=n;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
    if bev:
        d=o.modifiers.new('b','BEVEL');d.width=bev;d.segments=3
    return o
def sheet(w,h,m,bend=0,loc=(0,0,0),rot=(0,0,0),wob=.0006,n=40,fold=None):
    """紙。fold=(角度) なら真ん中で折る。右半分が動く"""
    V=[];Fc=[];U=[]
    for j in range(n+1):
        for i in range(n+1):
            u,v=i/n,j/n;x=(u-.5)*w;y=(v-.5)*h;q=min(1,abs(u-.5)*9);z=wob*q*math.sin(u*7+v*3)*math.cos(v*6)+(.0035*abs(u-.5)*2 if fold is not None and u<.5 else 0)
            if fold is not None:
                r=.004;a=fold
                if x>0: x,z=x*math.cos(a),z+x*math.sin(a)
                pass
            V.append((x,y,z));U.append((u,v))
    for j in range(n):
        for i in range(n):
            a=j*(n+1)+i;Fc.append((a,a+1,a+n+2,a+n+1))
    me=bpy.data.meshes.new('s');me.from_pydata(V,[],Fc);l=me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth=True
        for k in p.loop_indices:l.data[k].uv=U[me.loops[k].vertex_index]
    o=bpy.data.objects.new('s',me);S.collection.objects.link(o);o.data.materials.append(m);o.location=loc;o.rotation_euler=rot;o.data.materials.append(bpy.data.materials.get('ura') or paper('ura',None,(.93,.92,.885)));d=o.modifiers.new('t','SOLIDIFY');d.thickness=.00022;d.material_offset=1;d.material_offset_rim=1;return o
W0=bpy.data.worlds.new('w');S.world=W0;W0.use_nodes=True
def world(c,s):W0.node_tree.nodes['Background'].inputs[0].default_value=(*c,1);W0.node_tree.nodes['Background'].inputs[1].default_value=s
def paper(n,f=None,col=(.9,.885,.85)):
    m,b=mat(n,col,.85,Subsurface_Weight=.08,Subsurface_Scale=.002);bump(m,b,900,.35)
    if f:tex(m,b,f)
    return m
def cloth(col):
    m,b=mat('cloth',col,.9,Sheen_Weight=.5);t=m.node_tree;w=t.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=420;w2=t.nodes.new('ShaderNodeTexWave');w2.inputs['Scale'].default_value=420;w2.bands_direction='Y';a=t.nodes.new('ShaderNodeMath');t.links.new(w.outputs[1],a.inputs[0]);t.links.new(w2.outputs[1],a.inputs[1]);c=t.nodes.new('ShaderNodeTexCoord');t.links.new(c.outputs['Object'],w.inputs[0]);t.links.new(c.outputs['Object'],w2.inputs[0]);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.5;u.inputs['Distance'].default_value=.0005;t.links.new(a.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);return m
if which in('box','fly','hole','wide'):
    world((.01,.015,.04),.6);
    wh,_=mat('dai',(.86,.86,.88),.45,Emission_Strength=.34,Emission_Color=(.93,.95,1,1));V=[];Fc=[];N=24
    for z,rx,ry in((0,.50,.40),(-.95,.36,.28)):
        for i in range(N):
            a=(i+.5)/N*2*math.pi;k=1 if i%2 else .94;V.append((rx*k*math.cos(a),ry*k*math.sin(a),z))
    Fc=[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]+[tuple(range(N))]
    me=bpy.data.meshes.new('dai');me.from_pydata(V,[],Fc);o=bpy.data.objects.new('dai',me);S.collection.objects.link(o);o.data.materials.append(wh);d=o.modifiers.new('b','BEVEL');d.width=.004;d.segments=2
    rd,rb=mat('aka',AKA,.95);bump(rd,rb,700,.6);box('yuka',(0,2,-.97),(14,12,.04),rd,0)
    wl,_=mat('kabe',(.30,.25,.19),.9);box('kabe',(0,5.2,1.2),(14,.1,4.6),wl,0)
    for x in(-2.0,1.9):box('tsukue',(x,3.0,-.62),(1.7,.6,.7),wh,.01)
    ac,b=mat('acr',(.95,.98,1),.17,Transmission_Weight=1,IOR=1.35);edge,_=mat('edge',(.85,.93,1),.15,Transmission_Weight=.6,IOR=1.45)
    s,h,t=.36,.34,.006
    for x in(-1,1):box('w',(x*s/2,0,h/2+.004),(t,s,h),ac,.001).visible_shadow=False
    for y in(-1,1):box('w',(0,y*s/2,h/2+.004),(s,t,h),ac,.001).visible_shadow=False
    base,_=mat('base',(.9,.9,.92),.3);box('b',(0,0,.006),(s+.03,s+.03,.012),base,.003)
    lid,_=mat('lid',(.95,.98,1),.2,Transmission_Weight=.84,IOR=1.3);top=box('top',(0,0,h+.008),(s+.006,s+.006,.008),lid,.0012);top.visible_shadow=False;bpy.ops.mesh.primitive_cylinder_add(radius=.085,depth=.1,location=(0,0,h+.008),vertices=96);cy=bpy.context.object;cy.hide_render=True;q=top.modifiers.new('h','BOOLEAN');q.object=cy;q.operation='DIFFERENCE'
    # 切り口は光を集めて明るく見える
    bpy.ops.mesh.primitive_cylinder_add(radius=.0856,depth=.0078,location=(0,0,h+.008),vertices=128,end_fill_type='NOTHING');ring=bpy.context.object;ring.data.materials.append(mat('cut',(.9,.95,1),.5,Emission_Strength=.35,Emission_Color=(.75,.87,1,1))[0]);d=ring.modifiers.new('t','SOLIDIFY');d.thickness=.0012;ring.visible_shadow=False
    pe=paper('env')
    for i,(x,y,z,r,a) in enumerate([(-.06,-.03,.03,.35,.12),(.07,-.06,.034,-.5,.1),(-.02,.06,.045,1.2,.2),(.05,.05,.06,-.15,.35)]):box('e',(x,y,z),(.1,.19,.0025),pe,.0008,(a,.1*(-1)**i,r))
    # 奥のスクリーンと、会場の明かり
    m,_=mat('led',(0,0,0),1,Emission_Strength=1.5);m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.62,.74,1,1);box('p',(0,5.0,1.75),(3.0,.02,2.3),m,0)
    area((0,1.5,3.2),(0,1.5,-1),3.5,150,(1,.95,.9))
    area((-.9,-1.1,1.6),(0,0,.2),.5,42,(1,.95,.88));area((1.1,.3,1.0),(0,0,.2),.4,26,(.75,.85,1));area((0,.9,.7),(0,0,.2),.6,18,(.5,.65,1))
    if which=='box':cam((.34,-1.5,.72),(0,0,.17),62,2.2)

if which in('fly','hole','wide'):
    # 箱に近づき、上の穴からのぞき込む。最後の位置（q=1）は p_kuji.py の HOLE と合わせてある
    A0,T0,A1,T1=Vector((.34,-1.5,.72)),Vector((0,0,.17)),Vector((0,-.145,.885)),Vector((0,-.008,.348))
    fl,fb=mat('floor',(.9,.9,.92),.8);box('f',(0,0,.0125),(.352,.352,.001),fl,0)
    def dim(q):
        # のぞき込むほど、底の色と明るさを落として封筒を見やすくする
        fb.inputs['Base Color'].default_value=(*[a+(b-a)*min(1,q*1.5) for a,b in zip((.9,.9,.92),(.10,.11,.135))],1);S.view_settings.exposure=-.3-.95*q
    dim(1)
    if which=='hole':
        for o in list(S.objects):
            if o.name.startswith('e.') or o.name=='e':bpy.data.objects.remove(o)
        cam(A1,T1,48);S.camera.data.shift_y=-.10
    elif which=='wide':
        # ページの上に置く横長の写真（タブレット・パソコン用）
        dim(.15);cam((.2,-1.95,.86),(0,0,.045),47,4.5)
    else:
        N=12
        for k in range(N):
            if len(sys.argv)>6 and str(k) not in sys.argv[6].split(','):continue
            q=(k+1)/N;q=q*q*(3-2*q);P=A0.lerp(A1,q)+Vector((0,0,.42*math.sin(q*math.pi)));cam(P,T0.lerp(T1,min(1,q*1.25)),62+(48-62)*q,2.2+6*q);S.camera.data.shift_y=-.10*q
            dim(q);S.render.filepath=f"{out}{k:02d}.png";bpy.ops.render.render(write_still=True)
        sys.exit()

def cam2():cam((.0,-.20,.64),(0,.004,0),35,9)
def light2():
    world((.02,.025,.05),.5);area((-.45,.5,.75),(0,0,0),.28,9,(1,.95,.88));area((.6,-.2,.5),(0,0,0),.5,3.2,(.7,.82,1))
import os
AB=os.path.abspath('t_win.png')
if which.startswith('seq'):
    # 1回の起動で開く途中を全部撮る
    cl=cloth(AKA);box('t',(0,0,-.03),(3,3,.06),cl,0);light2();cam2()
    kind=which[3:];pm=paper('p',AB) if kind=='w' else paper('p',None,(.93,.92,.885))
    A=[176,170,160,147,132,116,100,84,68,52,38,26,16,9]
    for k,a in enumerate(A):
        if len(sys.argv)>6 and str(k) not in sys.argv[6].split(','):continue
        if kind=='l' and a>=100 and False: continue
        t=1-a/180;ob=sheet(.28,.17,pm,0,(.07*(1-t)*1.0,0,.002),(0,0,.03),.0005,60,math.radians(a))
        S.render.filepath=f"{out}{k:02d}.png";bpy.ops.render.render(write_still=True);bpy.data.objects.remove(ob)
    sys.exit()
if which=='take':
    cl=cloth(AKA);box('t',(0,0,-.03),(3,3,.06),cl,0);light2();cam2();pe=paper('env');pp=paper('pp',None,(.95,.94,.91))
    w,h=.156,.19
    box('bk',(0,-.01,.0006),(w,h,.0006),pe,.0002);box('fr',(0,-.01,.0044),(w,h,.0006),pe,.0002)
    for x in(-1,1):box('sd',(x*(w/2-.0004),-.01,.0025),(.0008,h,.0042),pe,0)
    box('bt',(0,-.01-h/2+.0004,.0025),(w,.0008,.0042),pe,0)
    for k,(fl,sl) in enumerate([(0,0),(60,0),(125,0),(178,0),(178,.05),(178,.11),(178,.15)]):
        y0=-.01+h/2;L=.052;a=math.radians(fl);V=[(-w/2,y0,.005),(w/2,y0,.005),(w/2-.02,y0-L*math.cos(a),.0052+L*math.sin(a)),(-w/2+.02,y0-L*math.cos(a),.0052+L*math.sin(a))]
        if fl>170:V=[(x,y,max(z*0+.0012,.0012)) for x,y,z in V]
        me=bpy.data.meshes.new('f');me.from_pydata(V,[],[(0,1,2,3)]);f=bpy.data.objects.new('f',me);S.collection.objects.link(f);f.data.materials.append(pe);d=f.modifiers.new('t','SOLIDIFY');d.thickness=.0005
        q=box('p',(0,-.012+sl,.0026),(.14,.17,.0014),pp,.0004)
        S.render.filepath=f"{out}{k:02d}.png";bpy.ops.render.render(write_still=True);bpy.data.objects.remove(f);bpy.data.objects.remove(q)
    sys.exit()
if which=='inside':
    # 箱の中を真上から見たところ。底は濃い紺の布、まわりは明るい半透明の壁
    world((.05,.07,.13),.6);cl=cloth((.014,.035,.14));box('f',(0,0,-.01),(.40,.80,.02),cl,0);ac,b=mat('ac',(.78,.87,1),.3);b.inputs['Emission Color'].default_value=(.35,.5,1,1);b.inputs['Emission Strength'].default_value=.22
    for x in(-1,1):box('w',(x*.205,0,.13),(.012,.82,.26),ac,.002);box('w',(0,x*.36,.13),(.42,.012,.26),ac,.002)
    area((-.25,.4,1.1),(0,0,0),.35,15,(1,.96,.9));area((.4,-.3,.9),(0,0,0),.5,5,(.7,.82,1));cam((0,-.02,1.0),(0,0,0),45)
if which=='spr':
    world((.25,.3,.42),.7);S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA'
    bpy.ops.mesh.primitive_plane_add(size=2);bpy.context.object.is_shadow_catcher=True
    pe=paper('env');box('e',(0,0,.003),(.156,.19,.003),pe,.001)
    me=bpy.data.meshes.new('f');me.from_pydata([(-.0775,.0945,0),(.0775,.0945,0),(.058,.047,.0009),(-.058,.047,.0009)],[],[(0,1,2,3)]);f=bpy.data.objects.new('f',me);S.collection.objects.link(f);f.data.materials.append(pe);f.location=(0,0,.0047);d=f.modifiers.new('t','SOLIDIFY');d.thickness=.0006
    area((-.3,.4,.9),(0,0,0),.4,11,(1,.96,.9));area((.5,-.3,.7),(0,0,0),.5,5,(.75,.85,1));cam((0,-.02,1.0),(0,0,0),95)
if which in('env','half','win','lose'):
    world((.02,.025,.05),.5);cl=cloth(AKA);box('t',(0,0,-.03),(3,3,.06),cl,0)
    area((-.45,.5,.75),(0,0,0),.28,9,(1,.95,.88));area((.6,-.2,.5),(0,0,0),.5,3.2,(.7,.82,1))
    if which=='env':
        pe=paper('env');o=box('e',(0,0,.0016),(.12,.21,.0026),pe,.0009,(0,0,.12))
        fl=paper('fl',None,(.84,.825,.785))
        me=bpy.data.meshes.new('f');me.from_pydata([(-.0598,.105,0),(.0598,.105,0),(.046,.058,.0007),(-.046,.058,.0007)],[],[(0,1,2,3)]);f=bpy.data.objects.new('f',me);S.collection.objects.link(f);f.data.materials.append(pe);f.location=(0,0,.0036);f.rotation_euler=(0,0,.12);d=f.modifiers.new('t','SOLIDIFY');d.thickness=.0005;d=f.modifiers.new('b','BEVEL');d.width=.0004
        cam((.02,-.3,.44),(0,-.005,0),55,5.6)
    else:
        pw=paper('p','//' and bpy.path.abspath('/')+'' if False else __import__('os').path.abspath('t_win.png')) if which!='lose' else paper('p',None,(.93,.92,.885))
        a={'half':math.radians(72),'win':math.radians(13),'lose':math.radians(13)}[which]
        sheet(.296,.21,pw,0,(0,0,.002),(0,0,.1),.0007,60,a)
        cam((.01,-.2,.47) if which!='half' else (-.2,-.3,.38),(.01,-.004,.01) if which!='half' else (-.03,0,.03),(44 if which!='half' else 40),8)
if which=='photo':
    world((.012,.02,.05),.7)
    g,b=mat('dirt',(.30,.135,.06),.95);t=g.node_tree;bump(g,b,260,1,14);[setattr(n.inputs['Distance'],'default_value',.012) for n in t.nodes if n.type=='BUMP']
    bpy.ops.mesh.primitive_plane_add(size=30);gp=bpy.context.object;gp.data.materials.append(g)
    lt,_=mat('ball',(.86,.84,.79),.42,Coat_Weight=.15);bump(lt,_,500,.3)
    r=.0365;bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=128,ring_count=64,location=(0,0,r-.002));B=bpy.context.object;bpy.ops.object.shade_smooth();B.data.materials.append(lt)
    red,_=mat('red',(.55,.01,.015),.5);N=108;pts=[]
    def sm(q):
        a=.44;t=q*2*math.pi;x=math.cos(t)*(1-a)+a*math.cos(3*t);y=math.sin(t)*(1-a)-a*math.sin(3*t);z=2*math.sqrt(a*(1-a))*math.sin(2*t);return Vector((x,y,z)).normalized()
    E=bpy.data.objects.new('E',None);S.collection.objects.link(E);E.location=B.location;E.rotation_euler=(.5,.35,.9)
    def tube(ps,rad,m):
        c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=rad;c.bevel_resolution=3;sp=c.splines.new('POLY');sp.points.add(len(ps)-1)
        for p,q in zip(sp.points,ps):p.co=(*q,1)
        o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.data.materials.append(m);o.parent=E
    dk,_=mat('dk',(.45,.42,.37),.7)
    tube([sm(i/400)*r*1.0005 for i in range(401)],.00028,dk)
    for i in range(N):
        p=sm(i/N);f=(sm(i/N+.002)-sm(i/N-.002)).normalized();s=p.cross(f).normalized()
        for k in(-1,1):tube([(p*r*1.002),((p*r+s*k*.0022-f*.0006).normalized()*r*1.012),((p*r+s*k*.0046-f*.0019).normalized()*r*1.001)],.00042,red)
    m,_=mat('l',(0,0,0),1,Emission_Strength=26);m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.97,.9,1);V=[];Fc=[]
    for i in range(3):
        for j in range(9):
            for cx in(-5.2,-1.6,2.1,5.6):
                k=len(V);V+=[(cx+(j-4)*.19+a*.045,13,2.6+i*.19+b*.045) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];Fc.append((k,k+1,k+2,k+3))
    me=bpy.data.meshes.new('l');me.from_pydata(V,[],Fc);o=bpy.data.objects.new('l',me);S.collection.objects.link(o);o.data.materials.append(m)
    st,_=mat('stand',(.02,.03,.07),.9);box('s',(0,13.6,.75),(30,.4,1.5),st,0)
    cols=[(.9,.9,.9),(.8,.62,.1),(.7,.02,.04),(.02,.16,.6)]
    from mathutils import Euler
    for c4 in range(4):
        V=[];Fc=[]
        for _ in range(230):
            y=random.uniform(.25,9);z=random.uniform(.008,.013);R=Euler([random.uniform(0,6) for _ in range(3)]).to_matrix();P=Vector((random.uniform(-.28-y*.45,.28+y*.45),y,random.uniform(.02,.2+y*.42)));k=len(V)
            V+=[P+R@Vector((a*z,b*z*.6,0)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];Fc.append((k,k+1,k+2,k+3))
        me=bpy.data.meshes.new('k');me.from_pydata(V,[],Fc);o=bpy.data.objects.new('k',me);S.collection.objects.link(o);o.data.materials.append(mat('k%d'%c4,cols[c4],.35)[0])
    area((-.5,-.3,.6),(0,0,.03),.2,6,(1,.96,.88));area((.5,.5,.35),(0,0,.03),.2,7,(.7,.85,1))
    cam((-.07,-.245,.03),(-.052,0,.047),38,5.6,.255)
bpy.ops.render.render(write_still=True)

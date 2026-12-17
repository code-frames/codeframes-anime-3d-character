"""Code Frames sunset lighting for Blender 5.3. All effects live in the saved scene."""
import bpy
from mathutils import Vector

def put(tree, socket, value):
    if hasattr(value,'node'):
        tree.links.new(value,socket)
    else:
        socket.default_value=value

def node(tree,kind,label,x,y):
    n=tree.nodes.new(kind)
    n.label=label
    n.location=x,y
    return n

def style(material,side):
    name=material.name.lower()
    hair='hair' in name
    skin='skin' in name
    eye='eye' in name or 'iris' in name
    detail=eye or any(k in name for k in ('brow','facemouth','lash','highlight'))
    if not material.use_nodes:return 'unsupported'
    t=material.node_tree
    if not t:return 'unsupported'
    output=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
    if not output:return 'unsupported'
    # Retain imported UVs and transparency. Support unlit exports, Principled
    # and the color texture of VRM Add-on MToon groups.
    surface=output.inputs['Surface']
    if not surface.is_linked:return 'unsupported'
    nodes=[surface.links[0].from_node]
    for n in nodes:
        for sock in n.inputs:
            for link in sock.links:
                if link.from_node not in nodes:nodes.append(link.from_node)
    emit=next((n for n in nodes if n.type=='EMISSION'),None)
    bsdf=next((n for n in nodes if n.type=='BSDF_PRINCIPLED'),None)
    alpha=None
    if emit:
        base=emit.inputs['Color']
    elif bsdf:
        base=bsdf.inputs['Base Color']
        a=bsdf.inputs['Alpha']
        alpha=a.links[0].from_socket if a.is_linked else a.default_value
    else:
        textures=[n for n in nodes if n.type=='TEX_IMAGE' and n.image]
        if not textures:return 'unsupported'
        texture=next((n for n in textures if 'basecolor' in n.name.lower().replace(' ','') or 'base color' in n.label.lower()),None)
        if not texture:
            texture=next((n for n in textures if n.name.endswith('BaseColorTexture.Image') or 'base_color_texture' in n.name.lower()),None)
        if not texture and len(textures)>1:return 'ambiguous textures'
        texture=texture or textures[0]
        alpha=texture.outputs['Alpha']
    if emit or bsdf:
        source=base.links[0].from_socket if base.is_linked else tuple(base.default_value)
    else:source=texture.outputs['Color']
    if not emit:
        emit=node(t,'ShaderNodeEmission','Cel surface',1700,450)
        if hasattr(alpha,'node') or alpha<1:
            transparent=node(t,'ShaderNodeBsdfTransparent','Cutout',1710,720)
            mix=node(t,'ShaderNodeMixShader','Original opacity',1920,560)
            for i,value in enumerate([alpha,transparent.outputs[0],emit.outputs[0]]):put(t,mix.inputs[i],value)
            put(t,surface,mix.outputs[0])
        else:put(t,surface,emit.outputs[0])
    def math(op,a,b,x,y,label):
        n=node(t,'ShaderNodeMath',label,x,y)
        n.operation=op
        put(t,n.inputs[0],a);put(t,n.inputs[1],b)
        return n.outputs[0]
    def color(op,k,a,b,x,y,label):
        n=node(t,'ShaderNodeMixRGB',label,x,y)
        n.blend_type=op
        for i,v in enumerate([k,a,b]):put(t,n.inputs[i],v)
        return n.outputs[0]
    if detail:
        gain=1.85 if 'highlight' in name else 1.15 if 'iris' in name else .91
        result=color('MULTIPLY',1,source,(gain,gain*.94,gain*.91,1),920,860,'Preserve eye detail')
    else:
        geom=node(t,'ShaderNodeNewGeometry','Animated normals',-1150,1480)
        sun=node(t,'ShaderNodeVectorMath','Low amber sun',-940,1480)
        sun.operation='DOT_PRODUCT'
        put(t,sun.inputs[0],geom.outputs['Normal'])
        sun.inputs[1].default_value=Vector((side,.23,.38)).normalized()
        facing=sun.outputs['Value']
        if skin and 'face' in name:
            # Keep the light boundary stable across nose and lip topology.
            # Generated coordinates follow the original face through deformation.
            uv=node(t,'ShaderNodeTexCoord','Rest face',-1560,2120)
            xyz=node(t,'ShaderNodeSeparateXYZ','Across the cheeks',-1350,2120)
            put(t,xyz.inputs[0],uv.outputs['Generated'])
            plane=math('SUBTRACT',xyz.outputs[0],.5,-1130,2120,'Centre')
            plane=math('MULTIPLY',plane,side*2,-930,2120,'Cheek gradient')
            plane=math('SUBTRACT',plane,.18,-730,2120,'Terminator')
            turn=math('MULTIPLY',facing,.20,-735,1780,'Turn response')
            facing=math('ADD',plane,turn,-520,1870,'Face light')
        ao=node(t,'ShaderNodeAmbientOcclusion','Fringe and collar shadows',-945,1080)
        ao.inputs['Distance'].default_value=.034 if skin else .055
        ao.samples=6
        contact=math('SUBTRACT',1,ao.outputs['AO'],-705,1030,'Contact shade')
        field=math('SUBTRACT',facing,math('MULTIPLY',contact,.45,-515,1030,'Occlusion'),-300,1420,'Key minus shadow')
        half=math('GREATER_THAN',field,.025,-85,1600,'Turning band')
        lit=math('GREATER_THAN',field,.18,-85,1390,'Sunlit plane')
        shadow=(.63,.50,.56,1) if skin else (.69,.62,.78,1) if not hair else (.77,.64,.77,1)
        light=(.97,.79,.62,1) if skin else (1.12,.92,.68,1) if not hair else (1.42,1.05,.82,1)
        middle=tuple(a+.27*(b-a) for a,b in zip(shadow,light))
        ramp=color('MIX',half,shadow,middle,130,1610,'Sky fill')
        ramp=color('MIX',lit,ramp,light,325,1590,'Three tone palette')
        base=color('MULTIPLY',1,source,ramp,540,1590,'Preserve albedo')
        base=color('MULTIPLY',contact,base,(.68,.60,.78,1),750,1590,'Cast shade')
        edge=node(t,'ShaderNodeLayerWeight','Silhouette',135,1000)
        rim=math('GREATER_THAN',edge.outputs['Facing'],.75,330,1000,'Thin contour')
        rim=math('MULTIPLY',rim,lit,540,1010,'Sun side only')
        rim=math('MULTIPLY',rim,.44 if hair else .28,755,1010,'Edge intensity')
        result=color('ADD',rim,base,(1,.58,.24,1),990,1400,'Golden edge')
    put(t,emit.inputs['Color'],result)
    return 'detail' if detail else 'hair' if hair else 'skin' if skin else 'fabric'

def bloom(scene,strength):
    # Display-space screen blend, two Gaussian scales, warm per-channel threshold.
    t=bpy.data.node_groups.new('Code Frames | Sunset bloom','CompositorNodeTree')
    scene.compositing_node_group=t
    scene.render.use_compositing=True
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    raw=node(t,'CompositorNodeRLayers','Portrait',-1050,350)
    def vec(op,a,b,x,y,label):
        n=node(t,'ShaderNodeVectorMath',label,x,y);n.operation=op
        put(t,n.inputs[0],a);put(t,n.inputs[1],b)
        return n.outputs[0]
    def gamma(img,v,x):
        n=node(t,'ShaderNodeGamma','Display transfer',x,320)
        put(t,n.inputs[0],img);put(t,n.inputs[1],v)
        return n.outputs[0]
    unit=(1,1,1)
    base=gamma(raw.outputs[0],1/2.2,-810)
    bright=vec('SUBTRACT',base,(72/255,81/255,87/255),-580,50,'Warm threshold')
    bright=vec('MAXIMUM',bright,(0,0,0),-380,50,'Keep highlights')
    parts=[]
    for y,size,gain in [(75,29,.37),(-235,126,.44)]:
        n=node(t,'CompositorNodeBlur','Near glow' if y>0 else 'Wide bloom',-155,y)
        put(t,n.inputs[0],bright)
        n.inputs['Size'].default_value=(size*scene.render.resolution_x/1920,)*2
        parts.append(vec('MULTIPLY',n.outputs[0],(gain*strength*255/185,)*3,45,y,'Bloom intensity'))
    glow=vec('ADD',*parts,260,20,'Two scales')
    inv=vec('SUBTRACT',unit,base,250,360,'Highlight protection')
    light=vec('MULTIPLY',glow,inv,480,75,'Screen')
    result=gamma(vec('ADD',base,light,710,310,'Bloomed portrait'),2.2,920)
    # The compositor uses premultiplied linear colour. Give the emitted halo
    # its own coverage so transparent PNGs retain the bloom between layers.
    parts=node(t,'ShaderNodeSeparateXYZ','Glow channels',900,-160)
    put(t,parts.inputs[0],glow)
    def scalar(op,a,b,x,y):
        n=node(t,'ShaderNodeMath','Halo coverage',x,y)
        n.operation=op
        put(t,n.inputs[0],a);put(t,n.inputs[1],b)
        return n.outputs[0]
    peak=scalar('MAXIMUM',parts.outputs[0],parts.outputs[1],1100,-170)
    peak=scalar('MAXIMUM',peak,parts.outputs[2],1290,-185)
    coverage=scalar('POWER',peak,1.85,1480,-185)
    coverage=scalar('MAXIMUM',coverage,raw.outputs['Alpha'],1680,-185)
    alpha=node(t,'CompositorNodeSetAlpha','Portrait and glow',1880,310)
    alpha.inputs['Type'].default_value='Replace Alpha'
    put(t,alpha.inputs[0],result);put(t,alpha.inputs[1],coverage)
    out=node(t,'NodeGroupOutput','Final',2100,310)
    put(t,out.inputs[0],alpha.outputs[0])

def apply(scene,side,strength):
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.view_settings.exposure=0
    scene.view_settings.gamma=1
    report={}
    for obj in scene.objects:
        if obj.type=='LIGHT':obj.hide_render=True
        if obj.type!='MESH':continue
        for mat in obj.data.materials:
            if mat and mat.name not in report:report[mat.name]=style(mat,side)
    bloom(scene,strength)
    print('SUNSET',report,flush=True)
    if not any(x in ('hair','skin','fabric') for x in report.values()):
        raise RuntimeError('No compatible surface. Inspect imported VRM materials.')
    return report


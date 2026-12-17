"""Blender background runner for a neutral VRoid character. See SKILL.md."""
import argparse, math, sys, json
from pathlib import Path
import bpy
from mathutils import Vector, Quaternion

# gaze x/y, head yaw/pitch/roll in degrees, face key weights
poses = {
 'listening': (3,0,3,0,7,{'EYE_Fun':.15}),
 'joy': (2,2,0,-4,-5,{'ALL_Joy':.52,'MTH_Fun':.4}),
 'laughter': (0,0,3,-8,5,{'EYE_Joy':1,'MTH_Joy':.8,'MTH_A':.28}),
 'surprise': (0,2,0,-6,0,{'ALL_Surprised':.88}),
 'fear': (-5,1,-8,6,5,{'BRW_Sorrow':.85,'EYE_Spread':.42,'MTH_A':.20}),
 'sadness': (0,-6,-4,12,-5,{'ALL_Sorrow':.86}),
 'anger': (0,2,0,5,0,{'ALL_Angry':.85}),
 'pout': (6,0,18,1,3,{'BRW_Angry':.35,'MTH_Angry':.75}),
 'shyness': (-6,-4,-10,8,-6,{'MTH_Fun':.52,'EYE_Fun':.24}),
 'thinking': (5,3,4,-5,8,{'BRW_Sorrow':.28,'MTH_Small':.2}),
 'relief': (0,-2,0,7,2,{'EYE_Close':.82,'MTH_Fun':.48})
}
p=argparse.ArgumentParser()
p.add_argument('--vrm',type=Path)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--pose',choices=[*poses,'all'],default='shyness')
p.add_argument('--inspect',action='store_true')
p.add_argument('--angles',action='store_true')
p.add_argument('--preview',action='store_true')
p.add_argument('--save',action='store_true')
p.add_argument('--lead',type=int,default=4,choices=range(13))
p.add_argument('--style',choices=['sunset','neutral'],default='sunset')
p.add_argument('--sun',choices=['left','right'],default='right')
p.add_argument('--bloom',type=float,default=1.0)
p.add_argument('--compare',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if args.compare and args.style=='neutral':p.error('--compare requires the sunset style')
if not args.inspect and not any((args.preview,args.angles,args.compare,args.save)):args.preview=True
if args.vrm:
 if not args.vrm.is_file():p.error('Missing VRM file')
 if 'vrm' not in dir(bpy.ops.import_scene):p.error('Enable the VRM Add-on for Blender and save preferences first')
 if bpy.data.filepath:p.error('Start a new session without a .blend when using --vrm')
 bpy.ops.object.select_all(action='SELECT')
 bpy.ops.object.delete()
 if 'FINISHED' not in bpy.ops.import_scene.vrm(filepath=str(args.vrm.resolve())):p.error('Import failed')
s=bpy.context.scene
rigs=[o for o in s.objects if o.type=='ARMATURE']
faces=[o for o in s.objects if o.type=='MESH' and o.data.shape_keys]
print('Blender',bpy.app.version_string,'Rig count',len(rigs))
for ob in faces: print(ob.name,list(ob.data.shape_keys.key_blocks.keys()))
if len(rigs)!=1:p.error('Use a scene with exactly one VRoid rig')
rig=rigs[0]
bones=rig.pose.bones
print('Face bones',[b.name for b in bones if 'Eye' in b.name or 'Head' in b.name])
if args.inspect:sys.exit(0)
if 'J_Bip_C_Head' not in bones or not faces:p.error('Expected VRoid head and face controls. Check --inspect.')
out=args.out.resolve()
out.mkdir(parents=True,exist_ok=False)
keys=max(faces,key=lambda o:sum(k.name.startswith('Fcl_') for k in o.data.shape_keys.key_blocks)).data.shape_keys.key_blocks
head=bones['J_Bip_C_Head']
eyes=[bones.get('J_Adj_'+side+'_FaceEye') for side in 'LR']
if not all(eyes):print('WARNING: eye bones missing; gaze will be static')
s.render.engine='CYCLES'
s.cycles.samples=5
s.render.resolution_x,s.render.resolution_y=1280,720
s.render.resolution_percentage=100
s.render.fps=24
s.render.fps_base=1
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.world=bpy.data.worlds.new('Studio')
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.85,.82,.82,1)
cam=bpy.data.objects.new('Portrait',bpy.data.cameras.new('Portrait'))
s.collection.objects.link(cam)
s.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=.9
target=rig.matrix_world@head.head+Vector((0,0,.02))
def camera(angle):
 a=math.radians(angle)
 cam.location=target+Vector((3*math.sin(a),-3*math.cos(a),0))
 cam.rotation_euler=(math.pi/2,0,a)
def render(name):
 s.render.filepath=str(out/(name+'.png'))
 bpy.ops.render.render(write_still=True)
for side in 'LR':
 arm=bones.get('J_Bip_'+side+'_UpperArm')
 elbow=bones.get('J_Bip_'+side+'_LowerArm')
 if arm and elbow:
  delta=rig.matrix_world.to_3x3()@(elbow.head-arm.head)
  goal=Vector((.15 if delta.x>0 else -.15,0,-1))
  axis=(rig.matrix_world@arm.bone.matrix_local).to_quaternion()
  arm.rotation_mode='QUATERNION'
  arm.rotation_quaternion=axis.inverted()@delta.rotation_difference(goal)@axis
bpy.context.view_layer.update()
camera(0)
if args.compare:render('before')
materials={}
if args.style=='sunset':
 if bpy.app.version[:2]<(5,3):p.error('Use Blender 5.3 or later for the sunset compositor')
 if not 0<=args.bloom<=2:p.error('Bloom must be between zero and two')
 import runpy
 materials=runpy.run_path(str(Path(__file__).with_name('sunset.py')))['apply'](s,1 if args.sun=='right' else -1,args.bloom)
 if args.compare:render('after')
if args.angles:
 for a in (0,43,90):
  camera(a)
  render('angle-'+str(a))
 camera(0)
def turn(b,x,y,z,f):
 if b is None:return
 basis=(rig.matrix_world@b.bone.matrix_local).to_quaternion()
 rot=Quaternion((0,0,1),math.radians(x))@Quaternion((1,0,0),math.radians(y))@Quaternion((0,1,0),math.radians(z))
 b.rotation_mode='QUATERNION'
 b.rotation_quaternion=basis.inverted()@rot@basis
 b.keyframe_insert('rotation_quaternion',frame=f)
def ease(v):
 t=min(1,max(0,v))
 return t*t*(3-2*t)
names=list(poses) if args.pose=='all' else [args.pose]
controls={a:keys.get('Fcl_'+a) for a in {a for pose in poses.values() for a in pose[-1]}}
missing=[name for name,v in controls.items() if v is None]
print('Missing optional keys',missing)
if len(missing)==len(controls):p.error('No compatible controls')
s.frame_start=1
s.frame_end=96*len(names)
for i,name in enumerate(names):
 gx,gy,yaw,pitch,roll,weights=poses[name]
 for k in range(96):
  f=96*i+k+1
  release=1-ease((k-75)/20)
  gaze=ease((k-17)/6)*release
  amount=ease((k-17-args.lead)/12)*release
  for eye in eyes:turn(eye,gx*gaze,-gy*gaze,0,f)
  turn(head,yaw*amount,pitch*amount,roll*amount,f)
  for key,control in controls.items():
   if control is None:continue
   offset=27 if key.startswith('MTH') else 23
   control.value=weights.get(key,0)*ease((k-offset)/11)*release
   control.keyframe_insert('value',frame=f)
 if args.preview:
  s.frame_set(96*i+48)
  render(name)
s.frame_set(1)
if args.save:bpy.ops.wm.save_as_mainfile(filepath=str(out/'performance.blend'))
(out/'manifest.json').write_text(json.dumps(dict(expressions=names,fps=24,frames=s.frame_end,missing=missing,style=args.style,materials=materials,bloom=args.bloom,sun=args.sun),indent=2))




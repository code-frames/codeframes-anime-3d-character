# Make your 3D anime character act

The free Claude Code skill accompanying Code Frames’ *Blame the Sunset*. Bring a VRoid character and try eleven expressions. The default sunset pass adds three-tone cel shading, local shadows, warm rim highlights and two scales of bloom. It builds a transparent, animated portrait scene in Blender 5.3. The animated face, head turn and gaze are editable.

## Install

1. Download the repository ZIP and extract it. Rename the folder containing SKILL.md to `anime-3d-character`.
2. Put it at `.claude/skills/anime-3d-character/` inside your project. Keep scripts and references beside SKILL.md.
3. Install Blender 5.3 and enable a compatible [VRM Add-on for Blender](https://vrm-addon-for-blender.info/en/). Put your own VRoid VRM 1.0 file at `models/hero.vrm`. Alternatively, import it and save a neutral, unanimated `models/hero.blend`.
4. Open a terminal in your project and run `claude`. In Claude Code, choose `/anime-3d-character` or ask for the skill by name.

> Check my Blender version and importer. Inspect my model, list its facial controls and render a neutral and sunset comparison with cel shading and bloom. Check three matching angles. Then make a shy four-second take with the eyes leading the head by four frames. Save it in a fresh folder.

The script uses Blender's built-in Python. It expects standard VRoid Fcl_ shapes, J_Bip_C_Head and J_Adj_L_FaceEye / J_Adj_R_FaceEye. Check the report before relying on a new avatar. Test environment: Blender 5.3.1 on Windows with an imported VRoid rig. Direct VRM import depends on your installed add-on.

## Style the portrait

See [the sunset guide](references/sunset.md) for examples. Try --sun left to reverse the key, --bloom 0.5 to soften the halo, or --compare to see the same face before and after. Keep --save for editable lighting and animation. Use a new output folder per take.

## Render

Use the example in SKILL.md. With --preview, each expression has a PNG at its peak. With --save, the new performance.blend includes the animation. To render the full sequence, create the frames folder in your take and run:

~~~sh
blender -b work/take01/performance.blend -o //frames/pose-#### -F PNG -a
ffmpeg -framerate 24 -i work/take01/frames/pose-%04d.png -filter_complex "[0:v]split[fg][base];[base]format=rgb24,drawbox=color=0x30283F:t=fill[bg];[bg][fg]overlay=shortest=1:format=auto,format=yuv420p" -c:v libx264 -crf 16 -pix_fmt yuv420p work/take01/preview.mp4
~~~

Keep the PNGs for transparent compositing. The preview command composites the alpha and glow over a plum background before encoding. Simply discarding alpha can expose hidden RGB values in transparent pixels. Open the saved scene locally near the source textures. Pack linked textures before moving the scene.

## Scope

The presets are portable versions of the eleven acting ideas. The episode adds custom wardrobe, per-shot lighting, hair animation, compositing and a sound mix. Those production assets, character models, voice files and music are excluded. Use a model you have permission to animate and share. Code and documentation are MIT licensed.



---
name: anime-3d-character
description: Import a VRoid VRM into Blender or work from an existing rig, inspect facial controls, design a cel-shaded anime portrait with sunset lighting, contact shadows, highlights and bloom, render three views and animate expressions with a four-frame gaze lead. Use for 3D anime character acting, eye timing and reaction shots.
---

# Direct a 3D anime character

Work in a new output folder. Preserve the source model, textures and any existing animation. Ask which model to use if several are present. Keep a user's character and recordings local.

## Inspect first

Find Blender and run its version check. Prefer the user's existing neutral .blend when available. Otherwise use a VRoid VRM 1.0 model with an enabled VRM Add-on for Blender. Resolve scripts/perform.py relative to this skill. Example from a project root after installation:

~~~sh
blender -b --python-exit-code 1 -P .claude/skills/anime-3d-character/scripts/perform.py -- --vrm models/hero.vrm --out work/check --inspect
~~~

Report the actual controls. If import fails, show the exact error and help the user enable a compatible importer or save the imported character as models/hero.blend. Never claim a rendered result without output files.

## Refine the look

Use references/sunset.md for styling requests. In Blender 5.3 use the default sunset pass with --compare --angles --preview --save. Check the matched before and after, describe the shadow and rim placement and report unsupported materials from manifest.json. Use --style neutral without --compare when the user wants the original look. Start from the unstyled source for each run. Do not apply the effect twice.

## Build a take

Use a neutral, unanimated VRoid rig in a T pose facing negative Y. Pass the blend path after -b and omit --vrm for an imported scene. Render angles and a first performance with:

~~~sh
blender -b models/hero.blend --python-exit-code 1 -P .claude/skills/anime-3d-character/scripts/perform.py -- --out work/take01 --compare --angles --pose shyness --preview --save
~~~

Use --pose all for a 44-second sequence of eleven four-second performances. Read references/direction.md for the choices and adjustments. Pass --lead 0 for a simultaneous comparison in another output folder. Use --lead 4 for the film's gaze-first principle. The default is four.

## Review and deliver

Inspect front, three-quarter and profile images. Check pupil direction, lid closure, visible brows, shoulder clipping, camera framing and unresolved keys in manifest.json. Render a few adjacent frames across the turn. If the gaze goes the wrong way, invert the relevant angle in a working copy. Adjust scale for unusually small or tall models. Report any missing eye bones or keys. Never replace the original rig with the generated copy.

For motion output, run Blender on the saved performance.blend as described in README.md. Play the clip at full speed. Deliver the take folder, list any model-specific edits, and offer the next change in terms of acting intention.


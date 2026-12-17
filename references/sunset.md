# Sunset styling for VRoid portraits

The sunset preset is on by default. It builds material and compositor nodes in Blender 5.3. Keep a clean, imported scene for each new take. The script changes the working scene's materials, world, compositor, camera and render settings and writes only to a new destination. Start each run from the clean source to avoid stacking effects.

## First look

Use the same front camera, pose and model for both previews:

~~~sh
blender -b models/hero.blend --python-exit-code 1 -P .claude/skills/anime-3d-character/scripts/perform.py -- --out work/look01 --compare --angles --preview --save
~~~

Compare before.png and after.png. Check the light boundary under the fringe, the shadow under the chin, the collar against the neck, and the rim along the hair. Verify that the iris stays readable. Inspect all three angles. In Blender, use Rendered view in Cycles for materials and render a frame to see the compositor. Keep the compositor enabled when rendering animation.

| Option | Effect |
|---|---|
| --style sunset | Warm directional key, cool fill, stepped shade, eye detail, golden edges, bloom |
| --style neutral | Original imported shaders with the neutral studio setup |
| --sun left | Place the key on the character's negative world X side |
| --sun right | Positive world X side, screen right in the front portrait |
| --bloom 0 | Disable glow while keeping cel lighting |
| --bloom 0.5 | A softer glow for very pale clothing |
| --bloom 1 | Default pair of warm bloom passes |
| --bloom 1.4 | Stronger highlight spread. Inspect eyes and white fabric for clipping |
| --compare | Export matched neutral and styled images in sunset mode |

## What the preset changes

- The key uses surface normals and a low virtual sun direction. Three colour bands separate cool ambient light, the turn into light and the sunlit side. The model stays lit as the head rotates. The light is part of the material, so moving a scene lamp will not steer it.
- The face combines the original mesh coordinates with the animated normals. This avoids a patchwork of highlights around small lip and nose features. An off-centre face mesh may need the Centre or Terminator nodes adjusted.
- Cycles ambient occlusion darkens contacts near the fringe, jaw and clothing. This approximates local shade. It does not project long shadows onto a floor or another character.
- Hair and clothing get a sun-facing edge. Existing iris and eye-highlight textures receive separate gains. The skill cannot invent missing eye geometry, a new outfit or hand-painted highlights.
- The compositor uses a warm RGB threshold, narrow and broad Gaussian glow and a screen blend. It adapts the film recipe for linear Blender output and adds transparency to the glow. Composite the RGBA files over your own background before encoding. For clean layers without a halo, render a second take with --bloom 0.

## Troubleshooting

Open manifest.json after a run. Inspect every material marked unsupported or ambiguous textures. The script leaves those shaders alone. It recognises common VRoid material names and unlit or Principled colour inputs. With multi-texture MToon graphs, confirm the base-colour image and opacity before converting a working copy. Avoid guessing between a normal, shade and colour map.

The defaults assume a standing avatar in metres and one neutral rig facing negative Y. If the face is too small, reduce the camera's orthographic scale. If an outfit has different proportions, adjust the AO Distance on the material. Start from a clean copy and render another comparison after edits.

The public preset reproduces the lighting principles on your own character. The episode's custom meshes, strand animation, sunset plate, per-shot shadow masks and finishing grade are separate.

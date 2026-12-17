# Directing a take

| --pose | What to watch |
|---|---|
| listening | Small head tilt and a steady gaze |
| joy | Warm smile and lifted chin |
| laughter | Closed eyes and open mouth |
| surprise | Wide eyes and a quick lift |
| fear | Worried brows and a sideways look |
| sadness | Lowered gaze and chin |
| anger | Brows drawn together |
| pout | Head turns away while the mouth tightens |
| shyness | Eyes drop before the turn |
| thinking | Gaze rises to one side |
| relief | Lids close as the chin settles |

Each take is 96 frames at 24 fps. The gaze starts from rest at frame 18. The default head motion follows four frames later. The face and head ease back to neutral before the next take. For a longer pause, adjust the release in a copy of scripts/perform.py.

## Prompts for the six steps

1. Check Blender, the VRM importer and the path to my model. Report anything missing.
2. Inspect the imported face. Show what happens to the eyelids at 0%, 50% and 100% Joy.
3. Render the three camera angles. Compare the fringe and eye line.
4. Preserve my model's identifying features. Render --compare with --sun right and --bloom 1. Check both eyes, the jaw shadow and hair rim.
5. Try shyness and compare a zero-frame lead with a four-frame lead at normal speed. Render both takes separately.
6. Mark pauses in my dialogue. On a duplicate take, key the mouth on two-frame holds and close it in silence. Leave head motion at 24 fps. Check the result against the waveform.

The built-in script handles inspection, angles, cel styling, bloom and acting. Audio-driven mouth keys are separate directions for your assistant to implement against your character and recording.


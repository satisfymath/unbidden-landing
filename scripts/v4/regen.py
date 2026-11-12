"""Regenerate the 9 lean keyframes from scratch in one coherent pass at MAX quality (FLUX 3 Klein bf16, 28 steps,
1344x768). Reference 1 = current keyframe as composition guide (framing, positions of planet/moon/astronaut);
reference 2 = identity close-up of the same astronaut. Texts reuse WORLD/ASTRONAUT/STYLE from scripts/v3/frames.py.
Usage: python regen.py <id…> [--seeds 1,2]  → production/final/regen/<id>-s<seed>.png"""
import sys, os, argparse, subprocess, time
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'scripts/v3'))
import frames as F3
K = R / 'production/final/keyframes'; W = R / 'production/final/work'; OUT = R / 'production/v5/candidatos'; OUT.mkdir(exist_ok=True)
LAB = Path('/Users/david/AI-Video-Lab'); CLI = LAB / 'environments/mflux-flux3/bin/mflux-generate-flux3-edit'
BODY = dict(F3.FRAMES)
BODY['4'] = BODY['4'][0], ('Camera close behind the astronaut (bearing 0), slightly above shoulder height: the back of the helmet with '
    'its rear vent block with two wide dark slots in the upper center and the square backpack with its small emblem filling the '
    'lower center. Behind him the planet exactly where reference 1 shows it: the large white spiral hurricane just RIGHT of the '
    'helmet, the amber city lights on the left, the blue limb arching above, the small moon upper right; the rocky ridge low. The right shoulder and upper arm are plain white fabric: NO patch, NO badge, NO rectangle on the sleeve; NO hose or cable on the side of the backpack.')
BODY['6A'] = BODY['6A'][0], ('Camera close at the astronaut\'s RIGHT front three-quarter: the round side mechanism on the left of the helmet, '
    'the large dark convex visor on the right half of the helmet reflecting only dark rocky ground in its lower part, the backpack '
    'edge at the far left, chest harness straps below the collar. Background: ONLY black starry sky and the grey rocky horizon '
    'low behind him; the planet is behind the camera and NOT visible anywhere.')
BODY['6E'] = BODY['6E'][0], ('Camera close at the astronaut\'s LEFT side: the helmet in full left profile facing left, the visor seen edge-on '
    'at the left of the helmet with only a small dim reflection, the round side mechanism in the middle, the rear vent block with '
    'two wide dark slots at the right, the square backpack at the right edge. Background: black starry sky and the grey rocky '
    'ground; NO planet anywhere.')
BODY['6C'] = BODY['6C'][0], ('Camera directly in front of the astronaut, close: a symmetric frontal view, the round helmet with the white '
    'shell visible all around the oval visor, both round side mechanisms at left and right, the chest harness straps and buckles, '
    'the top of the backpack behind both shoulders. The visor reflects the planet behind the camera: the white spiral hurricane '
    'on the LEFT part of the reflection, amber city lights on the RIGHT, the thin blue limb across the upper part, a tiny moon '
    'above the limb, a small bright sun highlight upper right of the glass, dark rocky ground reflected at the bottom. '
    'Background: black starry sky over grey rocky ground; no planet in the sky.')
IDENT = {'2': OUT / '4-s3.png', '6F': OUT / '4-s3.png', '6A': OUT / '6C-s1.png', '6E': OUT / '6C-s1.png'}
SEQ = R / 'sequence'
COMP = {'4': SEQ / '4.png'}
# extra reference for the sky: in a straight dolly the distant planet stays put in the frame
SKY = {'4': OUT / '2-s1.png'}
ap = argparse.ArgumentParser(); ap.add_argument('ids', nargs='+'); ap.add_argument('--seeds', default='1,2'); a = ap.parse_args()
env = dict(os.environ, HF_HOME=str(LAB / 'models/hf'), HF_HUB_OFFLINE='1')
for k in a.ids:
    comp = COMP.get(k, K / f'{k}.png'); refs = [str(comp)]
    intro = ('Reference 1 DEFINES THE FRAMING of this frame: match its camera distance, height, lens, the size and position of the '
             'astronaut and the position and size of the planet, storm, city lights and moon EXACTLY. Render it as ONE coherent, '
             'natural photograph: consistent light and scale everywhere; nothing looks pasted or composited. ')
    if k in IDENT:
        refs.append(str(IDENT[k]))
        intro += ('Reference 2 is ONLY the identity of the helmet, suit and backpack: an approved close-up of this SAME astronaut '
                  'from another angle; copy its design and wear exactly, do NOT copy its framing. ')
    if k in SKY:
        refs.append(str(SKY[k]))
        intro += ('Reference %d is ONLY for the sky: the planet, its spiral storm, city lights and the moon must be at EXACTLY the same '
                  'place and size in the frame as in reference %d, pixel for pixel: the spiral storm centre at the same point of the frame, the moon at the same point, the blue limb along the same curve (the camera only dollied straight forward, without tilting). Do NOT copy its ground or its tiny astronaut. ' % (len(refs), len(refs)))
    title, body = BODY[k]
    if k in ('6A', '6C', '6E'):
        body += (' The sky behind him is ONLY black with fine stars: NO moon, NO planet, NO sun, NO bright disc anywhere in the sky.')
    else:
        body += (' The small grey moon is lit by the sun from the right, the same bright moon as in every other frame, never dark.')
    world = F3.WORLD_SPACE if k == '1' else F3.WORLD
    if k in ('6A', '6E'):
        world = ('WORLD: the astronaut stands on a rugged grey rocky ridge on an airless moon. The sky is pure black with sparse '
                 'fine stars and nothing else. The planet and its moon are BEHIND THE CAMERA, so they are not in this picture. '
                 'Cold, low sunlight from the right. ')
    astro = '' if k in ('1', '7', '8') else F3.ASTRONAUT
    prompt = intro + '\n\nTHIS FRAME: ' + body + '\n\n' + world + astro + F3.STYLE
    (OUT / f'{k}.prompt.txt').write_text(prompt + '\n\nREFS:\n' + '\n'.join(refs))
    for s in map(int, a.seeds.split(',')):
        out = OUT / f'{k}-s{s}.png'
        if out.exists(): continue
        t = time.monotonic()
        r = subprocess.run(['/usr/bin/caffeinate', '-i', '-s', str(CLI), '--model', 'flux3-image-klein', '--steps', '28', '--seed', str(s),
                            '--width', '1344', '--height', '768', '--image-paths', *refs, '--prompt', prompt, '--output', str(out)],
                           env=env, stdout=open(OUT / f'{k}-s{s}.log', 'w'), stderr=subprocess.STDOUT)
        print(('OK' if r.returncode == 0 and out.exists() else 'FAIL'), k, f's{s}', f'{time.monotonic() - t:.0f}s', flush=True)

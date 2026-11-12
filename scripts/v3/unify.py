"""Max-quality masked FLUX 3 Klein edits for keyframe coherence (bf16, no quantize, 28 steps, 1344x768).
Never overwrites a frame: writes candidates to production/v3/frames/_cand/<name>-s<seed>.png (composited through the
mask) and the raw generation next to it. Promote a candidate by hand (backup to rejected/<frame>-pre-<name>.png).
Usage: python unify.py <name> <frame> --refs 6A.png[,..] --prompt-file p.txt [--box x0,y0,x1,y1 | --mask m.png | --full]
                       [--seeds 1,2] [--steps 28]
"""
import argparse, os, subprocess, time
from pathlib import Path
import numpy as np, cv2
ROOT = Path(__file__).resolve().parents[2]; F = ROOT / 'production/v3/frames'; C = F / '_cand'; C.mkdir(exist_ok=True)
LAB = Path('/Users/david/AI-Video-Lab'); CLI = LAB / 'environments/mflux-flux3/bin/mflux-generate-flux3-edit'
ap = argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('frame'); ap.add_argument('--refs', default='')
ap.add_argument('--prompt-file', required=True); ap.add_argument('--box'); ap.add_argument('--mask'); ap.add_argument('--full', action='store_true')
ap.add_argument('--seeds', default='1'); ap.add_argument('--steps', type=int, default=28); ap.add_argument('--feather', type=int, default=15)
a = ap.parse_args()
src = F / f'{a.frame}.png'
refs = [str(src)] + [str(F / r) if not r.startswith('/') else r for r in a.refs.split(',') if r]
prompt = Path(a.prompt_file).read_text().strip()
env = dict(os.environ, HF_HOME=str(LAB / 'models/hf'), HF_HUB_OFFLINE='1')
o = cv2.imread(str(src)).astype(np.float32)
if a.full: m = np.ones(o.shape[:2], np.float32)
elif a.mask: m = (cv2.resize(cv2.imread(a.mask, 0), (o.shape[1], o.shape[0])) > 127).astype(np.float32)
else:
    x0, y0, x1, y1 = map(int, a.box.split(',')); m = np.zeros(o.shape[:2], np.float32); m[y0:y1, x0:x1] = 1
k = a.feather | 1; m = cv2.GaussianBlur(m, (k, k), 0)[..., None]
for s in map(int, a.seeds.split(',')):
    raw = C / f'{a.name}-s{s}-raw.png'; t = time.monotonic()
    subprocess.run(['/usr/bin/caffeinate', '-i', '-s', str(CLI), '--model', 'flux3-image-klein', '--steps', str(a.steps), '--seed', str(s),
                    '--width', '1344', '--height', '768', '--image-paths', *refs, '--prompt', prompt, '--output', str(raw)],
                   env=env, stdout=open(C / f'{a.name}-s{s}.log', 'w'), stderr=subprocess.STDOUT, check=True)
    g = cv2.imread(str(raw)).astype(np.float32)
    cv2.imwrite(str(C / f'{a.name}-s{s}.png'), (o * (1 - m) + g * m).clip(0, 255).astype(np.uint8))
    print(f'{a.name} s{s}: {time.monotonic() - t:.0f}s', flush=True)

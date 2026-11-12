"""Max-quality detail pass for a v4 keyframe: FLUX 3 Klein (bf16, 28 steps) re-renders the frame, then only its fine
detail (high frequencies) is transferred onto the original, so composition, colour and shapes stay exactly the same.
Usage: python hq.py <id>  (reads production/v4/keyframes/<id>.png, backs it up to keyframes/_pre-hq/, writes hq/<id>-*.png)"""
import sys, subprocess, numpy as np, cv2
from pathlib import Path
R = Path(__file__).resolve().parents[2]; K = R / 'production/v4/keyframes'; H = R / 'production/v4/hq'; k = sys.argv[1]
src = K / f'{k}.png'; bk = K / '_pre-hq' / f'{k}.png'
if not bk.exists(): bk.write_bytes(src.read_bytes())
raw = H / f'{k}-flux.png'
if not raw.exists():
    subprocess.run([sys.executable, str(R / 'scripts/v3/unify.py'), f'hq-{k}', f'../../v4/keyframes/_pre-hq/{k}', '--prompt-file', str(H / 'p-refine.txt'), '--full', '--seeds', '1'], check=True)
    (R / f'production/v3/frames/_cand/hq-{k}-s1-raw.png').rename(raw)
o = cv2.imread(str(bk)).astype(np.float32); g = cv2.imread(str(raw)).astype(np.float32)
# alignment guard: if FLUX moved things, the low frequencies disagree → transfer less detail there
lo, lg = cv2.GaussianBlur(o, (0, 0), 2.0), cv2.GaussianBlur(g, (0, 0), 2.0)
dis = cv2.GaussianBlur(np.abs(lo - lg).mean(2), (0, 0), 6)
w = np.clip(1.0 - (dis - 6) / 14, 0, 1)[..., None]
out = (o + w * (g - lg)).clip(0, 255)
cv2.imwrite(str(H / f'{k}-hq.png'), out.astype(np.uint8))
print(k, 'lowfreq diff', round(float(np.abs(lo - lg).mean()), 2), 'detail weight mean', round(float(w.mean()), 3))

"""QC automático de un clip (v4). Detecta los errores recurrentes del catálogo (production/v4/ERRORES.md):
  CORTE   pico de diferencia entre frames > 2.2x la mediana local (salto/corte)
  FRENO   la diferencia cae a < 25% de la mediana en el último quinto (frenazo/congelado)
  CARA    Apple Vision detecta una cara en algún frame muestreado
  ESCALA  el tamaño del astronauta (máscara de primer plano de Apple Vision) cambia > 18% entre frames vecinos muestreados
  EXTREMOS SSIM del primer/último frame vs. sus keyframes (bajo = el clip no respeta los keyframes)
Uso: python qc.py clip.mp4 first.png last.png outdir  → outdir/qc.json, sheet.jpg (12 frames), helmet.jpg, suit.jpg
"""
import sys, json, subprocess, tempfile, numpy as np, cv2
from pathlib import Path
from skimage.metrics import structural_similarity as ssim
clip, kfa, kfb, od = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]); od.mkdir(parents=True, exist_ok=True)
SW = Path(__file__).parent / 'face_check.swift'; MASK = Path.home() / 'AI-Video-Lab/scripts/mask_fg.swift'
cap = cv2.VideoCapture(clip); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f)
n = len(fr); g = [cv2.cvtColor(cv2.resize(f, (336, 192)), cv2.COLOR_BGR2GRAY).astype(np.float32) for f in fr]
d = np.array([np.abs(g[i + 1] - g[i]).mean() for i in range(n - 1)])
issues = []
for i in range(len(d)):
    loc = np.median(d[max(0, i - 6):i + 7])
    if d[i] > 2.2 * max(loc, 0.5) and d[i] > 6: issues.append(f'CORTE en frame {i + 1} (dif {d[i]:.1f} vs {loc:.1f})')
med = np.median(d); tail = d[int(len(d) * 0.8):]
if tail.size and tail.min() < 0.25 * med: issues.append(f'FRENO al final (dif mínima {tail.min():.2f} vs mediana {med:.2f})')
tmp = Path(tempfile.mkdtemp()); idx = np.linspace(0, n - 1, 12).astype(int); paths = []
for k, i in enumerate(idx):
    p = tmp / f'f{k:02d}.png'; cv2.imwrite(str(p), fr[i]); paths.append(str(p))
faces = subprocess.run(['swift', str(SW), *paths], capture_output=True, text=True).stdout.split('\n')
fc = [int(l.split()[-1]) for l in faces if l.strip()]
for k, c in enumerate(fc):
    if c > 0: issues.append(f'CARA detectada en frame {idx[k]}')
areas = []
for p in paths:
    m = str(p).replace('.png', '-m.png'); r = subprocess.run(['swift', str(MASK), p, m], capture_output=True)
    mm = cv2.imread(m, 0); areas.append(float((mm > 127).mean()) if mm is not None else np.nan)
a = np.array(areas)
# a dolly/zoom grows the astronaut steadily; flag only steps that break the clip's own trend
ok_a = np.isfinite(a) & (a > 0.02)
r = np.array([a[k + 1] / a[k] if ok_a[k] and ok_a[k + 1] else np.nan for k in range(len(a) - 1)])
rm = np.nanmedian(r) if np.isfinite(r).any() else 1.0
for k in range(len(r)):
    if np.isfinite(r[k]) and abs(r[k] - rm) > 0.15:
        issues.append(f'ESCALA salta {a[k]:.2f}→{a[k + 1]:.2f} entre frames {idx[k]} y {idx[k + 1]} (tendencia {rm:.2f}/paso)')
def S(x, y):
    x = cv2.cvtColor(cv2.resize(x, (672, 384)), cv2.COLOR_BGR2GRAY); y = cv2.cvtColor(cv2.resize(y, (672, 384)), cv2.COLOR_BGR2GRAY)
    return float(ssim(x, y))
s1, s2 = S(fr[0], cv2.imread(kfa)), S(fr[-1], cv2.imread(kfb))
if min(s1, s2) < 0.6: issues.append(f'EXTREMOS ssim primero {s1:.2f} último {s2:.2f}')
th = [cv2.resize(fr[i], (448, 256)) for i in idx]
for t, i in zip(th, idx): cv2.putText(t, str(i), (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
cv2.imwrite(str(od / 'sheet.jpg'), np.vstack([np.hstack(th[r * 4:r * 4 + 4]) for r in range(3)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
rep = dict(clip=clip, frames=n, diff_median=round(float(med), 2), diff_max=round(float(d.max()), 2), ssim_first=round(s1, 3), ssim_last=round(s2, 3),
           areas=[round(x, 3) for x in a.tolist()], faces=fc, issues=issues, ok=not issues)
json.dump(rep, open(od / 'qc.json', 'w'), indent=1, ensure_ascii=False)
print(('OK ' if not issues else 'FALLA ') + Path(clip).parent.name + ' · ' + ('; '.join(issues) if issues else f'{n} frames, dif {med:.1f}, ssim {s1:.2f}/{s2:.2f}'))

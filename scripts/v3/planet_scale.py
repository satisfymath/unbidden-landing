"""planet_scale.py — give the planet one constant apparent size (R = 1300 px) in the frames where the camera only moves
near the astronaut (2 → 3 → 4 → 5): the planet is at infinity, so a dolly or an orbit never changes its size.

Measured limb radii before: 2: 1310 · 3: 1183 · 4: 1281 · 5: 977 · 6F: 1304 (7 → 8 is the designed cosmic pull-back).
Method per frame: planet pixels (inside the circle + atmosphere, above the ground line, outside the astronaut) are
resampled from a source frame by a similarity map that sends the source circle to the target circle. The anchor of the
scale is chosen so the source astronaut never smears into the sky. Ground line = first strong depth jump below the limb
(Depth Anything V2 Small), refined per pixel with depth; astronaut = Apple Vision mask. Holes (source pixels hidden by
the source astronaut) are inpainted.
  3: source 3,  scale about the helmet (816, 190), warp tapered to identity within 90 px of the body (not near the limb)
  4: source 3 (fixed), pure translation (-73, +140): frame 3's astronaut lands behind frame 4's (camera tilts up)
  5: source 5,  scale about (1344, 122) → R 1300                       (composition kept; limb flatter, planet larger)
Usage: python planet_scale.py <scratchdir with masks/ and depth> 3 4 5   (originals → rejected/<id>-pre-scale.png)
"""
import sys, os, shutil, cv2, numpy as np
from scipy.ndimage import median_filter
R1 = 1300
C3 = np.array([816., 190.]) + (np.array([375., 1244.]) - np.array([816., 190.])) * (1300 / 1183)  # frame 3's new centre
# hand-traced ground outline where the depth jump is too weak (distant low ridges): ground is never above it
HORIZON = {'3': [(0, 599), (50, 607), (100, 625), (150, 637), (200, 650), (250, 662), (300, 677), (350, 687), (372, 696), (390, 768)],
           '4': [(0, 704), (100, 698), (170, 688), (220, 666), (280, 658), (330, 660), (600, 700), (930, 698), (1000, 693), (1050, 688), (1100, 693), (1200, 700), (1343, 700)]}
FIT = {'3': ((375, 1244), 1183), '4': ((258, 1417), 1281), '5': ((1451, 1093), 977)}
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../production/v3/frames'))
SD = sys.argv[1]

def depth(path):
    from transformers import pipeline
    from PIL import Image
    global _pipe
    if '_pipe' not in globals(): _pipe = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf', device='mps')
    d = np.array(_pipe(Image.open(path))['predicted_depth'].squeeze().cpu(), np.float32)
    return cv2.GaussianBlur(cv2.resize(d, (1344, 768)), (0, 0), 1.5)

def fgmask(path, key):
    out = os.path.join(SD, f'masks/{key}.png')
    os.system(f'swift ~/AI-Video-Lab/scripts/mask_fg.swift "{path}" "{out}" >/dev/null 2>&1')
    return cv2.imread(out, 0).astype(np.float32) / 255

def ground(d, fg, c, R):
    """soft ground alpha (1 = ground) from depth: per column the first strong depth jump below the limb."""
    dy = np.diff(d, axis=0, append=d[-1:]); hor = np.full(1344, 768.0)
    for x in range(1344):
        dx = x - c[0]
        ytop = int(c[1] - np.sqrt(R * R - dx * dx)) + 120 if abs(dx) < R else 0
        ytop = max(ytop, 0); col = dy[ytop:, x]
        if len(col) < 5 or col.max() < 0.02: continue
        hor[x] = ytop + np.argmax(col > col.max() * 0.4)
    hor = median_filter(hor, 31)
    global LAST_HOR; LAST_HOR = hor.copy()
    yy = np.arange(768)[:, None].astype(np.float32)
    # per pixel: compare depth with the planet's depth just above the line
    ref = np.array([d[int(max(h - 40, 0)), x] for x, h in enumerate(hor)])
    jump = np.array([d[int(min(h + 25, 767)), x] for x, h in enumerate(hor)]) - ref
    jump = np.maximum(jump, 0.05)
    a = np.clip((d - ref[None, :]) / (0.5 * jump[None, :]), 0, 1)
    a[yy < hor[None, :] - 40] = 0; a[yy > hor[None, :] + 40] = 1
    return np.maximum(a, (fg > 0.5).astype(np.float32) * 0)  # astronaut handled separately

def plan(k):
    (cx, cy), r0 = FIT[k]
    if k == '3': A = np.array([816., 190.]); s = R1 / r0; c1 = A + (np.array([cx, cy]) - A) * s; return 'rejected/3-pre-scale.png', (cx, cy), r0, c1
    if k == '5': A = np.array([1344., 122.]); s = R1 / r0; c1 = A + (np.array([cx, cy]) - A) * s; return 'rejected/5-pre-scale.png', (cx, cy), r0, c1
    if k == '4': return '3.png', tuple(C3), R1, C3 + np.array([-73., 140.])  # 3's astronaut lands behind 4's; = camera tilting up

for k in sys.argv[2:]:
    if not os.path.exists(f'rejected/{k}-pre-scale.png'): shutil.copy(f'{k}.png', f'rejected/{k}-pre-scale.png')
    tgt = cv2.imread(f'rejected/{k}-pre-scale.png').astype(np.float32)
    srcp, cs, rs, ct = plan(k); (tcx, tcy), tr = FIT[k]; src = cv2.imread(srcp).astype(np.float32)
    s = R1 / rs
    # target pixel p ← source (p - ct) / s + cs
    yy, xx = np.mgrid[0:768, 0:1344].astype(np.float32)
    mx = ((xx - ct[0]) / s + cs[0]).astype(np.float32); my = ((yy - ct[1]) / s + cs[1]).astype(np.float32)
    # source astronaut: positions that land on it are mirrored across its edge (real cloud texture, no streaks)
    fs = fgmask(srcp, f'{k}-src')
    if k in ('3',):  # same image: taper the warp to identity near the astronaut (its own planet is valid there)
        dt_fg = cv2.distanceTransform((fs < 0.2).astype(np.uint8), cv2.DIST_L2, 5)
        w = np.clip(dt_fg / 90, 0, 1); w = (w * w * (3 - 2 * w)).astype(np.float32)
        dl = np.abs(np.hypot(xx - ct[0], yy - ct[1]) - R1)       # never bend the limb, never touch the helmet rows
        w = np.maximum(w, np.clip((110 - dl) / 40, 0, 1)); w = np.maximum(w, np.clip((300 - yy) / 40, 0, 1)).astype(np.float32)
        mx = (xx + w * (mx - xx)).astype(np.float32); my = (yy + w * (my - yy)).astype(np.float32)
    warped = cv2.remap(src, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if s > 1.02:  # restore the acutance lost by the upscale
        warped = warped + min((s - 1) * 4, 0.6) * (warped - cv2.GaussianBlur(warped, (0, 0), 1.0))
    # validity in the source: not astronaut, not ground
    ds = depth(srcp)
    gs = ground(ds, fs, cs, rs)
    fs_d = cv2.dilate(fs, np.ones((3, 3), np.uint8))
    bad_fg = cv2.remap(fs_d, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    oob = ((mx < 2) | (mx > 1341) | (my < 2) | (my > 765)).astype(np.float32)
    bad_gr = np.maximum(cv2.remap(gs, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=1), oob)
    bad = np.maximum(bad_fg, bad_gr)
    # target regions
    ft = fgmask(f'rejected/{k}-pre-scale.png', f'{k}-tgt'); dt = depth(f'rejected/{k}-pre-scale.png')
    gt = ground(dt, ft, (tcx, tcy), tr)
    if k in HORIZON:
        P = np.array(HORIZON[k], float); xs = np.arange(1344)
        line = np.where(xs <= P[-1, 0], np.interp(xs, P[:, 0], P[:, 1]), 9999)
        gt = np.maximum(gt, np.clip((yy - line[None, :] + 1) / 2, 0, 1))
    np.save(os.path.join(SD, f'hor-{k}.npy'), LAST_HOR)
    dist_new = np.hypot(xx - ct[0], yy - ct[1]); dist_old = np.hypot(xx - tcx, yy - tcy)
    disc = np.clip((R1 + 45 - dist_new) / 12, 0, 1)                       # new planet + atmosphere glow
    olddisc = np.clip((tr + 45 - dist_old) / 12, 0, 1)
    fgt = cv2.GaussianBlur(ft, (0, 0), 1.0)
    region = np.maximum(disc, olddisc) * (1 - gt) * (1 - fgt)
    # holes: warped source pixels that were astronaut/ground in the source → inpaint from the warped planet
    # source astronaut → inpaint from the planet; source ground / outside the source frame → the target's own planet
    srcg = cv2.remap(gs, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    hole = (((bad_fg > 0.25) | ((srcg > 0.25) & (oob < 0.5))) & (disc > 0)).astype(np.uint8)
    w8 = warped.clip(0, 255).astype(np.uint8)
    if k == '3' and hole.any():  # same image: the original planet next to the silhouette is valid → use it, feathered
        hb = cv2.GaussianBlur(cv2.dilate(hole, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 3)[..., None]
        w8 = (w8.astype(np.float32) * (1 - hb) + tgt * hb).clip(0, 255).astype(np.uint8)
    elif hole.any(): w8 = cv2.inpaint(w8, cv2.dilate(hole, np.ones((3, 3), np.uint8)), 5, cv2.INPAINT_TELEA)
    fb = cv2.GaussianBlur(oob, (0, 0), 4)[..., None]
    st = R1 / tr  # fallback: the target's own planet, rescaled so its limb lands on the new limb
    tw = cv2.remap(tgt, ((xx - ct[0]) / st + tcx).astype(np.float32), ((yy - ct[1]) / st + tcy).astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    w8 = (w8.astype(np.float32) * (1 - fb) + tw * fb).clip(0, 255).astype(np.uint8)
    # outside the new disc but inside the old one: the target's own sky must be rebuilt → use warped (its sky/stars)
    a = region[..., None]
    out = tgt * (1 - a) + w8.astype(np.float32) * a
    # haze left outside the new limb (old glow/shadow) → clean dark sky with the frame's own grain
    lumb = cv2.GaussianBlur(cv2.cvtColor(out.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 6)
    haze = ((dist_new > R1 + 28) & (dist_new < R1 + 260) & (lumb > 11) & (gt < 0.5) & (fgt < 0.5)).astype(np.float32)
    if k == '4' and haze.any():  # frame 4 only: grey wedge left outside its old limb
        base = np.median(tgt[:120, -300:].reshape(-1, 3), 0)
        rng = np.random.default_rng(3); sky = base + rng.normal(0, 1.2, tgt.shape)
        h = (cv2.GaussianBlur(haze, (0, 0), 3) * np.clip((dist_new - R1 - 28) / 25, 0, 1))[..., None]
        print(k, 'haze px', int(haze.sum()))
        out = out * (1 - h) + sky * h
    cv2.imwrite(f'{k}.png', out.round().clip(0, 255).astype(np.uint8))
    print(k, 'src', srcp, 'scale', round(s, 3), 'new centre', ct.round(0), 'holes px', int(hole.sum()), 'visible fill px', int((hole * (region > 0.05)).sum()))

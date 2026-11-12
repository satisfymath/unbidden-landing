"""starsky.py — replace the sky of a frame with a clean star plate (no planet, no moon), keeping astronaut and ground.

Used when FLUX leaves a ghost of the planet (5B, 6A). Sky = above the ground line and outside the Apple Vision
astronaut mask. The star plate is the empty sky of 6E (deep black, sparse small stars), mirrored-tiled.
Usage: python starsky.py <maskdir> 5B 6A   (originals archived to rejected/<id>-pre-starsky.png)
"""
import sys, os, shutil, cv2, numpy as np
from scipy.ndimage import median_filter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../production/v3/frames'))
MD = sys.argv[1]
def star_plate(im, seed):
    """Procedural sky matched to the frame: base tone and grain from its clean top-left sky, sparse small stars."""
    ref = cv2.imread('5.png')[:160, :260].astype(np.float32)  # tone and density of frame 5, the orbit's reference sky
    base = np.median(ref.reshape(-1, 3), 0); sd = float(np.clip(ref.std(), 1, 4))
    g = cv2.cvtColor(ref.astype(np.uint8), cv2.COLOR_BGR2GRAY)
    nstars = int(((g > base.mean() + 25) & (g == cv2.dilate(g, np.ones((5, 5), np.uint8)))).sum() * 1344 * 768 / (160 * 260))
    nstars = int(np.clip(nstars, 300, 2600))
    rng = np.random.default_rng(seed)
    out = np.zeros((768, 1344), np.float32)
    xs, ys = rng.integers(0, 1344, nstars), rng.integers(0, 768, nstars)
    out[ys, xs] = 40 + 200 * rng.power(0.35, nstars)
    out = cv2.GaussianBlur(out, (0, 0), 0.7) * 2.2
    tint = np.array([1.0, 0.98, 0.95], np.float32)
    plate = base[None, None, :] + out[..., None] * tint + rng.normal(0, sd * 0.6, (768, 1344, 1))
    return plate.clip(0, 255)
def ground_line(im, fg):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    b, gg, r = [im[..., i].astype(np.float32) for i in range(3)]
    grey = ((g > 38) & (np.abs(b - r) < 22)).astype(np.uint8)
    grey &= (fg < 0.3).astype(np.uint8)
    grey = cv2.morphologyEx(grey, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab = cv2.connectedComponents(grey)
    bottom = set(lab[-1][lab[-1] > 0])
    gm = np.isin(lab, list(bottom))
    top = np.array([np.argmax(gm[:, x]) if gm[:, x].any() else -1 for x in range(im.shape[1])], float)
    top[top < 0] = np.nan  # columns fully covered by the astronaut: interpolate
    xs = np.arange(len(top)); ok = ~np.isnan(top); top = np.interp(xs, xs[ok], top[ok])
    return median_filter(top, 31).astype(int)
for k in sys.argv[2:]:
    src = f'rejected/{k}-pre-starsky.png'
    if not os.path.exists(src): shutil.copy(f'{k}.png', src)
    im = cv2.imread(src)
    fg = cv2.imread(os.path.join(MD, f'{k}.png'), 0).astype(np.float32) / 255
    fg = cv2.GaussianBlur(cv2.dilate(fg, np.ones((3, 3), np.uint8)), (0, 0), 1.2)
    top = ground_line(im, fg)
    yy = np.arange(768)[:, None]
    # per-pixel sky: connected to the top edge, not ground-grey, not astronaut (rock silhouettes stay intact)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    b_, r_ = im[..., 0].astype(np.float32), im[..., 2].astype(np.float32)
    rock = (g > 34) & (np.abs(b_ - r_) < 22) & (yy > top[None, :] - 120)
    rock = cv2.morphologyEx(rock.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab = cv2.connectedComponents(rock | (fg >= 0.5).astype(np.uint8))
    rock = np.isin(lab, [l for l in np.unique(lab[-1]) if l > 0]) & (fg < 0.5)
    # sky = everything above the upper outline of the ground (shadowed rock faces below it stay ground)
    env = np.array([np.argmax(rock[:, x]) if rock[:, x].any() else 768 for x in range(1344)])
    from scipy.ndimage import minimum_filter1d, maximum_filter1d
    env = maximum_filter1d(minimum_filter1d(env, 45), 45)  # opening: removes narrow downward notches between rocks
    env = median_filter(env, 5)
    sky = ((yy < env[None, :]) & (fg < 0.5)).astype(np.uint8)
    sky = cv2.morphologyEx(sky, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    sky = cv2.GaussianBlur(sky.astype(np.float32), (0, 0), 1.0)
    plate = star_plate(im, 7)
    a = (sky * (1 - fg))[..., None]
    out = (im * (1 - a) + plate * a).round().clip(0, 255).astype(np.uint8)
    # city-light specks of the old planet caught along the ground line
    band = (np.abs(yy - top[None, :]) < 40) & (fg < 0.5)
    o = out.astype(int); orange = band & (o[..., 2] > o[..., 1] + 25) & (o[..., 2] > 70)
    out = cv2.inpaint(out, cv2.dilate(orange.astype(np.uint8), np.ones((7, 7), np.uint8)), 5, cv2.INPAINT_TELEA)
    print(k, 'orange specks removed', int(orange.sum()))
    cv2.imwrite(f'{k}.png', out)
    print(k, 'ground line y min/median', int(top.min()), int(np.median(top)))

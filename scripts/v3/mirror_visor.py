"""mirror_visor.py — make the visor reflection a true mirror image in the frontal frames (6B, 6C, 6D).

FLUX drew the planet in the visor as a straight copy of the rear view (hurricane on the right, city lights on the left).
Seen from the front the visor is a mirror: what lies on the astronaut's right appears on the viewer's left, so the
hurricane must be on the left. Each row of glass is mirrored between its own left and right edge (the visor is a
perspective ellipse, not symmetric about one axis); the sun glint stays where the light puts it; a thin band at the rim
keeps the original bevel. Glass outlines were traced by hand on a 20 px grid (1344x768 coordinates).
Usage: python mirror_visor.py 6B 6C 6D   (source = rejected/<id>-pre-mirror.png, created from <id>.png if missing)
"""
import sys, os, shutil, cv2, numpy as np
GLASS = {
 '6B': [(700,142),(750,146),(787,167),(812,208),(827,258),(829,300),(821,342),(804,388),(783,421),(733,435),(675,429),
        (617,404),(575,367),(550,325),(546,275),(550,221),(583,179),(625,154)],
 '6C': [(680,126),(800,135),(908,168),(941,318),(925,440),(902,522),(830,576),(650,588),(560,570),(470,510),(430,430),
        (419,330),(440,220),(476,156),(560,132)],
 '6D': [(661,143),(706,150),(752,168),(788,200),(797,232),(802,273),(797,314),(784,355),(752,391),(706,423),(652,439),
        (597,436),(552,414),(529,373),(518,318),(515,273),(522,227),(538,191),(570,164),(611,148)],
}
# sun glint (centre, radius) measured on the grid: it stays where the light puts it
GLINT = {'6B': ((783, 231), 26), '6C': ((860, 210), 30), '6D': ((563, 232), 26)}
BAND = 12
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../production/v3/frames'))
for k in sys.argv[1:]:
    src = f'rejected/{k}-pre-mirror.png'
    if not os.path.exists(src): shutil.copy(f'{k}.png', src)
    im = cv2.imread(src); H, W = im.shape[:2]
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    poly = np.zeros((H, W), np.uint8); cv2.fillPoly(poly, [np.array(GLASS[k], np.int32)], 255)
    glass = (cv2.GaussianBlur(poly, (0, 0), 6) > 127).astype(np.uint8)
    glass = cv2.erode(glass, np.ones((5, 5), np.uint8))
    mx = np.tile(np.arange(W, dtype=np.float32), (H, 1)); my = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, W))
    for y in range(H):
        xs = np.nonzero(glass[y])[0]
        if len(xs): mx[y, xs] = xs[0] + xs[-1] - xs
    flip = cv2.remap(im, mx, my, cv2.INTER_LINEAR)
    # sun glint: fixed disc around the measured highlight
    (gx, gy), gr = GLINT[k]
    blob = np.zeros((H, W), np.uint8); cv2.circle(blob, (gx, gy), gr, 1, -1); blob &= glass
    yc = np.nonzero(glass.any(1))[0]
    blob_m = cv2.remap(blob, mx, my, cv2.INTER_NEAREST)
    flip = cv2.inpaint(flip, cv2.dilate(blob_m, np.ones((9, 9), np.uint8)), 11, cv2.INPAINT_TELEA)
    a = cv2.GaussianBlur(blob.astype(np.float32), (0, 0), 7)[..., None]
    flip = flip * (1 - a) + im * a
    d = cv2.distanceTransform(glass, cv2.DIST_L2, 5)
    w = np.clip((d - BAND * 0.3) / BAND, 0, 1)[..., None]
    out = (im * (1 - w) + flip * w).round().clip(0, 255).astype(np.uint8)
    cv2.imwrite(f'{k}.png', out)
    print(k, 'glass rows', yc[0], yc[-1], 'glint px', int(blob.sum()))

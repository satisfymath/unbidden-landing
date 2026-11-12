"""Frame-to-frame jump scan: prints min/median/max of the mean absolute difference between consecutive frames and any
spike above 1.8x the local (5-frame) mean. Usage: python jumpscan.py <clip.mp4> [<clip2.mp4> to check the seam]"""
import sys, subprocess, numpy as np
def frames(p):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', 'scale=336:192,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 192, 336).astype(float)
f = frames(sys.argv[1])
d = np.array([np.abs(f[i + 1] - f[i]).mean() for i in range(len(f) - 1)])
sm = np.convolve(d, np.ones(5) / 5, mode='same')
sp = [(i, round(d[i], 2)) for i in range(len(d)) if d[i] > 1.8 * max(sm[i], 0.5)]
print(f'{sys.argv[1].split("/")[-3]}: {len(f)} frames, diff min/med/max {d.min():.2f}/{np.median(d):.2f}/{d.max():.2f}, spikes {sp}')
if len(sys.argv) > 2:
    g = frames(sys.argv[2]); print(f'  seam to next: {np.abs(g[0] - f[-1]).mean():.2f} (inside-clip median {np.median(d):.2f})')

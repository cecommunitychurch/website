"""Composite the Design A welcome loop into a seamless MP4.

    make_loop.py <layer dir> <out.mp4> main|quiet

Reads 1920x1080 RGBA layers (loop-<scene>.png) shot from templates/loop.html and
redraws Design A's background each frame, with its rust and sage glows drifting
slowly on a cycle that matches the loop length, so the last frame runs into the first.

Motion is kept slow for a room that is watching the screen for a long time:
no flashing, no zooms, scenes fade over most of a second and rise only a few pixels.
"""
import math
import os
import subprocess
import sys

import cv2
import numpy as np

W, H, FPS = 1920, 1080, 25
FADE, RISE = 0.9, 12  # seconds, pixels
PLANS = {
    # (scene, seconds); Welcome is the longest because it is what most people see on arrival
    'main': [('welcome', 16), ('newhere', 12), ('week', 12)],
    'quiet': [('quiet', 40)],
}
START = 2.0  # begin inside Welcome, fully faded in, so the first frame is a usable still

def bgr(h):
    """CSS hex colour in OpenCV's blue-green-red order, which is what the layers and encoder use."""
    return np.array([int(h[i:i + 2], 16) for i in (5, 3, 1)], np.float32)

INKS = [bgr('#1a1714'), bgr('#111111'), bgr('#1c1810')]
RUST, SAGE = bgr('#d8613c'), bgr('#b1c5a4')

# background is computed small and scaled up: it is all soft gradients
bw, bh = 480, 270
ys, xs = np.mgrid[0:bh, 0:bw].astype(np.float32) + .5

# linear-gradient(160deg, ...): CSS angles run clockwise from "to top"
ang = math.radians(160)
dx, dy = math.sin(ang), -math.cos(ang)
span = abs(bw * dx) + abs(bh * dy)
p = np.clip(((xs - bw / 2) * dx + (ys - bh / 2) * dy) / span + .5, 0, 1)[..., None]
BASE = np.where(p < .5, INKS[0] + (INKS[1] - INKS[0]) * (p / .5), INKS[1] + (INKS[2] - INKS[1]) * ((p - .5) / .5))


def glow(img, colour, alpha, cx, cy, rx, ry, stop):
    """CSS radial-gradient(ellipse rx ry at cx cy, colour/alpha, transparent stop)."""
    d = np.sqrt(((xs - cx * bw) / (rx * bw)) ** 2 + ((ys - cy * bh) / (ry * bh)) ** 2)
    a = (alpha * np.clip(1 - d / stop, 0, 1))[..., None]
    return img * (1 - a) + colour * a


def background(phase):
    c, s = math.cos(phase), math.sin(phase)
    img = glow(BASE, SAGE, .12 * (1 + .15 * math.sin(2 * phase)), .72 - .06 * c, .30 - .05 * s, .6, .8, .6)
    img = glow(img, RUST, .18 * (1 + .15 * math.cos(2 * phase)), .30 + .06 * c, .55 + .05 * s, .8, .6, .7)
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def load(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im.shape[:2] != (H, W):  # device-scale rounding can add a pixel
        im = cv2.resize(im[:H, :W], (W, H), interpolation=cv2.INTER_AREA)
    return im[..., :3].astype(np.float32), im[..., 3:].astype(np.float32) / 255


def over(img, layer, k=1.0, shift=0.0):
    rgb, a = layer
    if shift:
        m = np.float32([[1, 0, 0], [0, 1, shift]])
        rgb = cv2.warpAffine(rgb, m, (W, H), flags=cv2.INTER_LINEAR)
        a = cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    a = a * k
    return img * (1 - a) + rgb * a


def main():
    src, out, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    plan = PLANS[mode]
    total = sum(d for _, d in plan)
    layers = {n: load(os.path.join(src, f'loop-{n}.png')) for n, _ in plan}
    frame = None if mode == 'quiet' else load(os.path.join(src, 'loop-frame.png'))

    # fixed dither, so 8-bit H.264 does not band the dark gradient into rings
    rng = np.random.default_rng(7)
    dither = (rng.random((H, W, 1), np.float32) - rng.random((H, W, 1), np.float32)) * 1.2

    enc = subprocess.Popen([
        'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
        '-profile:v', 'high', '-level', '4.1', '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-movflags', '+faststart', out], stdin=subprocess.PIPE)

    n = total * FPS
    for i in range(n):
        t = (START + i / FPS) % total
        img = background(2 * math.pi * t / total)
        if frame:
            img = over(img, frame)
        at = 0.0
        for name, dur in plan:
            local = t - at
            # a scene's fade-out wraps round to the start of the loop for the first scene
            if local < 0:
                local += total
            if 0 <= local < dur:
                k_in = smooth(local / FADE) if len(plan) > 1 else 1.0
                k_out = smooth((dur - local) / FADE) if len(plan) > 1 else 1.0
                rise = RISE * (1 - k_in) if k_in < 1 else 0.0
                img = over(img, layers[name], min(k_in, k_out), rise)
            at += dur
        img += dither
        enc.stdin.write(np.clip(img + .5, 0, 255).astype(np.uint8).tobytes())
        if i % (FPS * 5) == 0:
            print(f'  {mode}: {i // FPS}s of {total}s', flush=True)
    enc.stdin.close()
    if enc.wait():
        sys.exit('ffmpeg failed')


if __name__ == '__main__':
    main()

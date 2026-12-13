"""Derived images the slide templates load, written into the current directory.

Run from the build directory after clean_photo.py and grade_photo.py:
    python make_assets.py <repo images dir>

Needs clean.png and dusk.png in the current directory.
"""
import shutil
import sys

import cv2
import numpy as np
import segno

images = sys.argv[1]

# Daytime photo: undo most of the white wash baked into the old slide.
im = cv2.imread('clean.png').astype(np.float32) / 255
im = np.clip((im - 0.38) / 0.62, 0, 1) * 0.9 + 0.1
cv2.imwrite('day.png', (im * 255).astype(np.uint8))

# Street crops for the framed photo in Design B (day, and dusk for Christmas).
cv2.imwrite('street-crop.png', cv2.imread('day.png')[372:792, 330:1150])
cv2.imwrite('dusk-crop.png', cv2.imread('dusk.png')[372:792, 330:1150])


def recolour(src, bgr, out):
    """Single-colour copy of a logo; alpha comes from how far each pixel is from white."""
    lg = cv2.imread(src, cv2.IMREAD_UNCHANGED)
    a = np.clip((255 - lg[..., :3].astype(np.float32).min(axis=2)) / 70, 0, 1)
    if lg.shape[2] == 4:
        a = a * (lg[..., 3] / 255.0)
    res = np.zeros((*a.shape, 4), np.uint8)
    res[..., :3] = bgr
    res[..., 3] = (a * 255).astype(np.uint8)
    cv2.imwrite(out, res)


CREAM = (0xd6, 0xea, 0xf3)  # #f3ead6 in BGR
INK = (0x11, 0x11, 0x11)    # #111111
recolour(f'{images}/emblem.webp', CREAM, 'emblem-cream.png')
recolour(f'{images}/logo-wide.png', CREAM, 'logo-wide-cream.png')
recolour(f'{images}/logo-wide.png', INK, 'logo-wide-ink.png')
shutil.copy(f'{images}/emblem.webp', 'emblem.webp')

# QR code to the website: version 3 (29x29 modules), dark modules, transparent light.
segno.make('https://cecommunitychurch.com', error='m').save(
    'qr.svg', scale=10, border=0, dark='#111111', light=None)

#!/usr/bin/env python3
"""Crop the close-up photo down to two eyes that come out of the dark -> eyes.jpg

    python3 make-eyes.py photo [out.jpg] [NAME=value ...]

Needs pillow, numpy, scipy and opencv-python-headless. The original photo is
not kept in the repository; eyes.jpg is.

The cat lies on its side in the photo, so the frame is turned until the eyes
are level. Everything except the irises is taken to a hard, grainy black and
white with bone-coloured lights. The picture is then burnt into the card: it
fades to the card's own black towards the top and dims towards both ends,
while its lower edge stays hard and bright for the codename that sits on it.
The irises are mapped from olive onto a ramp of Enlightened green and are the
only colour in the picture. Three small things are retouched: the two nostrils,
which would sit as dark spots on the lower edge, and a light fleck on the
bridge of the nose.

Any constant below can be overridden for a trial run, e.g. GRAIN=0.05.
"""
import ast
import io
import sys

import cv2
import numpy as np
from PIL import Image, ImageCms, ImageOps
from scipy import ndimage as ndi

# ---- the picture on the card (mm; card y = 0 is the trimmed card's top edge) --
BAND_TOP = -3.0            # card y of the picture's top edge (-3 = the page edge)
BAND_BOTTOM = 44.0         # card y of its hard lower edge
BAND_W = 69.0              # full bleed width
EYE_Y = 21.9               # card y of the eye line
EYE_GAP_MM = 37.5          # distance between the pupils on the card
OUT_W = 2040               # px (about 750 ppi)

# ---- grade: black and white ---------------------------------------------------
BLACK, WHITE = 0.07, 0.93  # input levels
GAMMA = 1.5                # > 1 darkens the mid-tones ...
GAMMA_LOW = 1.0            # ... except along the lower edge, which keeps this gamma;
GAMMA_LOW_MM = 16.0        # the change starts this far above the edge and is done 0.2 x this far above it
CLARITY = 0.35             # local contrast: unsharp mask, radius 1.2 mm
BITE = 0.6                 # fine contrast: unsharp mask, radius 0.2 mm
DODGE = 0.6                # how far the light is evened out along the lower edge (0 = not, 1 = fully) ...
DODGE_MM = 16.0            # ... in the lowest DODGE_MM mm, where the codename lies on the picture
DODGE_R = 5.0              # mm; only unevenness broader than this is touched
NIGHT = (0x0B, 0x0E, 0x0C)   # the card's black; the burn fades to this
SHADOW = (0x0B, 0x0E, 0x0C)  # the picture's blacks
BONE = (0xEC, 0xEA, 0xE0)    # the picture's whites: the bone of the type on the card
# Retouched spots: page x, card y, radius in mm. The two nostrils, which would sit on the lower edge ...
SPOTS = ((25.4, 43.8, 1.8), (40.7, 43.7, 1.8))
# ... and a light fleck between the eyes, which the hard grade would turn into a pinhole.
LIGHT_SPOTS = ((38.36, 32.32, 1.1),)

# ---- burn: what is left of the picture, as a multiplier towards NIGHT -----------
FADE_Y0 = 3.0              # card y at and above which nothing is left (the multiplier is FADE_FLOOR);
FADE_Y1 = 28.0             # card y where the fade has risen to FADE_MID. Both on average: see FADE_ARCH
FADE_FLOOR = 0.0
FADE_MID = 0.80            # the eyes sit in this half-light
FADE_POW = 1.3             # > 1 keeps the top darker for longer
FADE_ARCH = 5.0            # mm by which the fade sits higher in the middle of the card than at its sides
LIFT_Y0 = 26.0             # from here the multiplier climbs on from FADE_MID ...
LIFT_Y1 = 42.0             # ... to 1 here: the picture is brightest along its lower edge
END_MULT = 0.62            # multiplier at the left and right page edges ...
END_MM = 15.0              # ... rising to 1 this far in
END_LIFT = 8.0             # the ends are not dimmed in the lowest END_LIFT mm (0 = dimmed all the way down)
BURN_HARD = 0.7            # the picture also gets harder as it fades: gamma x (1 + BURN_HARD x (1 - multiplier))

# ---- irises -------------------------------------------------------------------
IRIS_PCT = (2, 99)         # each iris' own value range, as percentiles, is laid onto IRIS_RAMP
IRIS_RAMP = [(0.00, (0x0B, 0x0E, 0x0C)),     # the pupil: the card's black, no tint
             (0.18, (0x06, 0x2C, 0x0D)),
             (0.50, (0x05, 0x8E, 0x10)),
             (0.80, (0x03, 0xDC, 0x03)),     # Enlightened green
             (1.00, (0x6A, 0xEA, 0x5C))]     # the lit crescent: lighter, but still a green
IRIS_GAMMA = 1.45          # > 1 keeps the shaded side of the iris deep
IRIS_FEATHER = 0.15        # mm of blur on the iris' edge
IRIS_FIT = 0.95            # scale of the ellipse fitted to the iris (smaller keeps the green off the lid margin)
IRIS_LIMB = 0.1            # the iris darkens to this share of its value at its very edge ...
IRIS_LIMB_MM = 1.0         # ... over this distance: a dark limbal ring, and no pale fringe
IRIS_UNBURN = 1.0          # 1 = the irises ignore the burn, 0 = they are burnt like the fur
SPEC_GROW = 0.14           # mm by which the catch-light is grown ...
SPEC_SOFT = 0.10           # ... and the blur on its edge

# ---- grain ----------------------------------------------------------------------
GRAIN = 0.035              # standard deviation of the grain in the mid-tones
GRAIN_PX = (1.1, 2.4)      # blur radii of the fine and the coarse grain
GRAIN_COARSE = 0.4         # share of the coarse grain
QUALITY = 95               # JPEG quality (an output name ending in .png is saved as PNG instead)

args = []
for a in sys.argv[1:]:
    name, eq, value = a.partition("=")
    if eq and name.isidentifier():                    # NAME=value: a constant for this run
        if not name.isupper() or name not in globals():
            sys.exit("unknown constant " + name)
        try:
            globals()[name] = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            sys.exit("cannot read the value of %s: %s" % (name, value))
    else:
        args.append(a)
if not args:
    sys.exit("usage: python3 make-eyes.py photo [out.jpg] [NAME=value ...]")
photo = args[0]
out = args[1] if len(args) > 1 else "eyes.jpg"

BAND_H = BAND_BOTTOM - BAND_TOP
PX = OUT_W / BAND_W                                   # px per mm
out_h = round(BAND_H * PX)
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def disc(mm):
    r = max(1, int(round(mm * PX)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def part_at(mask, x, y):
    """The connected part of mask that holds (or lies nearest to) the point."""
    lab, _ = ndi.label(mask)
    i, j = int(round(y)), int(round(x))
    if lab[i, j] == 0:
        idx = ndi.distance_transform_edt(lab == 0, return_distances=False, return_indices=True)
        i, j = idx[0][i, j], idx[1][i, j]
    return lab == lab[i, j]


# ---- photo: upright, sRGB, no metadata --------------------------------------
im = ImageOps.exif_transpose(Image.open(photo))
icc = im.info.get("icc_profile")
if icc:
    im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                   ImageCms.createProfile("sRGB"), outputMode="RGB")
rgb = np.asarray(im.convert("RGB")).astype(np.float32) / 255
H, W = rgb.shape[:2]

# ---- find the pupils: the two large dark discs ------------------------------
lum = cv2.GaussianBlur(rgb @ LUM, (0, 0), 6)
dark = (lum < 0.22).astype(np.uint8)
n, labels, stats, cent = cv2.connectedComponentsWithStats(dark, connectivity=8)
blobs = []
for i in range(1, n):
    x, y, bw_, bh_, area = stats[i]
    touches_frame = x == 0 or y == 0 or x + bw_ == W or y + bh_ == H
    roundish = 0.45 < bw_ / bh_ < 2.2 and area > 0.5 * bw_ * bh_
    if not touches_frame and roundish and area > 20000:
        blobs.append((area, cent[i]))
blobs.sort(key=lambda b: -b[0])
p1, p2 = sorted((b[1] for b in blobs[:2]), key=lambda c: c[0])
mid = (p1 + p2) / 2
gap = float(np.hypot(*(p2 - p1)))
angle = float(np.degrees(np.arctan2(p2[1] - p1[1], p2[0] - p1[0])))
print("pupils at (%.0f, %.0f) and (%.0f, %.0f): %.0f px apart, tilted %.1f deg" % (*p1, *p2, gap, angle))

# ---- turn, scale and crop in one warp ---------------------------------------
eye_row = (EYE_Y - BAND_TOP) * PX
scale = (EYE_GAP_MM * PX) / gap
M = cv2.getRotationMatrix2D((float(mid[0]), float(mid[1])), angle, scale)
M[0, 2] += OUT_W / 2 - mid[0]
M[1, 2] += eye_row - mid[1]
# Fur mirrored across the frame edge fills the small corners the turn uncovers.
band = cv2.warpAffine(rgb, M, (OUT_W, out_h), flags=cv2.INTER_LINEAR if scale < 1 else cv2.INTER_CUBIC,
                      borderMode=cv2.BORDER_REFLECT_101)
band = np.clip(band, 0, 1)

# ---- calm the phone's noise reduction before grading -------------------------
band = cv2.bilateralFilter(band, d=0, sigmaColor=0.045, sigmaSpace=3.0)

hsv = cv2.cvtColor(band, cv2.COLOR_RGB2HSV)          # H 0..360, S and V 0..1
hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
yy, xx = np.mgrid[0:out_h, 0:OUT_W].astype(np.float32)
y_mm = BAND_TOP + (yy + 0.5) / PX                     # card coordinates of every pixel
x_mm = (xx + 0.5) / PX                                # from the left page edge
ex = OUT_W / 2 + np.array([-0.5, 0.5]) * EYE_GAP_MM * PX

# ---- where the irises are ------------------------------------------------------
# The eye is the saturated or dark disc around the pupil, and the iris is the
# ellipse that fits the olive part of it. Inside that ellipse everything takes
# colour by its own value: the pupil stays black, the ring turns deep green and
# the lit side of the ring turns bright.
keep = np.zeros((out_h, OUT_W), np.float32)
iris_t = np.zeros((out_h, OUT_W), np.float32)
eyes = np.zeros((out_h, OUT_W), np.float32)
olive = np.clip((hue - 18) / 14, 0, 1) * np.clip((140 - hue) / 30, 0, 1) * np.clip((sat - 0.13) / 0.10, 0, 1)
for x in ex:
    d = np.hypot(xx - x, yy - eye_row) / PX
    eye = ((((sat > 0.17) & (val < 0.78)) | (val < 0.30)) & (d < 11.5)).astype(np.uint8)
    eye = cv2.morphologyEx(eye, cv2.MORPH_CLOSE, disc(0.35))
    eye = ndi.binary_fill_holes(eye > 0).astype(np.uint8)
    eye = cv2.morphologyEx(eye, cv2.MORPH_OPEN, disc(0.9))
    eye = part_at(eye > 0, x, eye_row)
    ring = eye & (olive > 0.5)
    pts = cv2.findNonZero(ring.astype(np.uint8))
    (cx, cy), (ea, eb), rot = cv2.fitEllipse(cv2.convexHull(pts))
    ell = np.zeros((out_h, OUT_W), np.uint8)
    cv2.ellipse(ell, ((cx, cy), (ea * IRIS_FIT, eb * IRIS_FIT), rot), 1, -1)
    this = cv2.GaussianBlur((eye & (ell > 0)).astype(np.float32), (0, 0), IRIS_FEATHER * PX)
    eyes += this
    this *= np.clip((sat - 0.07) / 0.08, 0, 1)            # light fur and lashes inside the ellipse stay grey
    lo, hi = np.percentile(val[ring], IRIS_PCT)
    print("iris at x = %.1f mm: %.1f x %.1f mm, value %.2f .. %.2f" % (cx / PX, ea / PX, eb / PX, lo, hi))
    limb = smooth(ndi.distance_transform_edt(eye & (ell > 0)) / (IRIS_LIMB_MM * PX))
    iris_t += (this > 0) * np.clip((val - lo) / (hi - lo), 0, 1) * (IRIS_LIMB + (1 - IRIS_LIMB) * limb)
    keep += this
iris_t = cv2.GaussianBlur(iris_t, (0, 0), 0.06 * PX) ** IRIS_GAMMA
stops = np.array([s for s, _ in IRIS_RAMP], np.float32)
cols = np.array([c for _, c in IRIS_RAMP], np.float32) / 255
iris = np.dstack([np.interp(iris_t, stops, cols[:, c]) for c in range(3)]).astype(np.float32)

# ---- the burn: how much of the picture is left at every point ---------------------
u = (x_mm - BAND_W / 2) / (BAND_W / 2)
y_eff = y_mm + FADE_ARCH * (1 - u * u) - FADE_ARCH / 2
m_v = FADE_FLOOR + (FADE_MID - FADE_FLOOR) * smooth((y_eff - FADE_Y0) / (FADE_Y1 - FADE_Y0)) ** FADE_POW
m_v = m_v + (1 - FADE_MID) * smooth((y_mm - LIFT_Y0) / (LIFT_Y1 - LIFT_Y0))
m_h = END_MULT + (1 - END_MULT) * smooth(np.minimum(x_mm, BAND_W - x_mm) / END_MM)
if END_LIFT:
    m_h = m_h + (1 - m_h) * smooth((y_mm - (BAND_BOTTOM - 2 * END_LIFT)) / END_LIFT)
burn = (m_v * m_h)[..., None]

# ---- black and white: hard, with bone-coloured lights -------------------------
grey = band @ LUM
grey = np.clip((grey - BLACK) / (WHITE - BLACK), 0, 1)
for sx, sy, sr, sign in [(*s, -1) for s in SPOTS] + [(*s, 1) for s in LIGHT_SPOTS]:
    # paint out what is darker (or lighter) than the fur around the spot, with that fur
    d = np.hypot(x_mm - sx, y_mm - sy) / sr
    around = float(np.median(grey[(d > 1) & (d < 1.6)]))
    off = (grey < around - 0.06) if sign < 0 else (grey > around + 0.05)
    m = cv2.dilate(((d < 1) & off).astype(np.uint8), disc(0.25)).astype(np.float32)
    fill = cv2.GaussianBlur(grey * (1 - m), (0, 0), 0.6 * PX) / np.maximum(cv2.GaussianBlur(1 - m, (0, 0), 0.6 * PX), 1e-3)
    grey = grey + (fill - grey) * np.clip(cv2.GaussianBlur(m, (0, 0), 4) * 1.6, 0, 1)
if DODGE:
    # A darkroom dodge: one cheek is in shade, and the codename needs light under all of it.
    broad = cv2.GaussianBlur(grey, (0, 0), DODGE_R * PX)
    ref = np.percentile(broad[y_mm > BAND_BOTTOM - DODGE_MM / 2], 85)
    lift = np.clip(ref / np.maximum(broad, 0.05), 1, 2) ** DODGE
    grey = grey * (1 + (lift - 1) * smooth((y_mm - (BAND_BOTTOM - DODGE_MM)) / (0.6 * DODGE_MM)))
if CLARITY:
    grey = grey + CLARITY * (grey - cv2.GaussianBlur(grey, (0, 0), 1.2 * PX))
if BITE:
    grey = grey + BITE * (grey - cv2.GaussianBlur(grey, (0, 0), 0.2 * PX))
grey = np.clip(grey, 0, 1)
gamma = GAMMA + (GAMMA_LOW - GAMMA) * smooth((y_mm - (BAND_BOTTOM - GAMMA_LOW_MM)) / (0.8 * GAMMA_LOW_MM))
grey = grey ** (gamma * (1 + BURN_HARD * (1 - burn[..., 0])))
shadow, bone, night = (np.array(c, np.float32) / 255 for c in (SHADOW, BONE, NIGHT))
bw = shadow + (bone - shadow) * grey[..., None]

# ---- burn the picture into the card ---------------------------------------------
k = keep[..., None]
res = night + (bw - night) * burn
iris_burn = burn + (1 - burn) * IRIS_UNBURN
res = res * (1 - k) + (night + (iris - night) * iris_burn) * k
# The catch-light is the one thing that may be whiter than bone.
spec = np.clip((val - 0.80) / 0.12, 0, 1) * np.clip((0.25 - sat) / 0.15, 0, 1) * (eyes > 0.5)
# Slightly larger than in the photo and soft-edged: the sharpening above leaves
# a dark ring around so bright a spot, and this covers it.
spec = cv2.dilate(spec.astype(np.float32), disc(SPEC_GROW))
spec = np.clip(cv2.GaussianBlur(spec, (0, 0), SPEC_SOFT * PX) * 1.25, 0, 1)
res = res + (1 - res) * spec[..., None]
res = np.clip(res, 0, 1)

# ---- grain: strongest in the mid-tones, gone where the picture is gone ----------
rng = np.random.default_rng(4472)


def grain(radius):
    g = cv2.GaussianBlur(rng.standard_normal((out_h, OUT_W)).astype(np.float32), (0, 0), radius)
    return g / g.std()


noise = (1 - GRAIN_COARSE) * grain(GRAIN_PX[0]) + GRAIN_COARSE * grain(GRAIN_PX[1])
noise /= noise.std()
l = res @ LUM
amount = GRAIN * (0.25 + 0.75 * np.sqrt(np.clip(4 * l * (1 - l), 0, 1))) * np.clip(burn[..., 0] * 1.6, 0, 1)
res = res + (noise * amount)[..., None]
# One level of plain noise keeps the long fade from banding in 8 bit.
res = res + rng.uniform(-0.5, 0.5, (out_h, OUT_W, 1)).astype(np.float32) / 255
res = np.clip(res, 0, 1)

img = Image.fromarray((res * 255 + 0.5).astype(np.uint8), "RGB")
if out.lower().endswith(".png"):
    img.save(out, optimize=True)
else:
    img.save(out, quality=QUALITY, subsampling=0)
print("wrote %s  %dx%d  (%.0f x %.0f mm on the card, top edge at y = %g)" % (out, OUT_W, out_h, BAND_W, BAND_H, BAND_TOP))

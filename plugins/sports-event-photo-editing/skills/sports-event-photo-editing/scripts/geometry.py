"""Crop and straightening maths, shared by the contact sheets and the XMP writer.

A crop is (x0, y0, x1, y1, angle): percentages of the photo AS DISPLAYED (portrait photos
upright) and Lightroom's CropAngle in degrees. Lightroom itself stores the crop in the
coordinates of the unrotated sensor image, which is why the EXIF orientation matters here.
"""
from math import cos, radians, sin

from PIL import Image


def rotated_rect(crop, w, h):
    """Centre and size in pixels, shrunk and moved until all four corners are inside the photo."""
    x0, y0, x1, y1, angle = crop
    cx, cy = (x0 + x1) / 200 * w, (y0 + y1) / 200 * h
    cw, ch = (x1 - x0) / 100 * w, (y1 - y0) / 100 * h
    c, s = abs(cos(radians(angle))), abs(sin(radians(angle)))
    q = min(1, w / (cw * c + ch * s), h / (cw * s + ch * c))
    cw, ch = cw * q, ch * q
    ex, ey = (cw * c + ch * s) / 2, (cw * s + ch * c) / 2
    return min(max(cx, ex), w - ex), min(max(cy, ey), h - ey), cw, ch


def corners(crop, w, h):
    """Top-left, top-right, bottom-right, bottom-left of the rotated crop, in pixels."""
    cx, cy, cw, ch = rotated_rect(crop, w, h)
    c, s = cos(radians(crop[4])), sin(radians(crop[4]))
    return [(cx + c * x - s * y, cy + s * x + c * y)
            for x, y in ((-cw / 2, -ch / 2), (cw / 2, -ch / 2), (cw / 2, ch / 2), (-cw / 2, ch / 2))]


def lightroom_fields(crop, w, h, orientation):
    """crs: fields for a crop. w and h are the displayed size; only their ratio matters."""
    x0, y0, x1, y1, angle = crop
    if not angle and x0 <= 0 and y0 <= 0 and x1 >= 100 and y1 >= 100:
        return {"HasCrop": "False", "PerspectiveUpright": "0"}
    if orientation not in (1, 3, 6, 8):
        raise ValueError("mirrored orientation %s: crop this photo by hand" % orientation)
    pts = corners(crop, w, h)
    sw, sh = w, h
    if orientation == 6:
        pts, sw, sh = [(y, w - x) for x, y in pts], h, w
    elif orientation == 8:
        pts, sw, sh = [(h - y, x) for x, y in pts], h, w
    elif orientation == 3:
        pts = [(w - x, h - y) for x, y in pts]
    tl, br = min(pts, key=sum), max(pts, key=sum)

    def part(v, full):
        return "%.6f" % min(1, max(0, v / full))

    return {"CropLeft": part(tl[0], sw), "CropTop": part(tl[1], sh), "CropRight": part(br[0], sw),
            "CropBottom": part(br[1], sh), "CropAngle": "%.4f" % angle, "HasCrop": "True",
            "CropConstrainToWarp": "0", "PerspectiveUpright": "0"}


def render(im, crop):
    """The cropped and straightened photo, from an upright image."""
    p = corners(crop, im.width, im.height)
    _, _, w, h = rotated_rect(crop, im.width, im.height)
    return im.transform((max(1, round(w)), max(1, round(h))), Image.QUAD,
                        (*p[0], *p[3], *p[2], *p[1]), Image.BICUBIC)

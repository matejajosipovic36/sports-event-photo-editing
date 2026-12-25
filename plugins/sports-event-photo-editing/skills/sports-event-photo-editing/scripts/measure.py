"""Measure colour and brightness of the same things in every exported photo.

    python3 measure.py WORK_DIR EXPORT_DIR --out proof1.tsv      measure a proof export
    python3 measure.py WORK_DIR EXPORT_DIR --point DSC0123 40 85 Lab value at 40% from left, 85% from top

White balance cannot be judged photo by photo from memory: the eye adapts. What works is to
pick a few things that look the same in reality all evening (a white shirt, the floor, a wall)
and to measure them in every photo.

What to measure is in references.json in the work folder. Without one, a general white and a
general floor are written there as a start. Use --point on several photos to find the Lab
ranges in your hall, then edit the file:

  "white": {"L": [62, 97], "a": [-14, 18], "b": [-14, 34],    accepted colours
            "region": [0, 0, 100, 100],                       part of the photo in %
            "near": {"a": [28, 127], "L": [8, 60]},           only close to this colour (optional)
            "min_share": 0.0008,                              smallest share of the photo
            "trust_b": 5, "trust_a": 2,                       spread to expect; smaller = trusted more
            "target_L": 80.5, "L_per_ev": 14, "L_weight": 0.7}  brightness target (optional)

"near" is what makes white reliable: white next to the team's own strong colour is the shirt,
while white anywhere may be a lamp, an advert or a wall. Lab: b above 0 is yellow and below is
blue, a above 0 is magenta and below is green.
"""
import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageChops, ImageCms, ImageFilter

from job import Job, find_key, key_of, list_photos, write_text

START = {
    "white": {"L": [66, 97], "a": [-12, 14], "b": [-12, 24], "region": [0, 15, 100, 95], "min_share": 0.004,
              "trust_b": 6, "trust_a": 2.5},
    "floor": {"L": [35, 97], "a": [-40, 30], "b": [-20, 50], "region": [0, 80, 100, 100], "min_share": 0.03,
              "trust_b": 4, "trust_a": 2.5},
}
TO_LAB = ImageCms.buildTransform(ImageCms.createProfile("sRGB"), ImageCms.createProfile("LAB"), "RGB", "LAB")
SIGNED = ImageCms.applyTransform(Image.new("RGB", (1, 1), (255, 200, 0)), TO_LAB).getpixel((0, 0))[2] < 128


def lab_channels(path, side):
    """L 0-255, a and b shifted by 128, from an upright sRGB image."""
    im = Image.open(path)
    im = im.convert("RGB")
    im.thumbnail((side, side))
    ch = ImageCms.applyTransform(im, TO_LAB).split()
    if SIGNED:  # some Pillow versions store a and b as signed bytes
        shift = [(i + 128) % 256 for i in range(256)]
        ch = (ch[0], ch[1].point(shift), ch[2].point(shift))
    return ch


def between(channel, lo, hi):
    return channel.point([255 if lo <= i <= hi else 0 for i in range(256)])


def colour_mask(lab, spec):
    L, a, b = lab
    mask = Image.new("L", L.size, 255)
    for ch, name in ((L, "L"), (a, "a"), (b, "b")):
        if name in spec:
            lo, hi = spec[name]
            lo, hi = (lo * 2.55, hi * 2.55) if name == "L" else (lo + 128, hi + 128)
            mask = ImageChops.multiply(mask, between(ch, lo, hi))
    return mask


def median(hist):
    total, run = sum(hist), 0
    for i, v in enumerate(hist):
        run += v
        if run * 2 >= total:
            return i
    return 0


def sample(lab, spec):
    L, a, b = lab
    w, h = L.size
    mask = colour_mask(lab, spec)
    if "near" in spec:
        zone = colour_mask(lab, spec["near"]).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(21))
        mask = ImageChops.multiply(mask, zone)
    if "region" in spec:
        x0, y0, x1, y1 = spec["region"]
        box = (int(x0 * w / 100), int(y0 * h / 100), int(x1 * w / 100), int(y1 * h / 100))
        part = Image.new("L", (w, h), 0)
        part.paste(mask.crop(box), box)
        mask = part
    mask = mask.filter(ImageFilter.MinFilter(3)).point(lambda v: 255 if v > 127 else 0)
    n = mask.histogram()[255]
    if n < max(60, spec.get("min_share", 0.002) * w * h):
        return None
    return (round(median(L.histogram(mask)) / 2.55, 1), median(a.histogram(mask)) - 128,
            median(b.histogram(mask)) - 128)


def one(args):
    path, refs = args
    lab = lab_channels(path, 800)
    hist = lab[0].histogram()
    row = [key_of(path)]
    for spec in refs.values():
        s = sample(lab, spec)
        row += list(s) if s else ["", "", ""]
    return row + [round(100 * sum(hist[250:]) / sum(hist), 2), round(median(hist) / 2.55, 1)]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("export_dir")
    p.add_argument("--out", default="proof.tsv")
    p.add_argument("--point", nargs=3, metavar=("KEY", "X", "Y"))
    p.add_argument("--jobs", type=int, default=max(1, min(5, (os.cpu_count() or 2) - 1)))
    a = p.parse_args()
    job = Job(a.work_dir)
    files = {key_of(f): f for f in list_photos(a.export_dir)}
    if not files:
        sys.exit("No photos in " + a.export_dir)
    if a.point:
        L, A, B = lab_channels(files[find_key(a.point[0], files)], 1600)
        x, y = float(a.point[1]) / 100 * L.width, float(a.point[2]) / 100 * L.height
        box = tuple(int(v) for v in (x - 8, y - 8, x + 8, y + 8))
        print("L %.0f  a %+d  b %+d" % (median(L.crop(box).histogram()) / 2.55,
                                        median(A.crop(box).histogram()) - 128, median(B.crop(box).histogram()) - 128))
        return
    refs = job.load("references.json")
    if not refs:
        refs = START
        job.save("references.json", refs)
        print("Wrote a starting references.json. Adjust it to this hall before trusting the numbers.")
    with ProcessPoolExecutor(a.jobs) as ex:
        rows = sorted(ex.map(one, [(f, refs) for f in files.values()], chunksize=8), key=lambda r: r[0])
    cols = ["key"] + ["%s_%s" % (n, c) for n in refs for c in "Lab"] + ["clipped", "median_L"]
    write_text(job.path(a.out), "\n".join("\t".join(map(str, r)) for r in [cols] + rows) + "\n")
    print("%d photos -> %s" % (len(rows), a.out))
    print("%-12s %5s  %s" % ("", "found", "min  10%  25%  50%  75%  90%  max"))
    for i, c in enumerate(cols[1:], 1):
        v = sorted(r[i] for r in rows if r[i] != "")
        if v:
            print("%-12s %5d  %s" % (c, len(v), "  ".join("%g" % v[int(q * (len(v) - 1))]
                                                          for q in (0, .1, .25, .5, .75, .9, 1))))
        else:
            print("%-12s     0" % c)


if __name__ == "__main__":
    main()

"""Make a JPEG preview of every photo and an index with time, camera, exposure and sharpness.

    python3 previews.py WORK_DIR [--size 2400] [--jobs 4] [--develop]

Only reads the originals. It can be stopped and started again; finished previews are kept.
The preview comes from the JPEG that the camera stored inside the RAW file, which is much
faster than developing the RAW. Some cameras store only a small one (about 1600 px): enough for
choosing and cropping, weak for judging focus. On a Mac, --develop makes larger previews with
the built-in `sips`, roughly 4 photos a second.
"""
import argparse
import io
import mmap
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageFilter, ImageStat

from job import INDEX_COLS, RAW_EXT, Job, key_of, list_photos, open_upright, write_tsv

EXIF_TAGS = {33434: "shutter", 33437: "aperture", 34855: "iso", 36867: "time", 37386: "focal"}
LAPLACE = ImageFilter.Kernel((3, 3), (-1, -1, -1, -1, 8, -1, -1, -1, -1), 1, 0)


def tiff_exif(buf):
    """Orientation, camera and exposure from a TIFF-based RAW (ARW, CR2, NEF, DNG, ORF, RW2, PEF)."""
    if buf[:2] not in (b"II", b"MM"):
        return {}
    e = "<" if buf[:2] == b"II" else ">"
    size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}
    out = {}

    def value(kind, count, raw_pos):
        n = size.get(kind, 0) * count
        pos = raw_pos if n <= 4 else struct.unpack(e + "I", buf[raw_pos:raw_pos + 4])[0]
        if kind == 2:
            return bytes(buf[pos:pos + count]).split(b"\0")[0].decode("latin1").strip()
        if kind == 3:
            return struct.unpack(e + "H", buf[pos:pos + 2])[0]
        if kind == 4:
            return struct.unpack(e + "I", buf[pos:pos + 4])[0]
        if kind == 5:
            a, b = struct.unpack(e + "II", buf[pos:pos + 8])
            return a / b if b else 0
        return None

    def ifd(pos, wanted):
        n = struct.unpack(e + "H", buf[pos:pos + 2])[0]
        for i in range(min(n, 400)):
            p = pos + 2 + 12 * i
            tag, kind, count = struct.unpack(e + "HHI", buf[p:p + 8])
            if tag in wanted:
                out.setdefault(wanted[tag], value(kind, count, p + 8))

    try:
        ifd(struct.unpack(e + "I", buf[4:8])[0],
            {271: "make", 272: "camera", 274: "orientation", 34665: "exif", 306: "modified"})
        if out.get("exif"):
            ifd(out["exif"], EXIF_TAGS)
    except (struct.error, IndexError, UnicodeDecodeError):
        pass
    return out


def jpeg_exif(im):
    ex = im.getexif()
    sub = ex.get_ifd(0x8769)
    out = {"camera": str(ex.get(272) or "").strip("\0 "), "orientation": ex.get(274)}
    out.update({name: sub.get(tag) for tag, name in EXIF_TAGS.items()})
    out["time"] = out["time"] or ex.get(306)
    return {k: v for k, v in out.items() if v}


def embedded_jpeg(buf, want):
    """The largest readable JPEG inside a RAW file, as an opened image."""
    best, pos = None, buf.find(b"\xff\xd8\xff")
    while pos >= 0:
        try:
            im = Image.open(io.BytesIO(buf[pos:pos + 65536 * 4]))
            if im.format == "JPEG" and im.mode in ("RGB", "L") and (not best or im.width > best[1]):
                best = (pos, im.width)
        except Exception:  # lossless-JPEG raw data and random bytes land here
            pass
        pos = buf.find(b"\xff\xd8\xff", pos + 3)
    if best and best[1] >= want:
        return Image.open(io.BytesIO(buf[best[0]:]))
    return None


def with_sips(path):
    if not shutil.which("sips"):
        return None
    fd, tmp = tempfile.mkstemp(suffix=".jpg")
    os.close(fd)
    try:
        r = subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "90", path, "--out", tmp],
                           capture_output=True)
        if r.returncode or not os.path.getsize(tmp):
            return None
        im = Image.open(tmp)
        im.load()
        return im
    finally:
        os.remove(tmp)


def sharpness(im):
    """Laplacian deviation of the five sharpest tiles. Compare only within one burst or camera:
    noise raises it, and a busy crowd in focus scores high while the player is soft."""
    g = im.convert("L")
    w, h = g.size
    edges = g.filter(LAPLACE)
    tiles = sorted(ImageStat.Stat(edges.crop((x * w // 8, y * h // 8, (x + 1) * w // 8, (y + 1) * h // 8))).stddev[0]
                   for x in range(1, 7) for y in range(1, 7))
    return round(sum(tiles[-5:]) / 5, 1)


def num(v):
    if isinstance(v, (tuple, list)):
        v = v[0] if v else 0
    try:
        return round(float(v), 5)
    except (TypeError, ValueError):
        return 0


def one(args):
    path, out, size, develop = args
    key, meta = key_of(path), {}
    try:
        if os.path.splitext(path)[1].lower() in RAW_EXT:
            with open(path, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as buf:
                meta = tiff_exif(buf)
                im = None if develop or os.path.exists(out) else embedded_jpeg(buf, 1000)
                if im:
                    meta = dict(jpeg_exif(im), **{k: v for k, v in meta.items() if v})
        else:
            im = Image.open(path)
            meta = jpeg_exif(im)
        if not os.path.exists(out):
            if im is None:
                im = with_sips(path)
                if im is None:
                    return key, None, "no usable preview inside the file, and no sips to develop it"
                meta = dict(jpeg_exif(im), **{k: v for k, v in meta.items() if v})
            icc = im.info.get("icc_profile")
            im.draft("RGB", (size, size))
            im = im.convert("RGB")
            im.thumbnail((size, size), Image.LANCZOS)
            ex = Image.Exif()
            ex[274] = int(meta.get("orientation") or 1)
            tmp = out + ".tmp"
            im.save(tmp, "JPEG", quality=85, exif=ex, **({"icc_profile": icc} if icc else {}))
            os.replace(tmp, out)
        up = open_upright(out)
        if not meta.get("time"):
            meta["time"] = ""
        return key, dict(key=key, raw=path, camera=str(meta.get("camera") or "unknown"), time=meta["time"],
                         shutter=num(meta.get("shutter")), aperture=num(meta.get("aperture")),
                         iso=int(num(meta.get("iso"))), focal=num(meta.get("focal")),
                         portrait=int(up.height > up.width), sharp=sharpness(up),
                         bright=round(ImageStat.Stat(up.convert("L")).mean[0], 1)), None
    except Exception as err:
        return key, None, "%s: %s" % (type(err).__name__, err)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("--size", type=int, default=2400)
    p.add_argument("--jobs", type=int, default=max(1, min(6, (os.cpu_count() or 2) - 2)))
    p.add_argument("--develop", action="store_true", help="macOS: develop the RAW instead of using its JPEG")
    p.add_argument("--limit", type=int, help="only the first N photos, to try things out")
    a = p.parse_args()
    job, files = Job(a.work_dir), {}
    for folder in job.cfg["raw_dirs"]:
        for path in list_photos(folder):
            old = files.get(key_of(path))
            if old is None:
                files[key_of(path)] = path
            elif os.path.dirname(old) == os.path.dirname(path):  # RAW+JPEG pair: keep the RAW
                if os.path.splitext(path)[1].lower() in RAW_EXT:
                    files[key_of(path)] = path
            else:
                sys.exit("Two different photos are both called %s:\n  %s\n  %s\nMake one job per card, or ask the "
                         "owner before renaming anything." % (key_of(path), old, path))
    todo = list(files.values())[:a.limit]
    os.makedirs(job.path("previews"), exist_ok=True)
    rows, failed = [], []
    with ProcessPoolExecutor(a.jobs) as ex:
        for n, (key, row, err) in enumerate(ex.map(one, [(f, job.preview(key_of(f)), a.size, a.develop) for f in todo],
                                                   chunksize=4), 1):
            rows.append(row) if row else failed.append((key, err))
            if n % 200 == 0:
                print("%d/%d" % (n, len(todo)), flush=True)
    write_tsv(job.path("index.tsv"), INDEX_COLS, rows)
    print("%d photos in index.tsv" % len(rows))
    cams = {}
    for r in rows:
        cams.setdefault(r["camera"], []).append(r)
    for cam, rs in cams.items():
        t = sorted(r["time"] for r in rs if r["time"])
        print("  %s: %d photos, %s to %s, ISO %d-%d" % (cam, len(rs), t[0] if t else "?", t[-1] if t else "?",
                                                        min(r["iso"] for r in rs), max(r["iso"] for r in rs)))
    if len(cams) > 1:
        print("Several cameras: compare one moment seen by both (scoreboard clock) and set clock_offsets_s in job.json.")
    for key, err in failed:
        print("FAILED", key, err)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

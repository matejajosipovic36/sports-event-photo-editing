"""Shared helpers and job set-up. Every other script imports this file.

    python3 job.py init  WORK_DIR --raw FOLDER [--raw FOLDER2] --name "MATCH"
    python3 job.py doctor WORK_DIR        check files, disk space and tools

A job is one folder (WORK_DIR) that holds everything the scripts produce. The
originals are only ever read. Every photo is identified by its key, which is
the file name without the extension (DSC01234, IMG_0042).

Needs Python 3.9+ and Pillow 9.1+. No numpy, no exiftool.
"""
import argparse
import datetime as dt
import json
import os
import platform
import shutil
import sys

try:
    from PIL import Image, ImageFont, ImageOps
except ImportError:
    sys.exit("Pillow is missing. Install it with:  python3 -m pip install --user pillow")

RAW_EXT = {".arw", ".cr2", ".cr3", ".nef", ".nrw", ".raf", ".orf", ".rw2", ".pef", ".srw", ".dng"}
IMG_EXT = {".jpg", ".jpeg", ".tif", ".tiff", ".png"}
SIDECAR_EXT = RAW_EXT - {".dng"}  # DNG and JPEG keep metadata inside the file

INDEX_COLS = ["key", "raw", "camera", "time", "shutter", "aperture", "iso", "focal",
              "portrait", "sharp", "bright"]

DEFAULT_CONFIG = {
    "name": "MATCH",
    "raw_dirs": [],
    "catalog": "",
    "clock_offsets_s": {},
    "burst_gap_s": 2.0,
    "max_upload_mb": 0,
}


class Job:
    """Paths, config and tables of one job."""

    def __init__(self, work_dir):
        self.dir = os.path.abspath(os.path.expanduser(work_dir))
        path = self.path("job.json")
        if not os.path.exists(path):
            sys.exit("No job.json in %s. Run:  python3 job.py init ..." % self.dir)
        with open(path, encoding="utf8") as f:
            self.cfg = dict(DEFAULT_CONFIG, **json.load(f))

    def path(self, *parts):
        return os.path.join(self.dir, *parts)

    def preview(self, key):
        return self.path("previews", key + ".jpg")

    def index(self):
        """{key: row}, ordered by corrected capture time."""
        rows = read_tsv(self.path("index.tsv"))
        if not rows:
            sys.exit("index.tsv is empty or missing. Run previews.py first.")
        offsets = self.cfg["clock_offsets_s"]
        for r in rows:
            t = parse_time(r["time"])
            r["t"] = t + dt.timedelta(seconds=float(offsets.get(r["camera"], 0))) if t else dt.datetime.min
            r["portrait"] = r["portrait"] == "1"
            for c in ("shutter", "aperture", "iso", "focal", "sharp", "bright"):
                r[c] = to_float(r[c])
        rows.sort(key=lambda r: (r["t"], r["key"]))
        return {r["key"]: r for r in rows}

    def selection(self):
        """{key: row} from selection.tsv: key, status (pick/reserve/reject), stars, note."""
        return {r["key"]: r for r in read_tsv(self.path("selection.tsv"))}

    def picks(self):
        chosen = {k for k, r in self.selection().items() if r.get("status") == "pick"}
        if not chosen:
            sys.exit("selection.tsv has no rows with status 'pick'.")
        return [k for k in self.index() if k in chosen]

    def crops(self):
        """{key: (x0, y0, x1, y1, angle)}; percentages of the photo as displayed."""
        out = {}
        for r in read_tsv(self.path("crops.tsv")):
            box = [to_float(r[c]) for c in ("x0", "y0", "x1", "y1")]
            if not (0 <= box[0] < box[2] <= 100 and 0 <= box[1] < box[3] <= 100):
                sys.exit("crops.tsv: bad crop for %s: %s" % (r["key"], box))
            out[r["key"]] = tuple(box) + (to_float(r.get("angle")),)
        return out

    def load(self, name, default=None):
        path = self.path(name)
        if not os.path.exists(path):
            return {} if default is None else default
        with open(path, encoding="utf8") as f:
            return json.load(f)

    def save(self, name, data):
        write_text(self.path(name), json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n")


def to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def parse_time(s):
    try:
        return dt.datetime.strptime((s or "")[:19], "%Y:%m:%d %H:%M:%S")
    except ValueError:
        return None


def read_tsv(path):
    """List of dicts; the first line holds the column names. '#' lines are skipped."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf8") as f:
        lines = [l.rstrip("\r\n").split("\t") for l in f if l.strip() and not l.startswith("#")]
    if not lines:
        return []
    head = lines[0]
    return [dict(zip(head, l + [""] * (len(head) - len(l)))) for l in lines[1:]]


def write_text(path, text):
    """Write through a temporary file, so an interruption never leaves half a file."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def write_tsv(path, cols, rows):
    text = "\t".join(cols) + "\n"
    for r in rows:
        text += "\t".join(str(r.get(c, "")).replace("\t", " ").replace("\n", " ") for c in cols) + "\n"
    write_text(path, text)


def list_photos(folder):
    """Photos directly in a folder. Hidden files (macOS '._' files too) are ignored."""
    return sorted(os.path.join(folder, f) for f in os.listdir(folder)
                  if not f.startswith(".") and os.path.splitext(f)[1].lower() in RAW_EXT | IMG_EXT)


def key_of(path):
    return os.path.splitext(os.path.basename(path))[0]


def open_upright(path, max_side=None):
    """Open with the EXIF rotation applied. Without this, portrait photos lie on their side
    and every crop judged on them is wrong."""
    im = Image.open(path)
    if max_side:
        im.draft("RGB", (max_side, max_side))
    im = ImageOps.exif_transpose(im).convert("RGB")
    if max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    return im


def font(size):
    for name in ("/System/Library/Fonts/Helvetica.ttc", "C:/Windows/Fonts/arial.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def label(draw, xy, text, fnt):
    box = draw.textbbox(xy, text, font=fnt)
    draw.rectangle((box[0] - 2, box[1] - 2, box[2] + 2, box[3] + 2), fill="black")
    draw.text(xy, text, font=fnt, fill="yellow")


def bursts(index, gap, keys=None):
    """Groups of photos from one camera with at most `gap` seconds between neighbours."""
    groups, last = [], {}
    for k, r in index.items():
        if keys is not None and k not in keys:
            continue
        g = last.get(r["camera"])
        if g and (r["t"] - index[g[-1]]["t"]).total_seconds() <= gap:
            g.append(k)
        else:
            g = [k]
            groups.append(g)
        last[r["camera"]] = g
    return groups


def read_keys(args, index=None):
    """Keys given on the command line; '@file' reads them from a file."""
    out = []
    for a in args:
        if a.startswith("@"):
            with open(a[1:], encoding="utf8") as f:
                out += [l.split()[0] for l in f if l.strip() and not l.startswith("#")]
        else:
            out.append(a)
    if index is not None:
        out = [find_key(a, index) for a in out]
    return out


def find_key(text, index):
    """Accept a full key, a file name, or just the number people write in messages."""
    name = key_of(text)
    if name in index:
        return name
    digits = "".join(c for c in name if c.isdigit()).lstrip("0")
    hits = [k for k in index if digits and "".join(c for c in k if c.isdigit()).lstrip("0") == digits]
    if len(hits) == 1:
        return hits[0]
    sys.exit("%s: %s" % (text, "matches several photos: " + ", ".join(hits) if hits else "no such photo"))


def init(a):
    work = os.path.abspath(os.path.expanduser(a.work_dir))
    raws = [os.path.abspath(os.path.expanduser(r)) for r in a.raw]
    for r in raws:
        if not os.path.isdir(r):
            sys.exit("Not a folder: " + r)
    path = os.path.join(work, "job.json")
    if os.path.exists(path):
        sys.exit("A job already exists here: " + path)
    for d in ("previews", "sheets", "backups"):
        os.makedirs(os.path.join(work, d), exist_ok=True)
    write_text(path, json.dumps(dict(DEFAULT_CONFIG, name=a.name, raw_dirs=raws), indent=1, ensure_ascii=False) + "\n")
    print("Created", path)


def doctor(a):
    job = Job(a.work_dir)
    print("Python %s, Pillow %s, %s" % (platform.python_version(), Image.__version__, platform.system()))
    seen, total, bad = {}, 0, []
    for d in job.cfg["raw_dirs"]:
        photos = list_photos(d)
        sizes = [os.path.getsize(p) for p in photos]
        total += len(photos)
        print("%s: %d photos, %.1f GB" % (d, len(photos), sum(sizes) / 1e9))
        bad += [p for p, s in zip(photos, sizes) if s == 0]
        for p in photos:
            seen.setdefault(key_of(p), []).append(p)
    if bad:
        print("EMPTY FILES, probably still being copied from the card:", *bad[:10], sep="\n  ")
    both = {k: v for k, v in seen.items() if len(v) > 1}
    if both:
        print("%d names occur more than once (RAW+JPEG or two cards), for example: %s"
              % (len(both), ", ".join(next(iter(both.values())))))
    for name, place in (("work folder", job.dir), ("home disk", os.path.expanduser("~"))):
        free = shutil.disk_usage(place).free / 1e9
        print("Free on %s: %.0f GB%s" % (name, free, "  <- LOW, free some space first" if free < 15 else ""))
    print("Optional tools:", ", ".join(t for t in ("sips", "exiftool", "swiftc") if shutil.which(t)) or "none")
    sys.exit(1 if bad or not total else 0)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("init")
    q.add_argument("work_dir")
    q.add_argument("--raw", action="append", required=True)
    q.add_argument("--name", default="MATCH")
    s.add_parser("doctor").add_argument("work_dir")
    a = p.parse_args()
    init(a) if a.cmd == "init" else doctor(a)

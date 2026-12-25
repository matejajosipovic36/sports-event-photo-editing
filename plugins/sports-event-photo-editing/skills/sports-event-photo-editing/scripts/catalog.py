"""Read the Lightroom Classic catalog. Opens it read-only and never changes it.

    python3 catalog.py WORK_DIR status              flags, stars, denoise, lens profile, missing Auto
    python3 catalog.py WORK_DIR marks               what the user marked: red = fix, yellow = remove, P = add
    python3 catalog.py WORK_DIR level               save the angles that Upright "Level" found
    python3 catalog.py WORK_DIR auto                save the Auto tone values, right after running Auto
    python3 catalog.py WORK_DIR snapshot NAME       remember all settings
    python3 catalog.py WORK_DIR compare NAME        what changed since then, on which photos
    python3 catalog.py WORK_DIR wait denoise 145    wait until 145 picks have Denoise; reports a stall

Set "catalog" in job.json to the .lrcat file. The catalog layout is not documented by Adobe and
can change between versions: if a query fails, check progress in Lightroom itself instead.
"""
import argparse
import collections
import math
import re
import shutil
import sqlite3
import sys
import time
from urllib.parse import quote

from job import Job

AUTO_KEYS = ["Exposure2012", "Contrast2012", "Highlights2012", "Shadows2012", "Whites2012", "Blacks2012",
             "Vibrance", "Saturation"]
NOISE_KEYS = re.compile(r"Digest|UprightTransform|Table_|^s$")


def read(job):
    """{key: dict(pick, rating, label, text)} for every original (virtual copies are left out)."""
    if not job.cfg["catalog"]:
        sys.exit('Set "catalog" in job.json to the .lrcat file.')
    query = ("select f.baseName, i.pick, i.rating, i.colorLabels, s.text from Adobe_images i "
             "join AgLibraryFile f on f.id_local = i.rootFile "
             "left join Adobe_imageDevelopSettings s on s.image = i.id_local where i.masterImage is null")
    try:
        db = sqlite3.connect("file:%s?mode=ro" % quote(job.cfg["catalog"].replace("\\", "/")), uri=True, timeout=20)
        rows = db.execute(query).fetchall()
        db.close()
    except sqlite3.Error as err:
        sys.exit("Cannot read the catalog (%s). Look at the state in Lightroom instead." % err)
    return {k: dict(pick=int(p or 0), rating=int(r or 0), label=c or "", text=t or "") for k, p, r, c, t in rows}


def value(text, key):
    m = re.search(r'(?m)^(?:s = \{ )?%s = "?([^",\n]+)' % key, text)
    return m[1].strip(" }") if m else None


def values(text):
    return dict(re.findall(r'(?m)^(?:s = \{ )?(\w+) = (.*?),?$', text))


def has_denoise(text):
    return "Title/Denoise" in text


def level_angle(text):
    """CropAngle that Upright 'Level' found, in degrees; None until Lightroom has computed it."""
    m = re.search(r'UprightTransform_3 = "([^"]+)"', text)
    if not m:
        return None
    v = [float(x) for x in m[1].split(",")]
    return round(math.degrees(math.atan2(math.copysign(math.sqrt(abs(v[1] * v[3])), v[1]), v[0])), 3)


def auto_missing(text):
    v = value(text, "Exposure2012")
    try:
        return v is None or abs(float(v)) > 100  # Lightroom stores -999999 until Auto is computed
    except ValueError:
        return True


def status(job, cat):
    print(len(cat), "photos in the catalog")
    print("flags:", {n: sum(r["pick"] == v for r in cat.values()) for n, v in (("pick", 1), ("none", 0), ("reject", -1))})
    print("stars:", dict(sorted(collections.Counter(r["rating"] for r in cat.values()).items())))
    picks = {k: r["text"] for k, r in cat.items() if r["pick"] == 1}
    print("Of %d picks:" % len(picks))
    print("  with Denoise:", sum(map(has_denoise, picks.values())))
    print("  tone not computed yet:", sum(map(auto_missing, picks.values())))
    for key in ("LensProfileEnable", "AutoLateralCA", "WhiteBalance", "CameraProfile", "PerspectiveUpright"):
        print("  %s:" % key, dict(collections.Counter(value(t, key) for t in picks.values())))
    looks = collections.Counter((re.search(r'(?ms)^Look = \{.*?^Name = "([^"]*)"', t) or [0, "none"])[1] for t in picks.values())
    print("  profile look:", dict(looks), "<- should be the same on every photo" if len(looks) > 1 else "")
    wanted = {k for k, r in job.selection().items() if r.get("status") == "pick"}
    if wanted:
        for title, ks in (("in selection.tsv but not flagged", wanted - set(picks)),
                          ("flagged but not in selection.tsv", set(picks) - wanted)):
            print("  %s: %d  %s" % (title, len(ks), " ".join(sorted(ks)[:15])))


def marks(job, cat):
    """Color labels are stored as text in the language of Lightroom, so all of them are listed."""
    mine = {k for k, r in job.selection().items() if r.get("status") == "pick"}
    by = collections.defaultdict(list)
    for k, r in sorted(cat.items()):
        if r["label"]:
            by["label " + r["label"]].append(k)
        if mine and r["pick"] == 1 and k not in mine:
            by["added by the user (flagged, not in selection.tsv)"].append(k)
        if mine and r["pick"] != 1 and k in mine:
            by["flag removed by the user"].append(k)
    for title, ks in by.items():
        print("%s: %d\n  %s" % (title, len(ks), " ".join(ks)))
    if not by:
        print("No marks found.")


def wanted(job, cat):
    """Chosen photos that are in the catalog; before a selection exists, the flagged ones."""
    mine = {k for k, r in job.selection().items() if r.get("status") == "pick"} or \
           {k for k, r in cat.items() if r["pick"] == 1}
    absent = sorted(mine - set(cat))
    if absent:
        print("Not in the catalog:", " ".join(absent))
    return sorted(mine & set(cat))


def level(job, cat):
    data, missing, odd = job.load("auto.json"), [], []
    keys = wanted(job, cat)
    for k in keys:
        angle = level_angle(cat[k]["text"])
        if angle is None:
            missing.append(k)
            continue
        data.setdefault(k, {})["LevelAngle"] = angle
        if abs(angle) > 8:
            odd.append("%s %.1f" % (k, angle))
    job.save("auto.json", data)
    print("%d angles saved in auto.json" % (len(keys) - len(missing)))
    if missing:
        print("No angle yet for %d. Set Upright to Level and build standard previews: %s"
              % (len(missing), " ".join(missing)))
    if odd:
        print("Angles over 8 degrees are nearly always a wrong guess, check by eye:", ", ".join(odd))


def auto(job, cat, again):
    """Values are stored once: after xmp.py has written, the catalog no longer holds pure Auto values."""
    data, missing, kept, new = job.load("auto.json"), [], 0, 0
    for k in wanted(job, cat):
        t = cat[k]["text"]
        if "Exposure2012" in data.get(k, {}) and not again:
            kept += 1
        elif auto_missing(t):
            missing.append(k)
        else:
            data.setdefault(k, {}).update({n: float(value(t, n) or 0) for n in AUTO_KEYS})
            new += 1
    job.save("auto.json", data)
    print("%d photos saved in auto.json, %d kept from before%s"
          % (new, kept, "" if again or not kept else " (--again replaces them)"))
    if missing:
        print("NOT COMPUTED for %d. Library > Previews > Build Standard-Sized Previews, then run this again: %s"
              % (len(missing), " ".join(missing)))


def compare(job, cat, name):
    old, changed = job.load("backups/snapshot_%s.json" % name), collections.defaultdict(list)
    if not old:
        sys.exit("No such snapshot.")
    for k, r in cat.items():
        o = old.get(k)
        if o is None:
            changed["(new photo)"].append(k)
            continue
        for f in ("pick", "rating", "label"):
            if o[f] != r[f]:
                changed[f].append(k)
        a, b = values(o["text"]), values(r["text"])
        for key in a.keys() | b.keys():
            if a.get(key) != b.get(key) and not NOISE_KEYS.search(key):
                changed[key].append(k)
    touched = {k for ks in changed.values() for k in ks}
    print("%d photos changed" % len(touched))
    for key, ks in sorted(changed.items(), key=lambda x: -len(x[1])):
        print("  %s: %d  %s%s" % (key, len(ks), " ".join(sorted(ks)[:8]), " ..." if len(ks) > 8 else ""))


def wait(job, what, target, stall_min, every):
    """Exit codes: 0 done, 2 no progress, 3 disk almost full."""
    if what != "denoise":
        sys.exit("Only 'denoise' can be waited for.")
    best, since = -1, time.time()
    while True:
        n = sum(r["pick"] == 1 and has_denoise(r["text"]) for r in read(job).values())
        if n != best:
            best, since = n, time.time()
            print("%s  %d/%d" % (time.strftime("%H:%M:%S"), n, target), flush=True)
        if n >= target:
            print("DONE")
            return 0
        free = min(shutil.disk_usage(d).free for d in (job.dir, "/")) / 1e9
        if free < 8:
            print("STOP: only %.0f GB free" % free)
            return 3
        if time.time() - since > stall_min * 60:
            print("STALLED for %d minutes. A hidden dialog in Lightroom is the usual cause." % stall_min)
            return 2
        time.sleep(every)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("cmd", choices=["status", "marks", "level", "auto", "snapshot", "compare", "wait"])
    p.add_argument("args", nargs="*")
    p.add_argument("--stall", type=int, default=10, help="minutes without progress (default 10)")
    p.add_argument("--every", type=int, default=30, help="seconds between checks")
    p.add_argument("--again", action="store_true", help="with auto: replace values that were saved before")
    a = p.parse_args()
    job = Job(a.work_dir)
    if a.cmd in ("snapshot", "compare") and len(a.args) != 1:
        p.error("give the snapshot a name")
    if a.cmd == "wait":
        if len(a.args) != 2:
            p.error("usage: wait denoise COUNT")
        sys.exit(wait(job, a.args[0], int(a.args[1]), a.stall, a.every))
    cat = read(job)
    if a.cmd == "snapshot":
        job.save("backups/snapshot_%s.json" % a.args[0], cat)
        print("Remembered", len(cat), "photos")
    elif a.cmd == "compare":
        compare(job, cat, a.args[0])
    elif a.cmd == "auto":
        auto(job, cat, a.again)
    else:
        {"status": status, "marks": marks, "level": level}[a.cmd](job, cat)

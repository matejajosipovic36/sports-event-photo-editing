"""Name, check and list the exported photos.

    python3 deliver.py WORK_DIR name EXPORT_DIR OUT_DIR          show the plan
    python3 deliver.py WORK_DIR name EXPORT_DIR OUT_DIR --apply  copy as "NAME 1.jpg", "NAME 2.jpg", ...
    python3 deliver.py WORK_DIR check OUT_DIR                    count, sizes, damage, duplicates

Numbers follow capture time across all cameras. export_names.tsv remembers which photo got which
number: photos added later get the next free numbers and nobody's number ever changes, because
people refer to photos by number. A photo exported again keeps its number; replacing the old file
needs --replace. The exported files themselves are only copied, never moved or deleted.
"""
import argparse
import hashlib
import os
import shutil
import sys

from PIL import Image

from job import Job, key_of, list_photos, read_tsv, write_tsv

COLS = ["key", "name", "bytes", "sha256"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def whole(path):
    """A JPEG that is still being written lacks its end marker."""
    with open(path, "rb") as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - 64))
        return b"\xff\xd9" in f.read()


def name(job, a):
    index, files = job.index(), {key_of(f): f for f in list_photos(a.export_dir)}
    unknown = [k for k in files if k not in index]
    if unknown:
        sys.exit("Not photos of this job: " + " ".join(unknown[:10]))
    missing = [k for k in job.picks() if k not in files]
    known = {r["key"]: r for r in read_tsv(job.path("export_names.tsv"))}
    if [k for k in missing if k not in known]:
        print("Picks that are not exported:", " ".join(k for k in missing if k not in known))
    broken = [k for k, f in files.items() if not whole(f)]
    if broken:
        sys.exit("Still being written or damaged: " + " ".join(broken))
    numbers = [int(r["name"].rsplit(" ", 1)[1].split(".")[0]) for r in known.values()]
    n, plan, stop = max(numbers, default=0) + 1, [], []
    for k in index:
        if k not in files:
            continue
        if k in known:
            target = known[k]["name"]
        else:
            target = "%s %d.jpg" % (job.cfg["name"], n)
            n += 1
        out = os.path.join(a.out_dir, target)
        if os.path.exists(out) and sha(out) == sha(files[k]):
            continue
        if os.path.exists(out) and not a.replace:
            stop.append(target)
        plan.append((k, target, out))
    print("%d files to copy" % len(plan))
    for k, target, _ in plan[:5] + (plan[-1:] if len(plan) > 5 else []):
        print("  %s -> %s" % (k, target))
    if stop:
        sys.exit("Already there with other content: %s. Use --replace if that is intended." % ", ".join(stop[:10]))
    if not a.apply:
        print("Nothing was copied. Add --apply.")
        return
    os.makedirs(a.out_dir, exist_ok=True)
    for k, target, out in plan:
        shutil.copy2(files[k], out + ".tmp")
        os.replace(out + ".tmp", out)
        known[k] = {"key": k, "name": target, "bytes": os.path.getsize(out), "sha256": sha(out)}
        write_tsv(job.path("export_names.tsv"), COLS, known.values())
    print("Done. The list is in export_names.tsv")


def check(job, a):
    files = list_photos(a.out_dir)
    known = {r["name"]: r for r in read_tsv(job.path("export_names.tsv"))}
    problems, seen, sizes = [], {}, []
    for f in files:
        base = os.path.basename(f)
        sizes.append(os.path.getsize(f))
        try:
            with Image.open(f) as im:
                im.load()
        except Exception as err:
            problems.append("%s cannot be opened: %s" % (base, err))
        h = sha(f)
        if h in seen:
            problems.append("%s is identical to %s" % (base, seen[h]))
        seen[h] = base
        if base in known and known[base]["sha256"] != h:
            problems.append("%s was changed after it was named" % base)
        if known and base not in known:
            problems.append("%s is not in export_names.tsv" % base)
    here = {os.path.basename(f) for f in files}
    problems += ["%s is missing" % n for n in known if n not in here]
    print("%d files, %.2f GB, largest %.1f MB" % (len(files), sum(sizes) / 1e9, max(sizes, default=0) / 1e6))
    limit = job.cfg["max_upload_mb"]
    big = [os.path.basename(f) for f, s in zip(files, sizes) if limit and s > limit * 1e6]
    if big:
        print("Over %g MB, for the user to upload by hand: %s" % (limit, ", ".join(big)))
    print("\n".join(problems) or "No problems found.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("name")
    q.add_argument("export_dir")
    q.add_argument("out_dir")
    q.add_argument("--apply", action="store_true")
    q.add_argument("--replace", action="store_true")
    s.add_parser("check").add_argument("out_dir")
    a = p.parse_args()
    (name if a.cmd == "name" else check)(Job(a.work_dir), a)

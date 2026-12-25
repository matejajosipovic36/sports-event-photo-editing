"""Choose a few photos that together show everything the job contains, for a trial round.

    python3 trial.py WORK_DIR [--n 10] [--out trial.txt]

The user judges the look on these before the whole set is edited. They differ as much as
possible in camera, time, ISO, brightness, focal length and orientation, so that problems show
up here and not at the end. Takes picks when there are any, otherwise all photos.
"""
import argparse
from math import log2

from job import Job, write_text

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--out", default="trial.txt")
    a = p.parse_args()
    job = Job(a.work_dir)
    index = job.index()
    chosen = {k for k, r in job.selection().items() if r.get("status") == "pick"}
    pool = [k for k in index if k in chosen] or list(index)

    def scaled(values):
        lo, hi = min(values), max(values)
        return [(v - lo) / (hi - lo) if hi > lo else 0 for v in values]

    rows = [index[k] for k in pool]
    cams = sorted({r["camera"] for r in rows})
    feats = list(zip(scaled([log2(r["iso"] or 100) for r in rows]), scaled([r["bright"] for r in rows]),
                     scaled(list(range(len(rows)))), scaled([log2(r["focal"] or 35) for r in rows]),
                     [0.7 * r["portrait"] for r in rows], [1.5 * cams.index(r["camera"]) for r in rows]))

    def far(i, j):
        return sum((x - y) ** 2 for x, y in zip(feats[i], feats[j]))

    middle = [sorted(f[c] for f in feats)[len(feats) // 2] for c in range(6)]
    picked = [min(range(len(pool)), key=lambda i: sum((x - y) ** 2 for x, y in zip(feats[i], middle)))]
    while len(picked) < min(a.n, len(pool)):
        picked.append(max((i for i in range(len(pool)) if i not in picked),
                          key=lambda i: min(far(i, j) for j in picked)))
    keys = [pool[i] for i in sorted(picked)]
    write_text(job.path(a.out), "\n".join(keys) + "\n")
    for k in keys:
        r = index[k]
        print("%s  %s  ISO %d  %g mm  brightness %.0f%s" % (k, r["camera"], r["iso"], r["focal"], r["bright"],
                                                           "  portrait" if r["portrait"] else ""))

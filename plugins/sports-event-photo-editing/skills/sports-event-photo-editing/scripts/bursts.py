"""Did a good moment slip through? Compares the selection with bursts of photos.

    python3 bursts.py WORK_DIR [--gap 2] [--list uncovered.txt]

Photos taken within a couple of seconds are one moment. For each moment the script reports
whether it has a pick, only a reserve, or nothing, and names the sharpest frame of every
moment without a pick. Look at those frames (sheets.py --keys @uncovered.txt): most are
rightly empty, but in practice a few good moments turn up every time.
"""
import argparse

from job import Job, bursts, write_text

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("--gap", type=float)
    p.add_argument("--list", default=None, help="write the sharpest frame of each uncovered moment here")
    p.add_argument("--many", type=int, default=3, help="warn when a moment has more picks than this")
    a = p.parse_args()
    job = Job(a.work_dir)
    index, sel = job.index(), job.selection()
    status = {k: sel.get(k, {}).get("status", "") for k in index}
    groups = bursts(index, a.gap or job.cfg["burst_gap_s"])
    picked = [g for g in groups if any(status[k] == "pick" for k in g)]
    reserve = [g for g in groups if g not in picked and any(status[k] == "reserve" for k in g)]
    nothing = [g for g in groups if g not in picked and g not in reserve]
    print("%d photos, %d moments: %d with a pick, %d with only a reserve, %d with nothing"
          % (len(index), len(groups), len(picked), len(reserve), len(nothing)))
    best = []
    for title, gs in (("ONLY A RESERVE", reserve), ("NOTHING", nothing)):
        print(title)
        for g in gs:
            pool = [k for k in g if status[k] == "reserve"] or g
            k = max(pool, key=lambda k: index[k]["sharp"])
            best.append(k)
            print("  %s  %s  %d frames (%s .. %s)" % (index[k]["t"].strftime("%H:%M:%S"), k, len(g), g[0], g[-1]))
    for g in picked:
        n = [k for k in g if status[k] == "pick"]
        if len(n) > a.many:
            print("MANY PICKS IN ONE MOMENT:", " ".join(n))
    if a.list:
        write_text(a.list, "\n".join(best) + "\n")
        print("Written", a.list)

"""Someone asks for certain photos by number: are they in already, and what is similar?

    python3 lookup.py WORK_DIR 1234 IMG_0042 ...

For each photo it prints the status, the exported name, and the nearest picks in time with a
rough visual difference (under about 12 looks nearly the same, over 30 is a different scene).
The final word is always a look at the photos themselves.
"""
import argparse

from PIL import ImageChops, ImageStat

from job import Job, find_key, open_upright, read_keys, read_tsv

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("photos", nargs="+")
    a = p.parse_args()
    job = Job(a.work_dir)
    index, sel = job.index(), job.selection()
    names = {r["key"]: r["name"] for r in read_tsv(job.path("export_names.tsv"))}
    picks = [k for k in index if sel.get(k, {}).get("status") == "pick"]

    def small(k):
        return open_upright(job.preview(k), 200).resize((48, 48))

    for asked in read_keys(a.photos):
        try:
            k = find_key(asked, index)
        except SystemExit as err:  # one wrong number must not hide the answers for the others
            print(err)
            continue
        r, s = index[k], sel.get(k, {})
        print("%s  %s  %s  sharpness %.0f%s%s" % (k, r["t"].strftime("%H:%M:%S"), s.get("status") or "not chosen",
              r["sharp"], "  exported as " + names[k] if k in names else "",
              "  note: " + s["note"] if s.get("note") else ""))
        me = small(k)
        for j in sorted((j for j in picks if j != k), key=lambda j: abs((index[j]["t"] - r["t"]).total_seconds()))[:4]:
            diff = sum(ImageStat.Stat(ImageChops.difference(me, small(j))).mean) / 3
            print("    near: %s%s  %+.0f s  difference %.0f  sharpness %.0f"
                  % (j, " = " + names[j] if j in names else "", (index[j]["t"] - r["t"]).total_seconds(), diff,
                     index[j]["sharp"]))

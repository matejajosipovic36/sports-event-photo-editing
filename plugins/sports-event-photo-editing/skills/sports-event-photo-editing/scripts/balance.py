"""Work out white balance and exposure from measurements, so that the whole set matches.

    python3 balance.py WORK_DIR start --T 3900 --tint 20       same white balance for every pick
    python3 balance.py WORK_DIR fix proof1.tsv                 improve balance.json from a proof export
    python3 balance.py WORK_DIR calibrate OLD.tsv OLD_balance.json NEW.tsv NEW_balance.json
    python3 balance.py WORK_DIR feedback feedback.tsv          apply reviewers' remarks once

How `fix` thinks: the light in a hall is one light, so each camera gets ONE white balance and
every photo may move only a little away from it. Correcting each photo fully from its own white
shirt looks logical and gives an inconsistent set, because a shirt also mirrors the floor, a
curtain or the light of a screen. The more independent references agree, the further a photo may
move. Brightness is pulled towards the targets in references.json, equally within a burst.

The first run stores the centre per camera in targets.json, so later runs do not drift.
Use --white-b 3 --white-a 1 once to move the centre until white has that Lab value.

feedback.tsv columns: key, ev (-1..1), warm (-2..2), tint (-1..1, plus is magenta), note.
"""
import argparse
import shutil
import sys
import time

from job import Job, bursts, read_tsv, to_float

DEFAULT = {"b_per_mired": 0.30, "a_per_tint": 0.50}   # measured in two sports halls; calibrate your own
PRIOR_B, PRIOR_A = 3.5, 2.0
MAX_MIRED, MAX_TINT = 22, 9


def quantile(v, q=0.5):
    v = sorted(v)
    return v[int(q * (len(v) - 1))]


def clamp(v, m):
    return max(-m, min(m, v))


def load_rows(path):
    return {r["key"]: r for r in read_tsv(path)}


def got(row, name):
    """(L, a, b) or None."""
    return tuple(float(row[name + "_" + c]) for c in "Lab") if row.get(name + "_L") else None


def spread(title, v):
    if v:
        print("  %-9s min %g  10%% %g  median %g  90%% %g  max %g"
              % ((title,) + tuple(round(quantile(v, q), 2) for q in (0, .1, .5, .9, 1))))


def fix(job, a, bal):
    rows, refs, index = load_rows(job.path(a.file)), job.load("references.json"), job.index()
    k = dict(DEFAULT, **job.load("sensitivity.json"))
    targets = {} if a.new_centre else job.load("targets.json")
    picks = [p for p in job.picks() if p in bal and "T" in bal[p]]
    unmeasured = [p for p in picks if p not in rows]
    if len(unmeasured) == len(picks):
        sys.exit("None of the picks with a white balance is in %s. Run `start` and measure.py first." % a.file)
    new_ev = {}
    for cam in sorted({index[p]["camera"] for p in picks}):
        ks = [p for p in picks if index[p]["camera"] == cam and p in rows]
        if not ks:
            continue
        t = targets.setdefault(cam, {"mired": quantile([1e6 / bal[p]["T"] for p in ks]),
                                     "tint": quantile([bal[p]["tint"] for p in ks])})
        m0, t0 = t["mired"], t["tint"]
        # Every reading as it would be with the camera's central white balance. A lower Kelvin value
        # (more mired) makes the photo bluer, a higher tint makes it more magenta.
        seen = {}
        for p in ks:
            for n in refs:
                v = got(rows[p], n)
                if v:
                    seen.setdefault(p, {})[n] = (v[1] + k["a_per_tint"] * (t0 - bal[p]["tint"]),
                                                 v[2] + k["b_per_mired"] * (1e6 / bal[p]["T"] - m0))
        usual = {n: tuple(quantile([s[n][c] for s in seen.values() if n in s]) for c in (0, 1))
                 for n in refs if any(n in s for s in seen.values())}
        shift_m = shift_t = 0
        if a.white_b is not None and "white" in usual:
            shift_m = clamp((usual["white"][1] - a.white_b) / k["b_per_mired"] * 0.85, 40)
        if a.white_a is not None and "white" in usual:
            shift_t = -clamp((usual["white"][0] - a.white_a) / k["a_per_tint"] * 0.85, 12)
        t["mired"], t["tint"] = m0 + shift_m, t0 + shift_t
        print("%s: centre %.0f K, tint %+.0f, %d of %d photos with a reference"
              % (cam, 1e6 / t["mired"], t["tint"], len(seen), len(ks)))
        for p in ks:
            move = []
            for c, prior, trust in ((0, PRIOR_A, "trust_a"), (1, PRIOR_B, "trust_b")):
                num, den = 0.0, 1 / prior ** 2
                for n, v in seen.get(p, {}).items():
                    s = float(refs[n].get(trust, 5))
                    num += clamp(v[c] - usual[n][c], 2.2 * s) / s ** 2
                    den += 1 / s ** 2
                move.append(num / den)
            bal[p]["T"] = round(1e6 / (t["mired"] + clamp(move[1] / k["b_per_mired"], MAX_MIRED)) / 10) * 10
            bal[p]["tint"] = round(t["tint"] - clamp(move[0] / k["a_per_tint"], MAX_TINT))
        for p in [p for p in unmeasured if index[p]["camera"] == cam]:
            bal[p]["T"], bal[p]["tint"] = round(1e6 / t["mired"] / 10) * 10, round(t["tint"])
        spread("K", [bal[p]["T"] for p in ks])
        spread("tint", [bal[p]["tint"] for p in ks])
    for p in picks:
        if p not in rows:
            continue
        parts = []
        for n, spec in refs.items():
            v = got(rows[p], n)
            if v and "target_L" in spec:
                parts.append(((spec["target_L"] - v[0]) / spec.get("L_per_ev", 14), spec.get("L_weight", 1)))
        if parts:
            d = sum(x * w for x, w in parts) / sum(w for _, w in parts)
            clipped = to_float(rows[p]["clipped"])
            new_ev[p] = min(d, -0.05 * min(6, clipped)) if clipped > a.max_clipped else d
    for g in bursts(index, job.cfg["burst_gap_s"], set(new_ev)):
        d = quantile([new_ev[p] for p in g])
        if abs(d) >= a.min_ev:
            for p in g:
                bal[p]["ev"] = round(clamp(bal[p].get("ev", 0) + clamp(d * 0.9, 1), 1.6), 2)
    spread("EV wanted", list(new_ev.values()))
    job.save("targets.json", targets)
    if unmeasured:
        print("Not in the proof export, given the camera's centre:", " ".join(unmeasured))


def calibrate(job, a):
    """How much Lab changes per mired and per tint point, from two proofs of the same photos."""
    r1, r2 = load_rows(job.path(a.file)), load_rows(job.path(a.rest[1]))
    b1, b2 = job.load(a.rest[0]), job.load(a.rest[2])
    sums = {"b": [0, 0, 0], "a": [0, 0, 0]}
    for p in r1.keys() & r2.keys() & b1.keys() & b2.keys():
        dm, dt = 1e6 / b2[p]["T"] - 1e6 / b1[p]["T"], b2[p]["tint"] - b1[p]["tint"]
        for n in job.load("references.json"):
            u, v = got(r1[p], n), got(r2[p], n)
            if u and v:
                for c, i, d, least in (("b", 2, -dm, 5), ("a", 1, dt, 3)):
                    if abs(d) >= least:
                        sums[c][0] += d * (v[i] - u[i])
                        sums[c][1] += d * d
                        sums[c][2] += 1
    out = dict(DEFAULT, **job.load("sensitivity.json"))
    for c, name in (("b", "b_per_mired"), ("a", "a_per_tint")):
        xy, xx, n = sums[c]
        value = xy / xx if xx else 0
        if n >= 8 and 0.1 < value < 1.5:
            out[name] = round(value, 3)
        else:
            print("%s: too little change to measure (%d readings, %.2f), keeping %.2f" % (name, n, value, out[name]))
    job.save("sensitivity.json", out)
    print(out)


def feedback(job, a, bal):
    n = 0
    for r in read_tsv(job.path(a.file)):
        b = bal.get(r["key"])
        if b is None:
            print("Unknown photo in the feedback:", r["key"])
            continue
        ev, warm, tint = (to_float(r.get(c)) for c in ("ev", "warm", "tint"))
        b["ev"] = round(clamp(b.get("ev", 0) + clamp(ev, 1) * 0.85, 1.6), 2)
        if warm or tint:
            # Lightroom: a higher Kelvin value (fewer mired) makes the photo warmer
            b["T"] = round(1e6 / (1e6 / b["T"] - 8 * clamp(warm, 2)) / 10) * 10
            b["tint"] = round(b["tint"] + 4 * clamp(tint, 1))
        n += bool(ev or warm or tint)
    print("Changed %d photos" % n)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("cmd", choices=["start", "fix", "calibrate", "feedback"])
    p.add_argument("file", nargs="?")
    p.add_argument("rest", nargs="*")
    p.add_argument("--T", type=float, default=3900)
    p.add_argument("--tint", type=float, default=20)
    p.add_argument("--camera", help="with start: only this camera")
    p.add_argument("--white-b", type=float)
    p.add_argument("--white-a", type=float)
    p.add_argument("--new-centre", action="store_true", help="forget targets.json")
    p.add_argument("--min-ev", type=float, default=0.15, help="ignore smaller exposure differences")
    p.add_argument("--max-clipped", type=float, default=1.5, help="percent of blown pixels that stops brightening")
    a = p.parse_args()
    job = Job(a.work_dir)
    if a.cmd != "start" and not a.file:
        p.error("name a file")
    if a.cmd == "calibrate":
        if len(a.rest) != 3:
            p.error("calibrate needs four files")
        return calibrate(job, a)
    bal = job.load("balance.json")
    if bal:
        shutil.copy2(job.path("balance.json"), job.path("backups", "balance_%s.json" % time.strftime("%Y%m%d_%H%M%S")))
    if a.cmd == "start":
        index = job.index()
        for k in job.picks():
            if (not a.camera or index[k]["camera"] == a.camera) and "T" not in bal.get(k, {}):
                bal.setdefault(k, {}).update(T=a.T, tint=a.tint)
        print(len(bal), "photos have a white balance")
    elif a.cmd == "fix":
        fix(job, a, bal)
    else:
        feedback(job, a, bal)
    job.save("balance.json", bal)


if __name__ == "__main__":
    main()

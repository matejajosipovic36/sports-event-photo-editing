"""Write flags, stars, white balance, tone, colour, crop and angle into the .xmp sidecar files.

    python3 xmp.py WORK_DIR                    show what would change, write nothing
    python3 xmp.py WORK_DIR --apply            back up the sidecars, then write
    python3 xmp.py WORK_DIR --flags --apply    only flags and stars (also for photos never developed)
    python3 xmp.py WORK_DIR --only wb,crop     only some groups: flags, wb, tone, crop
    python3 xmp.py WORK_DIR --restore FOLDER   put a backup back

Before: in Lightroom select the photos and Metadata > Save Metadata to File (Cmd/Ctrl+S), so the
sidecars hold the present state. After: Metadata > Read Metadata from File.

Only the listed values are replaced. Everything else in the sidecar stays, above all the Denoise
block. A photo that has Denoise in the catalog but not in its sidecar is refused, because reading
that sidecar back would erase the Denoise.

Where values come from, later ones win:
  settings.json  {"base": {..}, "auto": {"use": [..], "limits": {"Shadows2012": [0, 50]}},
                  "cameras": {"CAMERA MODEL": {..}}}
  auto.json      Lightroom's own Auto values (catalog.py auto), limited as above
  balance.json   {"KEY": {"T": 3900, "tint": 20, "ev": 0.15}}; ev is added to the exposure
  photos.json    {"KEY": {"Exposure2012": 0.4, ..}} exceptions for single photos
  crops.tsv      key x0 y0 x1 y1 angle note
  selection.tsv  key status stars note
"""
import argparse
import os
import re
import shutil
import sys
import time

from geometry import lightroom_fields
from job import SIDECAR_EXT, Image, Job, read_keys, write_text

HEAD = re.compile(r'<rdf:Description\b(?:\s+[\w:.-]+\s*=\s*(?:"[^"]*"|\'[^\']*\'))*\s*/?>')
ATTR = re.compile(r'([\w:]+)\s*=\s*"([^"]*)"')
PLAIN = {"Temperature"}                      # written without a plus sign
TWO_DECIMALS = {"Exposure2012"}
AS_IS = re.compile(r"^(Crop|HasCrop|Perspective|Lens|AutoLateral|WhiteBalance|Sharp|LuminanceSmoothing|ColorNoise|Process|Camera|Tone)")
MINIMAL = """<x:xmpmeta xmlns:x="adobe:ns:meta/">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:xmp="http://ns.adobe.com/xap/1.0/"
    xmlns:xmpDM="http://ns.adobe.com/xmp/1.0/DynamicMedia/"/>
 </rdf:RDF>
</x:xmpmeta>
"""


def show(key, v):
    if isinstance(v, str) or AS_IS.match(key):
        return str(v)
    if key in TWO_DECIMALS:
        return "%+.2f" % v if round(v, 2) else "0.00"
    if key in PLAIN:
        return "%d" % round(v)
    return "%+d" % round(v) if round(v) else "0"


def set_attr(head, name, v):
    """Set (or with None remove) one attribute of the top-level rdf:Description tag."""
    pat = re.compile(r'(\s+%s\s*=\s*)"[^"]*"' % re.escape(name))
    if v is None:
        return pat.sub("", head, count=1)
    v = v.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
    if pat.search(head):
        return pat.sub(lambda m: '%s"%s"' % (m[1], v), head, count=1)
    cut = -2 if head.endswith("/>") else -1
    return head[:cut].rstrip() + '\n   %s="%s"' % (name, v) + head[cut:]


def patch(text, attrs):
    m = HEAD.search(text)
    if not m:
        raise ValueError("unfamiliar sidecar layout")
    head, tail = m[0], text[m.end():]
    for name in attrs:
        if re.search(r"<%s[ >]" % re.escape(name), tail.split("<crs:Look", 1)[0]):
            raise ValueError("%s is stored as an element; save metadata from Lightroom first" % name)
    for name, v in attrs.items():
        prefix = name.split(":")[0]
        if "xmlns:%s=" % prefix not in head and "xmlns:%s=" % prefix not in text[:m.start()]:
            uri = {"xmp": "http://ns.adobe.com/xap/1.0/", "xmpDM": "http://ns.adobe.com/xmp/1.0/DynamicMedia/",
                   "crs": "http://ns.adobe.com/camera-raw-settings/1.0/"}[prefix]
            head = head.replace("<rdf:Description", '<rdf:Description xmlns:%s="%s"' % (prefix, uri), 1)
        head = set_attr(head, name, v)
    return text[:m.start()] + head + tail


def flag_attrs(row):
    """Lightroom ignores a changed flag unless xmpDM:good agrees with xmpDM:pick."""
    status = row.get("status")
    pick, good = {"pick": ("1", "true"), "reject": ("-1", "false")}.get(status, ("0", None))
    stars = str(row.get("stars") or "").strip()
    return {"xmpDM:pick": pick, "xmpDM:good": good, "xmp:Rating": stars if stars not in ("", "0") else None}


def develop(key, row, cfg, auto, balance, photos):
    out = dict(cfg.get("base", {}))
    rule = cfg.get("auto", {})
    for name in rule.get("use", []):
        if name in auto.get(key, {}):
            lo, hi = rule.get("limits", {}).get(name, [-50, 50] if name != "Exposure2012" else [-0.3, 0.8])
            out[name] = max(lo, min(hi, auto[key][name]))
    out.update(cfg.get("cameras", {}).get(row["camera"], {}))
    b = balance.get(key, {})
    if "ev" in b:
        out["Exposure2012"] = float(out.get("Exposure2012", 0)) + b["ev"]
    wb = {"WhiteBalance": "Custom", "Temperature": b["T"], "Tint": b["tint"]} if "T" in b and "tint" in b else {}
    own = photos.get(key, {})
    for name in ("WhiteBalance", "Temperature", "Tint"):
        if name in own:
            wb[name] = own[name]
        out.pop(name, None)
    out.update({n: v for n, v in own.items() if n not in ("WhiteBalance", "Temperature", "Tint")})
    if "Temperature" in wb:
        wb["WhiteBalance"] = "Custom"
    return out, wb


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--flags", action="store_true", help="same as --only flags, for every row in selection.tsv")
    p.add_argument("--only", default="flags,wb,tone,crop")
    p.add_argument("--keys", nargs="+")
    p.add_argument("--no-catalog", action="store_true", help="skip the Denoise check against the catalog")
    p.add_argument("--restore")
    a = p.parse_args()
    job = Job(a.work_dir)
    index, sel = job.index(), job.selection()

    def sidecar(k):
        return os.path.splitext(index[k]["raw"])[0] + ".xmp"

    if a.restore:
        n = 0
        for f in os.listdir(a.restore):
            k = f[:-4]
            if f.endswith(".xmp") and k in index:
                shutil.copy2(os.path.join(a.restore, f), sidecar(k))
                n += 1
        print("Restored %d sidecars. Read them in Lightroom." % n)
        return
    groups = {"flags"} if a.flags else set(a.only.split(","))
    if groups - {"flags", "wb", "tone", "crop"}:
        p.error("groups are flags, wb, tone, crop")
    if a.keys:
        keys = read_keys(a.keys, index)
    elif groups == {"flags"}:
        keys = [k for k in index if k in sel]
    else:
        keys = job.picks()
    cfg, auto, balance, photos = (job.load(n) for n in ("settings.json", "auto.json", "balance.json", "photos.json"))
    crops = job.crops()
    denoised = None
    if job.cfg["catalog"] and not a.no_catalog:
        import catalog
        denoised = {k for k, r in catalog.read(job).items() if catalog.has_denoise(r["text"])}
    backup = job.path("backups", "xmp_" + time.strftime("%Y%m%d_%H%M%S"))
    changed, same, refused, fresh = {}, 0, [], 0
    for k in keys:
        path = sidecar(k)
        if os.path.splitext(index[k]["raw"])[1].lower() not in SIDECAR_EXT:
            refused.append((k, "this format has no sidecar; copy settings inside Lightroom"))
            continue
        text = ""
        if os.path.exists(path):
            with open(path, encoding="utf8", newline="") as f:
                text = f.read()
        if groups != {"flags"} and "crs:ProcessVersion" not in text:
            refused.append((k, "no develop settings in the sidecar; save metadata from Lightroom first"))
            continue
        if denoised and k in denoised and "Title/Denoise" not in text:
            refused.append((k, "the sidecar lacks the Denoise that the catalog has; save metadata first"))
            continue
        tone, wb = develop(k, index[k], cfg, auto, balance, photos)
        attrs = flag_attrs(sel[k]) if "flags" in groups and k in sel else {}
        crs = dict(tone) if "tone" in groups else {}
        crs.update(wb if "wb" in groups else {})
        try:
            if "crop" in groups and k in crops:
                with Image.open(job.preview(k)) as im:
                    o, (w, h) = im.getexif().get(274, 1), im.size
                real = [re.search(r'tiff:Image%s="(\d+)"' % n, text) for n in ("Width", "Length")]
                if all(real):  # the exact proportions; the preview may be a pixel off
                    w, h = int(real[0][1]), int(real[1][1])
                if o in (5, 6, 7, 8):
                    w, h = h, w
                crs.update(lightroom_fields(crops[k], w, h, o))
            attrs.update({"crs:" + n: show(n, v) for n, v in crs.items()})
            new = patch(text or MINIMAL, attrs)
        except ValueError as err:
            refused.append((k, str(err)))
            continue
        if new == text:
            same += 1
        else:
            changed[k] = (path, new, text)
            fresh += not text
    print("%d to change, %d already right, %d refused" % (len(changed), same, len(refused)))
    for k, why in refused[:20]:
        print("  REFUSED %s: %s" % (k, why))
    if fresh:
        print("%d have no sidecar yet and get a new one with flags only. If any of them was edited in Lightroom, "
              "save metadata there first." % fresh)
    if not a.apply:
        for k, (path, new, before) in list(changed.items())[:3]:
            print("Example", k)
            for name, v in ATTR.findall(HEAD.search(new)[0]):
                old = dict(ATTR.findall(HEAD.search(before or MINIMAL)[0])).get(name, "not set")
                if v != old and not name.startswith("xmlns"):
                    print("  %s: %s -> %s" % (name.split(":")[1], old, v))
        print("Nothing was written. Add --apply.")
        return
    if changed:
        while os.path.exists(backup):
            backup += "b"
        os.makedirs(backup)
        for k, (path, new, before) in changed.items():
            if before:
                shutil.copy2(path, os.path.join(backup, k + ".xmp"))
        for k, (path, new, _) in changed.items():
            write_text(path, new)
        print("Written. Backup:", backup)
        print("Now in Lightroom: select these photos, Metadata > Read Metadata from File.")
    sys.exit(1 if refused else 0)


if __name__ == "__main__":
    main()

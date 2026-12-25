"""Contact sheets: many photos in one image, each with its key, so all of them get looked at.

    python3 sheets.py WORK_DIR all                      every photo in time order
    python3 sheets.py WORK_DIR all --crops --sharp      with the trial crop applied and sharpness shown
    python3 sheets.py WORK_DIR all --keys @list.txt     only these photos
    python3 sheets.py WORK_DIR frame --keys DSC1 DSC2   crop drawn on the full photo, with a 10% grid
    python3 sheets.py WORK_DIR all --from EXPORT_DIR    exported JPEGs instead of previews

Sheets land in WORK_DIR/sheets/PREFIX_001.jpg and so on. The script prints which keys are on
which sheet, so the sheets can be divided between reviewers.
"""
import argparse
import os
import re
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw

from geometry import render
from job import Job, find_key, font, key_of, label, list_photos, open_upright, read_keys


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("work_dir")
    p.add_argument("mode", choices=["all", "frame"])
    p.add_argument("--keys", nargs="+")
    p.add_argument("--from", dest="src", help="folder with exported JPEGs")
    p.add_argument("--crops", action="store_true", help="show the crop from crops.tsv")
    p.add_argument("--sharp", action="store_true", help="add the sharpness value to the label")
    p.add_argument("--prefix")
    p.add_argument("--width", type=int, default=2000)
    p.add_argument("--row", type=int, help="row height in pixels (default 262, frame mode 400)")
    p.add_argument("--rows", type=int, help="rows per sheet (default 6, frame mode 4)")
    a = p.parse_args()
    job = Job(a.work_dir)
    frame = a.mode == "frame"
    row, rows = a.row or (400 if frame else 262), a.rows or (4 if frame else 6)
    index, crops = job.index(), job.crops() if a.crops or frame else {}
    if a.src:
        files = {key_of(f): f for f in list_photos(a.src)}
        named = {k: files[k] for k in index if k in files}
        if named:
            files, order = named, list(named)
        else:  # exports that were renamed: "MATCH 2" before "MATCH 10"
            order = sorted(files, key=lambda k: [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", k)])
        keys = [find_key(k, files) for k in read_keys(a.keys)] if a.keys else order
    else:
        files = {k: job.preview(k) for k in index}
        keys = read_keys(a.keys, index) if a.keys else list(index)
    prefix = a.prefix or ("frame" if frame else "crop" if a.crops else "export" if a.src else "all")

    def tile(k):
        if a.crops and k in crops and not a.src:
            im = render(open_upright(files[k], 1600), crops[k])
        else:
            im = open_upright(files[k], max(row * 2, 800))
        im = im.resize((max(1, round(im.width * row / im.height)), row), Image.LANCZOS)
        if frame:
            d = ImageDraw.Draw(im)
            for i in range(1, 10):
                c = (255, 255, 255) if i == 5 else (125, 125, 125)
                d.line((im.width * i // 10, 0, im.width * i // 10, row), fill=c)
                d.line((0, row * i // 10, im.width, row * i // 10), fill=c)
            if k in crops:
                x0, y0, x1, y1 = crops[k][:4]
                d.rectangle((x0 / 100 * im.width, y0 / 100 * row, x1 / 100 * im.width - 1, y1 / 100 * row - 1),
                            outline=(0, 255, 0), width=3)
        return im

    f = font(max(15, row // 14))
    os.makedirs(job.path("sheets"), exist_ok=True)
    sheet = draw = None
    x = y = n = 0
    on_sheet = []

    def flush():
        path = job.path("sheets", "%s_%03d.jpg" % (prefix, n))
        sheet.crop((0, 0, a.width, y + row)).save(path, quality=86)
        print("%s\t%s" % (path, " ".join(on_sheet)))

    with ThreadPoolExecutor(4) as ex:
        for start in range(0, len(keys), 60):  # small groups keep memory use low
            part = keys[start:start + 60]
            for k, im in zip(part, ex.map(tile, part)):
                if sheet is not None and x + im.width > a.width:
                    x, y = 0, y + row + 4
                    if y >= rows * (row + 4):
                        y -= row + 4
                        flush()
                        sheet = None
                if sheet is None:
                    sheet = Image.new("RGB", (a.width, rows * (row + 4)), (40, 40, 40))
                    draw, x, y, n, on_sheet = ImageDraw.Draw(sheet), 0, 0, n + 1, []
                sheet.paste(im, (x, y))
                text = k + ("  %.0f" % index[k]["sharp"] if a.sharp and k in index else "")
                label(draw, (x + 4, y + 3), text, f)
                on_sheet.append(k)
                x += im.width + 4
    if sheet is not None:
        flush()


if __name__ == "__main__":
    main()

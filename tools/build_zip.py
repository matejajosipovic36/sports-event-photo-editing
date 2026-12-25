"""Rebuild download/sports-event-photo-editing.zip from the skill folder.

    python3 tools/build_zip.py            build
    python3 tools/build_zip.py --check    only tell whether the package is up to date
"""
import io
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "sports-event-photo-editing"
SKILLS = os.path.join(ROOT, "plugins", NAME, "skills")
OUT = os.path.join(ROOT, "download", NAME + ".zip")


def contents():
    files = {}
    for folder, dirs, names in os.walk(os.path.join(SKILLS, NAME)):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for n in names:
            if not n.startswith("."):
                path = os.path.join(folder, n)
                with open(path, "rb") as f:
                    files[os.path.relpath(path, SKILLS).replace(os.sep, "/")] = f.read()
    return files


if __name__ == "__main__":
    files = contents()
    if "--check" in sys.argv:
        with zipfile.ZipFile(OUT) as z:
            same = {n: z.read(n) for n in z.namelist()} == files
        print("Up to date" if same else "OUT OF DATE: run python3 tools/build_zip.py")
        sys.exit(0 if same else 1)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))  # fixed date: no trace of when or where
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, files[name])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(buf.getvalue())
    print("%d files -> %s" % (len(files), os.path.relpath(OUT, ROOT)))

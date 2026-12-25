# Lightroom Classic: order of steps, traps, Denoise

Contents: versions, the safe order, saving and reading metadata, computed values, Denoise,
controlling the screen, export settings, when it hangs.

Tested with Lightroom Classic 15.5 on macOS. Version 16 was current when this was written
(December 2026); menus may have moved. The cloud version "Lightroom" has no catalog file and no
sidecar workflow; see `adapting.md`.

## The safe order

1. New catalog for the job on the disk with space, name with date. The app itself stays installed
   where it is. Preferences and the user's other catalogs stay untouched. Tell the user at the end
   how to open the old catalog again (File > Open Recent).
2. Import with **Add**. Never Copy or Move.
3. Library > Previews > **Build Standard-Sized Previews** for the candidates.
4. On the picks: profile, lens profile, chromatic aberration, Upright **Level**. Build standard
   previews. `catalog.py level` saves the angles.
5. Select all picks, **Metadata > Save Metadata to File** (Cmd/Ctrl+S). Now sidecars exist.
6. `xmp.py --only crop --apply`, then **Metadata > Read Metadata from File**. Now run Auto on the
   finished crop, build standard previews, save metadata, and `catalog.py auto`. Do this once,
   before any script writes tone, because afterwards the catalog no longer holds pure Auto values.
7. `xmp.py --apply` for white balance and tone, read, proofs, corrections, as many rounds as needed.
8. Denoise last.
9. Full export.

## Saving and reading metadata

- Lightroom keeps edits in the catalog. The `.xmp` file next to a RAW is a copy that you must ask
  for. **Save before a script writes, read after it.** Without saving first, reading brings back an
  old state and the edits made since are gone.
- If Lightroom asks when a photo changed on disk and in the catalog, "Import Settings from Disk" is
  the right answer after a script wrote; "Overwrite Settings" throws the script's work away.
- Lightroom ignores a changed flag if `xmpDM:pick` and `xmpDM:good` disagree. `xmp.py` writes both.
- Photos added later need the same profile, lens settings and base settings. They look slightly
  different otherwise, and nobody can say why. `catalog.py status` shows this.
- `catalog.py snapshot NAME` before a round and `compare NAME` after it prove that only the intended
  photos and settings changed.
- DNG and JPEG files hold their metadata inside. Do not let scripts write there; use Sync or a
  preset in Lightroom.
- Do not delete `.xmp` or `.acr` files. Newer versions keep Denoise results in `.acr` files.

## Values that are computed late

Auto tone and Upright angles are only calculated when Lightroom renders the photo. Until then the
catalog or sidecar holds -999999 or nothing. In one job this was true for 145 of 187 photos. Build
standard previews, then run `catalog.py level` or `auto`; both list photos that are still missing.

**Lens profile after cropping:** distortion correction moves the picture a little. If crops are
already final, use the profile for vignetting only (distortion amount 0), or check every tight crop
again. A profile corrects one lens; make sure a photo from another lens did not get it.

## Denoise

- **When:** at the end. It takes about 10 to 20 seconds per 24-megapixel photo on a laptop with a
  good graphics chip and much longer without one.
- **How much:** start at 50 on a typical photo and look at 100%. Over about 60 skin and hair begin
  to look like plastic; at 74 it was clearly too much.

| Noise | Amount to try |
|---|---|
| Modern APS-C or full frame, ISO under 500 | none |
| ISO 500 to 1000 | 20 |
| ISO 1000 to 5000 | 30 |
| ISO 6400 and more | 45 |
| Older sensor: up to 1600 / 2000 to 3200 / from 4000 | 30 / 40 / 50 |

  Strong crops need more, because the noise is enlarged as well. When in a hurry one value for all
  (40 to 50) is better than leaving out half the photos: people see the few noisy ones.
- A little grain (amount 15, size 25, roughness 50) can hide a too smooth result.
- **Batch:** select the photos, turn on Auto Sync, apply Denoise to one, wait, turn Auto Sync off.
  Groups of 50 to 100 are easier to watch than 500 at once.
- `catalog.py WORK_DIR wait denoise N` reports progress, a stall or a full disk.
- Do not export or build previews at the same time. Memory fills up and everything slows down.

### Changing settings after Denoise

**Reading a sidecar that has no Denoise data erases Denoise.** Two safe ways:

- Change the setting inside Lightroom (Sync only that setting), or
- select the photos and **save metadata first**, so that the sidecars contain the Denoise block;
  then `xmp.py`, which refuses photos where it is missing; then read; then check that the number of
  denoised photos is the same as before. This was done with 182 photos without losing one.

## Controlling the screen

- Ask for all permissions at the start. A request that appears at night expires unanswered.
- Prefer menu commands and keyboard shortcuts to clicking coordinates. Take a new screenshot after
  each step that opens something; a black or half-drawn picture means wait and look again.
- Library shortcuts: `G` grid, `E` single photo, `D` Develop, `Z` 100%, `P` pick, `X` reject, `U`
  no flag, `6` red, `7` yellow.
- To select exact photos: Library filter bar > Text > Filename > Contains, with names separated by
  spaces. Turn the filter off afterwards. Make sure that typed text goes into the field and not to
  the photos: letters are shortcuts there, and one can flag or label hundreds of photos.
- Before every Sync, read or export look at **how many photos are selected** and which is the main one.
- **Auto Sync is the most dangerous switch.** If it stays on, one slider moves on all selected
  photos. Turn it off and leave a single photo selected when a step is done.
- Background control that leaves the mouse to the user works for menus and selections, but often
  not for typing into Develop or export fields. Announce it when you need the whole screen, and say
  when you are finished.
- A phone or card that is connected opens the import window. Cancel it.

## Export settings

- **Proof:** JPEG, sRGB, quality 80, long side 1600, sharpen for screen standard.
- **Final:** JPEG, sRGB, quality 90 to 100, **"Resize to Fit" off**, sharpen for screen standard or
  low. Quality 90 looks the same as 100 and is about half the size.
- Set the destination every time. The export window remembers the user's last folder, which belongs
  to other work. Export to a new, empty folder.
- Existing files: "Ask what to do". Never "Overwrite" by default.

## When it seems to hang

1. Look for a hidden dialog, also on another desktop. That was the reason nearly every time.
2. Look at the activity display at the top left. Something may still be running.
3. A stuck Denoise: cancel the task with its X, wait, start it again for the photos that lack it.
4. Free disk space below 8 GB? Stop and tell the user.
5. Quit normally and open again. Force quit only when nothing else works: the catalog can be damaged.
6. Quit Lightroom before the external disk is unplugged.

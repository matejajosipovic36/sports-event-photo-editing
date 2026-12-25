# Export, names, delivery and later additions

## Final check of the exports

1. Number of files = number of picks. No file is still being written.
2. All of them on sheets in time order: `sheets.py WORK_DIR all --from EXPORT_DIR`.
3. Faces at 100% on at least two photos per camera and ISO range, more if something is found.
4. What was still found at this point in real jobs: background sharp instead of the player,
   near-duplicates, cut shoes, too much ceiling, one pale wall between yellow ones, a person cut at
   the edge, visible noise where Denoise had been skipped. Look for exactly these.

Say what was not checked.

## Names

`deliver.py WORK_DIR name EXPORT_DIR OUT_DIR` copies to "NAME 1.jpg", "NAME 2.jpg", ... by capture
time and keeps the list in `export_names.tsv`. Ask for the name if it was not given.

- **A delivered number never changes.** People write "can you fix 47".
- Additions get the next numbers, also if they were taken earlier.
- A corrected photo keeps its number and replaces the old file (`--replace`).
- Keep earlier versions in a private folder, never inside the shared one.

## Uploading

- Wait for the user's yes to the place and to who may open it.
- Usual wish: anyone with the link may view and download, nobody may change anything, and only this
  folder is visible. The name of the account's owner is usually visible to visitors; mention it.
- **Upload one file first,** then look at it in the cloud: does it open, has it full size, is it still a JPEG
  and not converted to a document?
- Connectors often have a size limit per file. In one job it was about 7.5 MB. Put the limit
  into `job.json` as `max_upload_mb`, and `deliver.py check` lists the larger files. **Do not lower
  the quality to fit.** Collect them in a folder and ask the user to drag them over, or ask
  whether slightly stronger compression is all right.
- After an interruption compare names with what is already there. Do not start from the beginning.
- Uploading through a phone may compress the photos again and drop the colour profile.
- At the end compare count, names, duplicates and sizes, and open the link in a private window
  without being signed in.
- Do not delete or replace anything in the user's cloud that you did not put there.

## Somebody wants more photos

Friends of the user often look through the RAW photos and send numbers. For each:

`lookup.py WORK_DIR 1234 1235` tells whether the photo is already in, under which name, and what
is near it. Look at the candidates side by side and answer with a small table:

| Asked for | In already? | Similar one | Difference | Suggestion |
|---|---|---|---|---|

- If they decide to add it, add it, also when it is technically weak. Some photos are for fun.
- First ask the user once whether this person may add photos. Adding is one thing; removing and
  changing remain with the user.
- New photos get the complete look: profile, lens profile, base settings, white balance of their
  neighbours, crop, level, Denoise.
- `catalog.py snapshot` before and `compare` after show that the older photos did not change, and
  `deliver.py check` shows the same for the exported files.

## The user's review

Give them this, in their language:

> Open the photos in Lightroom, Library. **E** shows one photo, **G** all of them, **Z** zooms to
> 100%. Press **6** (red) if something needs fixing, **7** (yellow) if it should go, **P** on a photo
> that should be added. Then tell me "done".

Save the state before (`catalog.py snapshot before-review`). Read marks with `catalog.py marks`. Photos they
edited themselves stay as they are. Search for the same faults in the photos they did not mark.

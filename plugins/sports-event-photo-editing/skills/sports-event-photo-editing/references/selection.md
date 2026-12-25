# Choosing the photos

Selection decides more about the gallery than any slider. Take the time here.

## Round 0: numbers for everything

`previews.py` writes `index.tsv`. Its sharpness number compares frames of **one burst or one
camera** only: noise raises it, and a sharp crowd behind a soft player scores high.

## Round 1: see everything

`sheets.py WORK_DIR all` puts the photos in time order on sheets with their key in the corner. Open
every sheet. Do not sample and do not trust the sharpness number to choose for you.

- Make the list wide. A frame stays if it has a moment, a face, a duel, a goal, an emotion.
- **Judge the crop, not the frame.** With a wide lens nearly everything looks small. A wide frame is
  not a fault when a crop makes it strong. A subject that would leave less than about 1,000 px on
  the short side usually is.
- Dark, yellow or crooked is not a reason to drop a photo; that is what editing is for. The wrong
  moment, a missed focus, closed eyes and a hidden main person are.
- Note rough crops already now in `crops.tsv`.
- Unedited portrait frames must be upright on the sheets. If they lie on their side, the EXIF
  rotation was lost and every crop judged on them is worthless.

Lightroom's own Assisted Culling (version 15 and later) rates subject focus, eye focus and open
eyes. Use it as a second opinion on sharpness, not as the judge: it does not know what a good
moment is, and players are often turned away from the camera.

A second, independent pick by another model or helper is useful in big jobs. Compare the lists and
look again at everything only one of them chose. Check that every number it returns exists.

## Round 2: grade the candidates

`sheets.py WORK_DIR all --keys @candidates.txt --crops --sharp` shows trial crops with sharpness.

- **A** really good: peak of the action, ball visible, face or strong gesture, clear subject, emotion
- **B** good and usable
- **C** out

From one burst keep the best frame, two or three only when the pose or the moment differs. Open
single photos only when two are close. Write the grade, readable shirt numbers, a reason in a few
words and a note about the crop. Give each reviewer a target share, and tell them not to fill it
with weak photos.

## Round 3: narrow down and balance

Put the A photos in, then use B photos for what is missing:

- **Mix.** A match gallery roughly holds 55 to 65% action, 15 to 20% emotion, bench and coaches,
  10 to 15% wide views and 5 to 10% portraits and details.
- **People.** Make a table of shirt numbers and photos. Everybody who matters is in, but nobody is
  represented by a bad photo.
- **Story.** Arrival or warm-up, first minutes, turning points, goals, the end, hugs, group photos.
- **Both teams,** if both will see the photos.
- The most frequent reason to drop an otherwise fine photo is a main player seen only from behind.

Look once more at the rejects next to the picks of the same moment. A better expression or a ball
that is in the frame sometimes sits one photo away from the chosen one.

## Burst check: did a good moment slip through?

`bursts.py WORK_DIR --list uncovered.txt`, then `sheets.py WORK_DIR all --keys @uncovered.txt`.

In one job 847 photos were 153 moments. Of these 80 had a pick, 10 only a reserve and 63 nothing.
Five of the uncovered ones turned out to be worth adding, and later the user's question "did some
good ones slip through your fingers?" brought five more. Do this check before they have to ask.

## Writing it down

`selection.tsv`, tab-separated with a header: `key`, `status`, `stars`, `note`.

- `pick` with 5 stars = among the best, 3 stars = good
- `reserve` with 2 stars and no flag = edited if time allows, offered if someone asks for more
- `reject` = everything else. It stays on the disk and in the catalog.

`xmp.py WORK_DIR --flags --apply` brings flags and stars into Lightroom.

## Common mistakes

- Choosing by sharpness alone: technically perfect and dull.
- Ten almost equal frames of one jump, and nothing of the coach.
- Dropping posed photos because they are "not sport". Someone asked for them.
- Deciding on tiny thumbnails: 250 px of height per photo is the least that works.
- Counting towards a number. The number is a ceiling and a wish, not a quota.

# Cropping and straightening

Framing was the second biggest complaint in the job that had to be redone. The usual fault is not
a wild crop but a timid one: too wide, with the player lost in the middle.

## Rules, in order of importance

1. **The main player or duel dominates.** Empty floor, wall and ceiling go. In portrait photos the
   floor in front is often 12 to 20% too much.
2. **Never cut the ball, hands, fingers, feet or the top of the head.** A body is either whole, with
   shoes and a strip of floor (4 to 6% of the height), or cut cleanly at mid-thigh, waist or chest.
   Never at an ankle, knee, wrist or elbow.
3. **Hoop with backboard, or goal: whole or out.** No slice of it at the edge.
4. **More room in front** of the movement or the gaze than behind it. Do not centre mechanically.
5. **5 to 10% of headroom,** less in close shots.
6. **Clean edges.** No half person, stray arm or leg, if the crop can avoid it.
7. **Groups:** everyone whole, equal space left and right, no void above.
8. **Wide views of the hall** may stay wide, but level and tidy.
9. **Formats:** 3:2 landscape, 2:3 or 4:5 portrait. A single player in a landscape frame may become
   a portrait crop.
10. **Enough pixels:** keep at least 40% of the original's short side. Below that, noise and
    softness grow faster than impact.
11. **Leave about 1.5% of air** around important parts, because levelling takes a little away.
12. **If the present crop is the best one, keep it.** Change only for the better.

A tight crop of a soft photo shows the softness. Then choose a slightly wider crop or another frame.

## How to do it

`sheets.py WORK_DIR frame --keys ...` draws a line at every 10% of width and height (white = 50%)
and the present crop in green. Read the edges off the grid and write to `crops.tsv`:

```
key	x0	y0	x1	y1	angle	note
DSC01234	12	8	78	74	0	number 7, room to the right
```

Percentages count from the top left of the upright photo. A crop with the same share of width and
height keeps the original's format. For 4:5 portrait from a 3:2 landscape frame the width share is
0.533 times the height share; from a 2:3 portrait frame the height share is 0.833 times the width
share. Afterwards look at `sheets.py WORK_DIR all --crops` to judge the result, not the frame lines.

Work in portions of one sheet and save after each. Mark a photo that no crop can rescue with
`BAD:` in the note.

## Levelling

About nine photos in ten needed a correction, mostly between 0.3 and 3 degrees.

1. In Lightroom select the photos and set Transform > Upright > **Level**, then build standard
   previews. Lightroom computes the angle only when it renders the photo.
2. `catalog.py WORK_DIR level` reads the angles (`LevelAngle` in `auto.json`). It warns about angles
   over 8 degrees; those are nearly always a wrong guess caused by a leaning player, a net or a roof.
3. Copy good angles to `crops.tsv` and correct the others by eye. `xmp.py` turns Upright off and
   writes crop and angle itself, so that nothing is rotated twice.

Judge by things that are vertical in reality near the middle of the photo: goalposts, the
backboard, door frames, corners of the wall. Lines on the floor and advertising boards along the
side run at an angle because of perspective and mislead. A tilt that belongs to the action may stay.

Without the catalog: straighten by hand in Lightroom with the crop tool (`R`), using Auto in the
Angle row as a start.

## Quick test before export

Look at the sheet of crops from arm's length. For each photo: do you see in half a second who it is
about? If not, it is too wide or it is not a pick.

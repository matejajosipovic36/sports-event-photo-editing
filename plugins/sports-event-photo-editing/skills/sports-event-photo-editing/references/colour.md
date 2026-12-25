# White balance, light and colour

Contents: the idea, the measuring loop, references, exposure, tone and colour settings, two cameras,
special light, trouble.

## The idea

Halls have ugly light: yellow walls, green floors, lamps that flicker. The camera's automatic white
balance chases it, so neighbouring photos differ. People may accept a slightly warm gallery. What
they notice at once is a shirt that is white, then yellow, then blue.

**What failed:** correcting each photo until its own white shirt measured neutral. The shirts became
neutral and the wall jumped from cream to yellow, because a shirt mirrors the floor, a curtain or
the opponents.

**What works:** one light means one white balance. Each camera gets one centre for temperature and
tint, and each photo may move only a little away from it, when several independent things (shirt,
floor, wall, brick, skin) say so together. `balance.py` does this.

## The measuring loop

1. `balance.py WORK_DIR start --T 3900 --tint 20` (indoor sport light is mostly 3,200 to 4,600 K).
   Choose the start by neutralising something grey or white in one typical photo per camera, and use
   `--camera MODEL` to give two cameras different starts.
2. Copy `assets/settings-indoor-sport.json` to `WORK_DIR/settings.json`, then `xmp.py`, look at the
   changes, `xmp.py --apply`, and in Lightroom Metadata > Read Metadata from File.
3. Export proofs: JPEG, sRGB, long side 1600 px, quality 80, no Denoise. This is fast (about two per
   second on a recent laptop), so repeat it freely.
4. `measure.py WORK_DIR PROOF_DIR --out proof1.tsv` prints the spread of every reference.
5. `balance.py WORK_DIR fix proof1.tsv`, write, read, export again. The first time add
   `--white-b 3 --white-a 1` if white is off as a whole.
6. After the second proof run `balance.py calibrate proof1.tsv OLD_balance.json proof2.tsv
   balance.json` (old versions are in `backups/`) to learn how strongly this light reacts.
7. Stop after two or three loops, when the middle 80% of white lies within about 4 to 6 points of b.
   Zero spread is neither possible nor right.
8. **Then look.** Put the photos in time order on sheets and search for the one that stands out.
   Numbers find the drift, eyes find the exception. Note exceptions in `photos.json`.

## References: what to measure

Edit `references.json` for this hall. Find Lab values with
`measure.py WORK_DIR PROOF_DIR --point KEY X Y` on several photos. The help text of the script
explains each field.

- **White shirt:** search near the team's strong colour (`near`), so that lamps and adverts do not
  count. Good targets: L 79 to 84, a 0 to 2, b 2 to 4. Slightly warm looks right; exactly 0/0 looks
  cold on skin.
- **Floor, wall, brick:** they need no target. Being the same in all photos is what counts.
- **Skin:** varies between people, so never force it to one number. If skin looks wrong while white
  is right, the hall's colour is reflecting; correct with small orange and yellow changes.
- A shirt next to a green curtain really is a little green. Do not remove true reflections.
- Trust (`trust_b`, `trust_a`): give the most uniform surface the smallest number.

Measured in two halls: 1 mired changes Lab b by about 0.27 to 0.32, one point of tint changes a by
about 0.42 to 0.59. (Mired is 1,000,000 divided by Kelvin; equal steps look equally strong, which
Kelvin steps do not.)

## Exposure

- Useful brightness of proofs: white shirt L about 80, light floor about 82, skin about 57 for fair
  skin. Dark skin is darker: compare it with the same person elsewhere, not with a number.
- 1 EV moved L by about 14 on white and 17 on skin.
- Do not brighten a photo that already has more than about 1.5% blown pixels.
- Give all photos of one burst the same change.
- Correct differences under 0.15 EV only when both photos stand next to each other.

## Tone and colour settings

Start with Lightroom's Auto, then limit it. Auto values exist only after previews were built, and
they should be computed **on the final crop**, because a dark ceiling that is cropped away otherwise
decides the exposure.

| Setting | Usual in dim halls | Limit |
|---|---|---|
| Exposure | -0.3 to +0.8 | check the noise above +1 |
| Contrast | +9 to +10 | |
| Highlights | -25 to -50 | beyond about -55 skin and shirts turn flat and grey |
| Shadows | +20 to +50 | more shows noise and looks like HDR |
| Whites / Blacks | +10 to +35 / -7 to -20 | |
| Vibrance / Saturation | +9 to +15 / -3 to 0 | |
| Texture, Clarity, Dehaze | 0 | they enlarge noise and age faces |
| Sharpening | 40, radius 1.0, detail 25, masking 0 to 30 | |

One colour that dominates the hall is better tamed in the colour mixer than with white balance:

- **Yellow wall:** yellow saturation -20 to -36, luminance +5; orange saturation -8, luminance +5 so
  that skin stays alive.
- **Green floor:** green saturation -14 to -22, luminance -6; aqua saturation -10, hue -8.
- Look at the team colours after every such change. The shirt has to keep its real colour.

Use one camera profile for all photos (Adobe Color is a good default). Lens profile and chromatic
aberration correction on; see `lightroom.md` for one exception.

## Two cameras

Treat them as two sets with a common goal. Match white and floor first, then tone, and the blue and
red of the shirts last, with the colour mixer per camera (`"cameras"` in `settings.json`). In one job
blue needed hue +11 and luminance -12 on one camera and hue -7, saturation -9 on the other. Compare
photos of the same minute side by side. A camera that was on automatic exposure needs exposure per
photo, one on manual hardly any.

## Special light

- **Stage and concert:** the coloured light is the subject. Do not neutralise it. Keep the dark dark.
- **Flickering LEDs with a silent shutter:** soft stripes over the photo. Removing them by software
  usually leaves worse traces; prefer other frames of the burst and accept mild ones.
- **Outdoor changing sun:** make groups by time, and one centre per group instead of per camera.
- **Party flash:** the flash is one light, the room another. Skin decides.

## When something looks wrong

| What you see | Usual reason |
|---|---|
| Whites fine, walls differ | Photos corrected from the shirt alone; use the centre and small moves |
| Everything drifts with each loop | `targets.json` deleted or the centre recalculated each time |
| A few photos clearly different in style | Profile or a base setting missing; `catalog.py status` lists profiles |
| Skin too red or orange | Tint too high, or orange too saturated. Try tint -3 first |
| Grey, lifeless | Highlights too low or shadows too high |
| One photo does not follow | No reference found; correct it by eye against its neighbours |

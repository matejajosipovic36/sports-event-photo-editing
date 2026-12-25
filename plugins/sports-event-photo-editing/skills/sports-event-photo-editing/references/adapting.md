# Adapting to other situations

Contents: other events, equipment, formats, no screen control, Windows, other software, small jobs,
economy mode, tight deadlines.

Keep the principles (see everything, one light, trial round, check before delivery) and change the rest.

## Other sports

| Sport | What to look for | Framing and light |
|---|---|---|
| Football, futsal, handball | duels, shot, save, goal and the second after it, wall, bench | goalkeeper with goal; ball in the frame; coloured floor reflects on skin |
| Basketball | jump at its peak, layup, block, rebound, free-throw concentration | hoop whole or out; mostly portrait; yellow walls |
| Volleyball | block and spike above the net, dig, joy after the point | net straight; ball and hands together |
| Tennis, table tennis | eyes on the ball, contact, reaction | level by the net; lots of room in front |
| Martial arts | contact, faces, referee's gesture | dignity of the loser; blood only if the client wants it |
| Athletics, cycling, running | start, stride with both feet in the air, finish line | room in front; finish banner readable |
| Outdoor team sports | the same plus sky | changing light: one white balance centre per light period |
| Children's sport | effort, friendship, every child once | ask who may publish; no embarrassing photos |

## Concerts, theatre, parties, ceremonies

- White balance is not neutralised; the coloured light belongs to it. Keep faces recognisable.
- Stage and audience stay darker than in sport. No blown spots on faces: whites and highlights low,
  shadows at most about +25 (foyer +30). Lift faces gently (about +0.3 EV), if necessary with a mask.
- Moments: eye contact, hands on instruments, applause, speakers with an open but not twisted mouth,
  guests of honour. Ask who the important people are; they get as many good photos as possible.
- Weddings and private ceremonies: fixed list of must-have groups first, then the rest.
- If two looks are equally right, deliver ten photos in both and let the client choose.
- Silent shutter with LED light gives stripes; see `colour.md`.

## Equipment and files

- **JPEG only:** white balance and shadows allow much less. Halve all limits, prefer small moves and
  exposure. There are no sidecar files, so apply settings with Sync and presets. Lightroom Classic
  16.1 and later can also apply Denoise to JPEG; earlier versions need RAW.
- **RAW + JPEG pairs:** work on the RAW; `previews.py` does this by itself.
- **Phone photos in between:** a separate group with their own look, closest to the RAW set.
- **Several cards or cameras with the same file names:** one job per card, or let the user decide on
  renaming before the import. Never answer "Replace" when copying.
- **Newer RAW formats:** if `previews.py` finds no usable preview, let Lightroom export small JPEGs
  with original names, create a job whose photo folder is that export, and use it for all looking.
  Write the settings by hand or Sync in that case.
- **Small embedded previews:** on a Mac `previews.py --develop` makes larger ones. Elsewhere export
  proofs from Lightroom to judge sharpness.

## Without control of the screen or without access to the files

Claude can still lead the work; the user is the hands.

1. The user exports small JPEGs from Lightroom (long side 1600, original names) and shares or
   uploads them, in portions if necessary.
2. Claude selects, suggests crops and angles, and measures colour.
3. Results go back as lists for the filename filter (`KEY1 KEY2 KEY3`) and as a few common presets:
   base settings, one per camera, one per problem (yellow wall, dark corner).
4. For each step give exact clicks, one step at a time, and wait for a screenshot or "done".
5. If the scripts can run on the user's computer, they can write the sidecars and the user only
   presses Save Metadata before and Read Metadata after.

## Windows

- Use `python` or `py -3` instead of `python3`; paths in quotation marks. Ctrl instead of Cmd.
- There is no `sips`; `previews.py` uses the previews inside the RAW files.
- Power settings: no sleep, no screen lock, no updates with restart during a night run.

## Other software

Selection, framing, colour measurement, review and delivery do not depend on Lightroom.

- **Lightroom (cloud):** no catalog file to read. Work with presets, copy and paste of settings and
  albums instead of flags; export proofs for measuring.
- **Camera Raw with Bridge:** reads the same sidecars. `xmp.py` works after settings were saved once;
  use `--no-catalog`.
- **Capture One, darktable, DxO, RawTherapee:** other formats. Use `balance.json` as advice (their
  Kelvin and tint numbers differ, so calibrate) and crops as percentages.

## Small jobs

Under about 100 photos: no plan file longer than ten lines, no helpers, no `measure.py` if one
look at the sheet shows an even set. Trial round with three photos. One review with fresh eyes stays.

## Economy mode

For small usage limits, slow computers or little time. It keeps what the viewer sees and drops what
only makes the author feel safe.

- Tell the user at the start roughly what the job needs and that it can be spread over several days.
  `PLAN.md` makes every stage a possible stopping point.
- **Looking costs most.** Round 1 on dense sheets (`--row 200 --rows 9`), and only candidates larger.
  Let the user or Lightroom's Assisted Culling remove the obvious failures first.
- Aim for fewer finished photos. 60 excellent ones serve most people better than 300.
- Work inline without helpers. Or use one helper, for the final review.
- Let scripts measure instead of looking: `measure.py` and `bursts.py` cost almost nothing.
- Trial round stays, with five photos. It saves more than it costs.
- Colour: two loops. Framing: decide crops during selection, on the same sheets.
- One review instead of two, of sheets, with at most ten single photos.
- Do not read images again that were already judged; write findings down at once.
- Slow computer: previews at `--size 1600 --jobs 2`, Denoise only over ISO 1600 and in groups of 30
  overnight, no other programs beside it.

## Tight deadline

Deliver in two steps: the best 20 to 40 photos fully finished as soon as possible, the rest later in
the same folder with the next numbers. Never deliver half-finished photos without saying so.

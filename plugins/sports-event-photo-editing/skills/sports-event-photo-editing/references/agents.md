# Helpers: who does what, and prompts for them

Use helpers (subagents or a second model) when the user agrees to it, there are more than a few
hundred photos and the usage limit allows it. They bring two things: more looking in the same time,
and eyes that do not defend their own work. Without helpers, do the same steps one after another.

## The hierarchy

```
Main session           plans, decides, is the only one in Lightroom, writes settings, talks to the user
 |- Selection          each gets 6 to 10 sheets, grades every frame
 |- Second opinion     another model picks independently from the same sheets (optional)
 |- Framing            about 80 photos each, suggests a crop for every one
 |- Colour and light   about 100 proofs each, names the ones that stand out
 |- Mentor             sees the finished set for the first time and judges it strictly
 |- Second mentor      a NEW one, after the corrections, without the earlier scores
 |- Last check         100% faces in the final exports; missed moments among the rejects
```

## Rules for working with helpers

- **They look and write one file. They never touch** Lightroom, RAW files, sidecars or each other's
  files, delete nothing and start no helpers of their own. Say this in every prompt.
- Write after every sheet, so that nothing is lost when one stops.
- Give context: who matters, how hard the light was, what the user likes. A reviewer who does not
  know that the hall was dark complains about noise in every photo.
- Do not tell the mentor why you did something. The gallery has no footnotes either.
- Give a target but forbid padding. "None" is a valid result.
- **Check their claims.** Reviewers reported a cut foot that was not cut, and suggested a crop that
  cut off a player. Look at each photo before you follow, and undo what makes it worse.
- Two to four at a time are enough for most jobs. More of them use up the limit faster than they
  save time. Replace one that has stopped writing.
- Copying, uploading and counting do not need a strong model. Judging photos does.
- Looking at about 850 photos in this way took roughly 500,000 to 800,000 tokens in total.

## Prompts

Fill in the angle brackets. Translate the result if the user reads it.

### Selection

> You are a sports photo editor doing the second round of selection for <event, level>. These
> people matter: <colours, numbers>. These do not: <...>. Open ALL of these contact sheets:
> <list>. Each cell is a trial crop; the label is the photo's key and a sharpness number that is
> comparable only within one burst. The photos are unedited: ignore dull light and colour casts.
> Conditions were hard (<light, lens>): a great moment that is slightly soft may stay, a clearly
> misfocused or smeared main player goes.
> Rate EVERY frame: A = really good (peak of action, ball visible, face or strong gesture, clear
> subject, emotion), B = good and usable, C = out. From a burst keep the best one, two or three only
> if pose or moment clearly differ. Expect about <n> A and <n> B; do not pad with weak ones. Value
> variety of people and situations: duels, shots, goals, celebration, bench, goalkeeper.
> Open single previews only for close decisions, at most 10. Say if a crop cuts a head, foot or ball.
> After each sheet append to <file>, tab-separated: key, grade, shirt numbers, reason in 3 to 8
> words, crop note or "-". Change nothing else, start no helpers. At the end report the counts and
> your ten best.

### Framing

> You are an experienced sports picture editor. The owner finds the framing mediocre and wants it to
> be excellent. Decide a crop for EVERY photo on these sheets: <list>. Lines mark each 10% of width
> and height, white is 50%, 0 is top left; green is the present crop. Follow the rules in
> `references/framing.md` (read it first). Open the preview when you are unsure about an edge.
> After each sheet append one line per photo to <file>: key, x0, y0, x1, y1 in percent, "same", "new"
> or "first", and a note of at most 8 words. Start the note with BAD: if no crop can save the photo.
> Change nothing else, start no helpers. Report how many are the same, new and first, and all BAD.

### Colour and light

> You see finished proofs of <event> in time order: <sheets>. The set should look like one evening
> edited by one person: white shirts neutral to slightly warm, natural skin, same brightness. Find
> the photos that stand out from their neighbours. Do not judge selection, crop or noise. True
> reflections (<e.g. green curtain>) are fine. Write only those that need a change to <file>, with a header line:
> key, ev (-1 to 1), warm (-2 to 2, plus = should be warmer), tint (-1 to 1, plus = more magenta),
> note. Expect 5 to 15%. Then name up to three faults of the whole set. Look only, change nothing.

`balance.py WORK_DIR feedback FILE` applies this format. Apply each round once, never the same file twice.

### Mentor

> You are a strict professor of sports photography with decades of experience. You did not work on
> these photos and see the gallery for the first time. Look only; change and delete nothing, leave
> Lightroom alone, start no helpers. The only file you write is <report>.
> Context: <event, people who matter, light, ISO, lens>. The author wants: <five lines of taste>.
> The limits: no slider beyond ±50, about <n> photos. <Noise is removed later, do not judge it. /
> Denoise is done.>
> Look at ALL sheets <list>, then open at least 25 photos from all parts of the event and both
> cameras, above all where you suspect wrong focus, crop or colour.
> Give 1 to 10 for: choice and story, framing and level, white and skin, light and contrast,
> consistency, natural look, duplicates, and overall.
> List only photos that should be changed: key, type (REMOVE, DUPLICATE, CROP, COLOUR, LIGHT, ANGLE,
> DETAIL), importance 1 to 3, what exactly and which correction, for example "0.2 darker" or "4%
> less at the top". Make sure that each complaint is true before you write it. Criticise what editing
> or selection can fix. Do not flatter, do not invent. Then: the five biggest faults of the whole
> set with a concrete correction, the ten best photos, and what you did NOT look at.

For the second mentor leave out that there was a first one.

### Last check at 100%

> Each sheet shows finished photos on the left and a 100% cut of the largest face on the right.
> Look at every sheet of <range>. Report only real faults a client would notice: unusably soft main
> face, traces of Denoise (plastic skin, invented lines), skin too red, yellow or grey, crooked
> horizon, cut ball or hand, colour unlike the neighbours, closed eyes, near-duplicates. Slight
> softness at 100% is normal. One line per fault: key, seriousness 1 to 3, type, proposal. Expect
> faults in 5 to 10% at most.

### Missed moments

> The sheets show all photos of the event unedited, in time order; <mark> means already chosen. Look
> for photos that are NOT chosen and would really add something: a moment that is missing, a person
> who is not represented, a clearly better frame of the same burst, posed and group photos. Check
> each in the large preview: main person sharp, eyes open, nothing important cut. Dark or yellow is
> no reason to refuse. Give key, 1 to 10, why, and "instead of KEY" or "additional". A few good
> suggestions or none.

## Using another company's model

A second model costs none of the user's Claude limit and has different blind spots. Ask first,
because the photos leave the computer and show real people. Send 20 to 24 photos per sheet, ask for
JSON, check that all returned keys exist, and repeat failed sheets. Treat the result as votes, not
as decisions.

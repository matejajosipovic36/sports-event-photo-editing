# Questions, taste profile and trial round

## The questions

Send them in one message, in the user's language, with a default for each, and say that "you
decide" is fine. Leave out what you can see yourself in the folder or in the taste profile.

1. **What was it?** Sport or event, and who are the photos for: one team, both teams, the
   organiser, the photographer's portfolio?
2. **Who matters?** Team colours, shirt numbers, a player, the coach, someone who asked for a
   photo. Who does not have to be in?
3. **How many finished photos?** A rough number and a ceiling. Default: 10 to 20% of what was shot,
   never padded with weak ones.
4. **When?** The deadline, and when the user will be away or asleep.
5. **What look?** Natural is the default. A link or folder with photos they like tells more than
   any adjective, especially their own earlier work.
6. **Which camera and lens, one or two photographers?** Are the camera clocks right? Is everything
   copied from the cards?
7. **Names and delivery.** "NAME 1, 2, 3"? Folder, Google Drive, phone? Who may open the link?
   May anyone else ask for extra photos?
8. **What may I use?** Lightroom Classic and its version, whether you may control the screen,
   whether the computer is free, any usage limit to respect. Does a subscription or trial end soon?
   Export everything before that day, because edits cannot be changed or exported afterwards.

Then repeat the plan back in five lines at most and begin. Do not ask again for things that can be
decided and undone.

## The taste profile

A Markdown file that lives **outside** the job, so that it survives it. Suggested place:
`photo-taste-profile.md` in the user's Pictures folder, from `assets/taste-profile-template.md`.
Ask once where to keep it. If your environment has a memory, store a pointer to the file there.

- **Read it at the start** of every job and say in one line what you take from it.
- **Update it after the trial round and after the final review.** Write a rule, the words that led
  to it, and the date. "Skin is too orange" becomes "in yellow halls keep oranges a little less
  saturated; said on <date>".
- **Look at what the user does, not only at what they say.** Take
  `catalog.py WORK_DIR snapshot before-review`, let them work in Lightroom, then `compare`. If they
  cooled 30 photos by the same amount, that is a rule.
- **One correction is a hint, two are a rule.** Do not turn a single exception into a habit.
- When the profile and this skill disagree, the profile wins.
- It describes taste, not people: no names, contacts or anything private.

### The starting profile

Until the user's own taste is known, start with this one. It comes from a photographer whose
clients liked the results:

- Natural, "as if a human did it". No "wow" effect. If one can see that it was edited, it is too much.
- The whole set in one style. White balance is checked on every single photo.
- No slider beyond ±50, unless it clearly looks better and has no side effect.
- Lightroom's Auto is a good beginning, then a light touch.
- Moderate colour; highlights not pulled down so far that the photo turns flat; tungsten light
  slightly cooler than the camera leaves it, but not blue.
- Nearly every photo is levelled (about nine in ten needed it).
- Several good photos from one burst are welcome so that people can choose, but never ten that
  differ by a blink. Every good moment is there at least once.
- A great moment may be slightly soft. Missed focus on the main person is out.
- Do not add weak photos of someone only to raise their count.
- Always in: posed photos somebody asked for, hugs and handshakes at the end. Also wanted: bench,
  coach, crowd, emotion. Pictures that are only fun for the people in them may stay if asked for.
- Remove visible noise, but skin must not turn to plastic.
- Never reduce export quality to fit an upload limit; say which files are too large instead.

## The trial round

About ten photos through the entire process, before the other hundreds. It costs a few minutes and
prevents the most expensive mistake, which is discovering a different taste at the very end.

1. `trial.py WORK_DIR` picks photos that cover every camera, ISO, brightness and orientation.
   Exchange one or two if a typical situation is missing (yellow wall, dark corner, group photo).
2. Edit them completely, including crop, level and Denoise. A half-edited trial gets answers about
   the unfinished parts.
3. Show before and after side by side.
4. Ask about differences, not "is it good?". For example: "Is 3 warm enough?", "Is 7 too tight?",
   "Would you like stronger colours, like 5b?" Two versions of one photo get clearer answers than
   any question.
5. Write the answers into the plan and the taste profile. If a lot changes, show the same ten again.

Without an answer in reasonable time, continue with the safest reading and keep the ten unfinished
decisions visible in the plan. Crops and colour can be changed later; only Denoise and export cost
real time, so leave these two for last.

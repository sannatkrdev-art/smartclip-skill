# Brief for a helper building ONE clip

Fill in the parts in <> and give this whole file to the helper.

You are building ONE <vertical Short | horizontal long video> from the project at <project path>. The user approved this plan:
- Name: <name>   Hook/title: <lines>
- Candidate lines (leads from a rough transcript; they may be wrong): <list with source times>
- Music: <file in audio/music, or none>   End card: <lines, or none>
- Keep out: <user's list>   Swearing in captions: <starred | as spoken>
- Language: <code>, transcript prompt: "<names and slang>"

Read `references/clipping-rules.md` first. Scripts are in `scripts/`; run them with `<skill>/.venv/bin/python`. The spec format is at the top of `build_short.py` / `build_long.py`.

## Steps
1. For each candidate run `tools.py words` on its window (3 s extra each side) and `tools.py levels`. Drop any line whose real words differ from the lead, are weak, or cannot be heard.
2. Cut each line to only the speaker's words. Split at pauses over 1 s (`"soft": true`).
3. Order: grab in 2 seconds, vary, strongest last.
4. For every segment run `tools.py grid` and read the boxes in source pixels. Check with `tools.py sheet` that anything a joke depends on is inside the crop.
5. Write captions: the real words, max 2 lines of ~16 characters, one `*accent*` word each, times from the segment start.
6. Build. Run `review.py`. Look at the QA strip and the review sheet. Pull a frame at every caption and check it fits and matches. Fix and rebuild until `review.py` prints PASS and the checklist passes.

## Rules
- Never invent or improve a line. Mark guesses in your report.
- Change the hook only if the speaker never says those words; then use the real words and say so.
- ONE heavy command at a time, in the foreground.
- Write only in `<project>/specs`, `<project>/work/<name>` and `<project>/out/<name>.mp4`.

## Report (short)
Output path and length; a table of the lines in order (source time, seconds, words as captioned, what is on screen); loudness; a score out of 10 and the weakest point; lines you were unsure of; candidates you dropped and why.

# smartclip

A Claude Code skill that turns one long video into finished Shorts, Reels and a highlight video.

![How smartclip works](assets/demo.gif)

You give it a stream, podcast, interview or gameplay recording. It finds the moments, shows you a plan, and after your yes it builds the clips: tight cuts, a hook, captions, light motion, music and sound. Then it reviews its own work before you see it.

The picking is the point. Editing is kept light on purpose.

## What it does
1. **Finds moments cheaply.** An audio scan first, then a transcript made on your own machine. No model cost until the reading step.
2. **Clips by theme.** Instead of one long moment, it gathers 4 to 6 lines on one topic from anywhere in the video and cuts them back to back.
3. **Plans with you.** You see the themes, hooks and lines, and pick what gets built.
4. **Builds two formats.** Vertical 1080x1920 Shorts (two layouts) and a horizontal 1920x1080 chapter video.
5. **Reviews.** Black frames, loudness, dead air, then a visual checklist.

## Install
```bash
git clone <this repo> ~/.claude/skills/smartclip
```
```bash
~/.claude/skills/smartclip/scripts/setup.sh
```
Needs ffmpeg (with libass) and Python 3.10 to 3.12. Built and tested on macOS; Linux should work; Windows is untested.

## Use
In Claude Code, say: "Clip this video into Shorts: /path/to/video.mp4". The skill asks a few questions and takes it from there.

## Music
No music is included. The skill suggests Epidemic Sound and uses the licensed files you put in the project. Without music it still builds a complete clip with three built-in sounds.

## Rights
Clip your own videos, or videos whose owner allows clipping, and credit the source. The skill does not download videos.

## What is inside
- `SKILL.md`: the seven stages the skill follows.
- `references/`: clipping rules, plan template, helper brief, review checklist, music guide.
- `scripts/`: `prepare`, `scan`, `transcribe`, `tools` (sheet, grid, words, levels), `build_short`, `build_long`, `review`.
- `fonts/`: Anton and Montserrat (SIL Open Font License, texts in `fonts/licences`).

## Licence

MIT, see [LICENSE](LICENSE).

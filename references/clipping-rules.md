# Clipping rules

These come from clipping real multi-hour streams and from what the audience and the channel owner rejected.

## 1. Spend effort in this order
1. **Audio scan** (`scan.py`): free, seconds. Gives loud moments only.
2. **Transcript** (`transcribe.py`): machine time, no model cost.
3. **Tagging**: you read the transcript. Use a cheaper model for this; it is simple work.
4. **Verifying and building**: the expensive part. Do it only for clips the user picked.

## 2. One moment is usually boring. Clip by theme.
A single 40-second moment has dead time and one payoff. A **theme Short** takes 4 to 6 lines on ONE topic from anywhere in the video and cuts them back to back: every 5 seconds something lands.

- Read the whole transcript, not only the loud parts. The best lines are often said quietly.
- Group lines by what the audience relates to (money, family, food, work, a rivalry), not by what happened in the video.
- 22 to 32 seconds, 4 to 6 lines, 3 to 9 seconds each.
- First line must grab in 2 seconds: a shout, a strong claim, or a clear statement of the topic.
- Vary the situations. Put the strongest line last and hit it with the impact sound.
- A single moment is fine when it is a complete story on its own (setup, turn, payoff) under 30 seconds.

## 3. `scan/moments.json`
A list. One entry per usable line:
```json
{"t0": 2343.5, "t1": 2351.0, "themes": ["police", "panic"], "quote": "what the transcript says", "strength": 4, "needs_screen": true, "confidence": 2, "note": "reading a chat message aloud"}
```
- `strength` 1 to 5: would a stranger stop scrolling for this line?
- `needs_screen`: the joke only works if the viewer sees something (a price, a menu, a fall).
- `confidence` 1 to 3: how sure you are the transcript is right.
- `note`: who is speaking. A line the speaker reads out from chat is not their opinion. Do not put it in their mouth in a hook.

## 4. Cutting
- Cut to the words. Start about 0.15 s before the first word, end about 0.3 s after the last (or after the laugh).
- If the speaker pauses over 1 second inside a line, split it in two and mark the second part `"soft": true`. A soft cut has no flash and no sound.
- Never cut inside a word. Check with `tools.py levels`: the cut must sit in a dip.
- Word timings from `tools.py words` drift up to half a second and invent words under loud music. Trust them for WHAT was said, trust `levels` for WHEN.

## 5. The hook (the text at the top)
- Two lines, five words at most, on screen for the whole clip.
- Use the speaker's own words, or a versus ("X vs Y"). A plain description ("Streamer plays the game") is boring.
- It must be true. Check who and what it names.
- Do not use short forms a casual viewer will not know.

## 6. Captions
- Only the speaker's words, in the script the audience reads (Hinglish in Roman letters, for example).
- Max 2 lines of about 16 characters. One accent word per caption (`*word*`).
- Swearing: keep the audio; in captions star the word (`f***`) if the user asked for that.
- The same text must never be on screen twice (hook and caption saying the same thing at once).

## 7. Layout
- `stack`: for a source with a camera box. Content big on top, the speaker's box small and sharp at the bottom left, captions beside it. Crop the content so it leaves the camera box out; it is shown separately.
- `crop`: for a source without a camera box. Pick the `main` box around the person speaking.
- The bottom 340 px of a vertical video is covered by the app's buttons and text. Nothing important goes there.

## 8. Long highlight video
- 3 to 6 minutes, ONE theme or one story, 5 to 8 chapters.
- Built mostly from lines already verified for the Shorts.
- Lines may breathe a little: extend a segment up to 1.5 s for a setup line or a laugh.
- Chapter labels in the speaker's own words. Music changes at least once.
- End on the strongest line.

## 9. Things that were tried and rejected
- Long clips with one payoff ("a little boring").
- Heavy animation. People watch the person, not the effects.
- Hooks that describe instead of provoke.
- Pointless moments kept because they were loud.
- Captions under 60 px on a 1080p long video: unreadable on a phone.

## 10. Rights
Clip your own videos, or videos whose owner allows clipping. Credit the source in the caption. Music and sounds must be licensed to the person who posts.

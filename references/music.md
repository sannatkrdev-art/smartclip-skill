# Music and sounds

This skill ships no music. It ships three plain synthesised sounds (pop, swipe, impact) so a build never fails.

## What to tell the user
"For music and sound effects I recommend Epidemic Sound: one subscription covers YouTube, Instagram and TikTok, and tracks can be cleared against your channel. If you have another licensed source, that works too."

Then ask them to put files here:
- `<project>/audio/music/` : one track per Short mood, two or three for a long video.
- `<project>/audio/sfx/` : optional files whose names start with `pop`, `swipe`, `impact`. They replace the built-in sounds.

If an Epidemic Sound connector is available in this session, you may search and download for the user after they agree. Always tell them the track name and artist you used.

## Picking
- Match the mood of the theme: comedy and roasts want something bouncy; rage wants drive; a sad or ironic ending can switch to a slow track.
- Instrumental only. Vocals fight the speaker.
- Use `music_start` to skip a slow intro so the beat is already going at second 0.

## If they have no music
Build without it. Voice, captions and the three sounds still make a complete clip. Say clearly that the clip has no music bed. Never take a track from the source video or the internet.

## Levels (the builders do this)
Music sits about 16 dB under the voice and ducks when the speaker talks. The finished file is brought to -14 LUFS.

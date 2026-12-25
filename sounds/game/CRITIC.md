# The critic of a sound

Justin on 2026-12-25: "Tell dannys agent to pick one reference and have it critiqued by a subagent and reiterate on the sound until it passes. Tell it to use the new sound generator, tell the critique to not accept sounds built from code".

So no sound goes into a pull request before a critic has passed it. Give this page to a **new subagent that didn't make the sound**, with these five things and nothing else. Don't tell it how hard the sound was or why you like it.

1. The generator's own file, untouched, and the prompt it came from.
2. The finished file.
3. The one reference it was built on: its row in [MEASURED.md](MEASURED.md) and its `measured` line in [REFERENCES.md](REFERENCES.md).
4. Justin's words about this sound, its length and its rules, from [AGAIN.md](AGAIN.md).
5. The answer of [measure.js](measure.js) for the finished file.

## What the critic decides

**You judge one sound against one reference. You answer `passed` or `failed`, never "almost".** If it failed, name the one thing that is furthest off, with both numbers, and say in plain words what should be heard instead. The maker turns that into the next prompt.

**First: where does it come from?** The sound has to come out of Codex's sound generator. Anything built from code has failed, however close its numbers are: waves, noise, filters or envelopes from a script, and layers from a script on top of a generated sound. Code may only change what the generator made: cut, fade, set the level, turn stereo into mono, join the ends of a loop, turn a band up or down by at most 6 dB, and save the file. It adds nothing, and no filter takes the top off. You fail it if one of these is true:

- The generator's own file or its prompt is missing.
- The finished file has something in it that the generator's file doesn't have.
- A script made it, or helped with more than the list above.

**Then: is it the same event as the reference?** Compare the last line of measure.js, the one for the whole sound, with the row in MEASURED.md.

| Look at | It passes when |
| --- | --- |
| What happens | The same main sounds in the same order, each starting within 0.1 s of the reference |
| How it dies away | It is 20 dB down after the same time, give or take a third, or after the length that AGAIN.md asks for |
| Where it sits | Each of the four shares of the whole sound is within 20 points of the reference |
| Its treble | What lies above 6 kHz is at most 12 dB lower than in the reference |
| Its pitch | One of its strongest pitches is within a quarter of one of the reference's |

**Don't fail a sound for a single slice.** The first version of this page did that, and it was wrong. Measured on 2026-12-25: the same shot of a shotgun, played six times in one clip, has 10 to 40% below 200 Hz in its first 0.05 s, but 40 to 44% over the whole sound. And 14 shots of one flak gun differ by 23 points over the whole sound. So these limits are about as wide as one real weapon is. If good sounds still fail on one of them, say so in the handoff.

**Treble is what makes steel sound like steel.** Since round 2 our sounds lost it. What lies above 6 kHz is 37 dB below the whole in the middle one of the sounds Justin picked, 71 dB in round 2 and 80 dB in round 3. The hits on a tank in War Thunder have 14 to 20 dB. A sound without it is dull, and he wrote "sounds like a filter was put over it or muffled".

**Last: Justin's words win over the reference.** The length in AGAIN.md counts, a reference that is too bright for him is followed only up to 10% above 3 kHz (20% for `Scattergun`), explosions carry, every ending fades, and nothing is distorted. If the maker follows the reference less on purpose, the section says where and why.

**Say what you couldn't check.** If you can't hear, write that you compared numbers and pictures. Don't write that it sounds good.

## Until it passes

- **Failed:** change the prompt and generate again. Don't repair the sound in code.
- **If your sound tool allows only one new take for each delivery,** that is no reason to stop for good. Go on with the next sound, and come back to this one in your next run. Justin wants it repeated until it passes.
- **After three tries that fail on the same thing,** write the prompt from the start, with other words for the material and the event, or pick another reference.
- **After ten,** leave the sound out of the pull request and write in the reply what fails. One that hasn't passed never gets delivered as if it had.
- **Every try is a line** in the pull request: the number, passed or failed, and the one thing that was off.

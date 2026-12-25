# The critic of a sound

Justin on 2026-12-25: "Tell dannys agent to pick one reference and have it critiqued by a subagent and reiterate on the sound until it passes. Tell it to use the new sound generator, tell the critique to not accept sounds built from code".

So no sound goes into a pull request before a critic has passed it. Give this page to a **new subagent that didn't make the sound**, with these five things and nothing else. Don't tell it how hard the sound was or why you like it.

1. The generator's own file, untouched, and the prompt it came from.
2. The finished file.
3. The one reference it was built on: its `measured` line in [REFERENCES.md](REFERENCES.md), with the full answer of measure.js where we have it.
4. Justin's words about this sound, its length and its rules, from [AGAIN.md](AGAIN.md).
5. The answer of [measure.js](measure.js) for the finished file.

## What the critic decides

**You judge one sound against one reference. You answer `passed` or `failed`, never "almost".** If it failed, name the one thing that is furthest off, with both numbers, and say in plain words what should be heard instead. The maker turns that into the next prompt.

**First: where does it come from?** The sound has to come out of Codex's sound generator. Anything built from code has failed, however close its numbers are: waves, noise, filters or envelopes from a script, and layers from a script on top of a generated sound. Code may only cut, fade, set the level, turn stereo into mono, join the ends of a loop and save the file. You fail it if one of these is true:

- The generator's own file or its prompt is missing.
- The finished file has something in it that the generator's file doesn't have.
- A script made it, or helped with more than the list above.
- It has almost nothing above 6 kHz. That is a warning sign, not proof. We measured it: what lies above 6 kHz is more than 90 dB below the whole sound in half of the 34 computed files of round 3, and 8 to 33 dB below it in most of 134 recordings and mixes of recordings. Adding hiss to hide it is building from code too.

**Then: is it the same event as the reference?**

| Look at | It passes when |
| --- | --- |
| What happens | The same number of sounds in the same order, each starting within 0.05 s of the reference |
| How it dies away | It is 20 dB down after the same time, give or take a quarter |
| Where it sits | Each of the four shares is within 15 points of the reference, in the first slice and in the loudest one |
| Its pitch | The strongest pitches are in the same place, give or take a quarter |

These limits are Claude's first guess. If good sounds keep failing on one of them, say so in the handoff.

**Last: Justin's words win over the reference.** The length in AGAIN.md counts, a reference that is too bright for him is followed only up to 10% above 3 kHz, explosions carry, every ending fades, and nothing is distorted. If the maker follows the reference less on purpose, the section says where and why.

**Say what you couldn't check.** If you can't hear, write that you compared numbers and pictures. Don't write that it sounds good.

## Until it passes

- **Failed:** change the prompt and generate again. Don't repair the sound in code.
- **After three tries that fail on the same thing,** write the prompt from the start, with other words for the material and the event, or pick another reference.
- **After ten,** leave the sound out of the pull request and write in the reply what fails. One that hasn't passed never gets delivered as if it had.
- **Every try is a line** in the pull request: the number, passed or failed, and the one thing that was off.

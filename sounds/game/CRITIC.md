# The critic of a sound

Justin on 2026-12-25: "Tell dannys agent to pick one reference and have it critiqued by a subagent and reiterate on the sound until it passes. Tell it to use the new sound generator, tell the critique to not accept sounds built from code".

So no sound goes into a pull request before a critic has passed it. Give this page to a **new subagent that didn't make the sound**, with these five things and nothing else. Don't tell it how hard the sound was or why you like it.

1. The generator's own file, untouched, and the prompt it came from.
2. The finished file.
3. The one reference it was built on: its row in [MEASURED.md](MEASURED.md) and its `measured` line in [REFERENCES.md](REFERENCES.md).
4. Justin's words about this sound, its length and its rules, from [AGAIN.md](AGAIN.md).
5. The answers of [measure.js](measure.js) and [tells.js](tells.js) for the finished file.

## What the critic decides

**You judge one sound against one reference. You answer `passed` or `failed`, never "almost".** If it failed, name the one thing that is furthest off, with both numbers, and say in plain words what should be heard instead. The maker turns that into the next prompt.

**First: where does it come from?** The sound has to come out of Codex's sound generator. Anything built from code has failed, however close its numbers are: waves, noise, filters or envelopes from a script, and layers from a script on top of a generated sound. Code may only change what the generator made: cut, fade, set the level, turn stereo into mono, join the ends of a loop, take a piece out of a recording and join what is left, play a recording backwards, turn a band up or down by at most 6 dB, and save the file. Two recordings from the generator may follow each other, blended over at most 0.12 s where they meet, but never play on top of each other. It adds nothing, and no filter takes the top off. You fail it if one of these is true:

- The generator's own file or its prompt is missing.
- The finished file has something in it that the generator's file doesn't have.
- A script made it, or helped with more than the list above.

**Then: does it sound built from code?** `HeavyHit-g` and `PartBreak-g` came out of the generator and passed this page, and Justin still wrote "This sounds like it was built with code instead of the sound generator" and "Too sharp also sounds like it was built with code". So where a sound comes from isn't enough. For everything that **hits, breaks or blows up**, [tells.js](tells.js) has to stay inside the first three limits:

| Look at | It passes when | Hits and blasts he picked | What he sent back |
| --- | --- | --- | --- |
| The start | At most 25% above 1000 Hz and 10% above 3000 Hz | 1 to 18%, and 0 to 9% | `HeavyHit-g` 63 and 26%, `PartBreak-g` 47 and 28% |
| The ring | At most 20% of it is thin steady lines | 0 to 17%, the electric `RailgunHit` 22% | `HeavyHit-g` 48%, `Hit` and `HeavyHit` of round 2 93 to 100% |
| A second hit, also for every gun | It comes back by at most 4 dB | 0 to 2 dB, `PartBreak-h` 3.9 dB, his guns 0 to 0.6 dB | `HeavyHit-h` 5.3 dB |
| A double bang, only for guns that fire bullets, shells or rockets | It bangs again by at most 5 dB | His guns 0 to 4.6 dB | Nothing yet. We sent back `Flak-g` with 12.5 dB and `Flak-h` with 12.1 dB |

**One hit is one hit.** About `HeavyHit-h` Justin wrote "This sounds like 2 parts a launch and a hit". It fades to 7.5 dB below its loudest, then swells up again until 0.9 s, almost as loud as the blow itself. So the first blow is the loudest moment, and from there everything only gets quieter: debris, echoes and rattling stay under it. Only what really happens in steps or swells on purpose is free of this limit: `Blink`, `Emp`, `DoorShut`, `CrateRattle`, and a mech that falls over (`Wrecked-a`, 6.7 dB, which he picked). **If a second swell is the only fault, cut it out** instead of starting over: from where it begins to where it has faded, and blend the ends over 0.06 s.

Two hits on a tank in War Thunder have 1% and 12% of thin lines, the clang that `HeavyHit-g` was built on has 32%. A few pure tones that die away evenly are what a script makes too. A real hit is a rough mix of many things. **These limits win over the reference:** if it is sharper or rings more, the sound still has to stay inside. They come from the sounds he has judged so far, and five that he sent back would pass them (`MortarBurst-c` and `-d`, `ShieldHit-c` and `-d`, `Ram-g`), so they catch a lot and not everything. Guns only have the last two, and engines, warnings, menus and crates are free of all four.

**No bare beep.** A tick, a ping, a warning or a sound of the menus has at least two tones within 20 dB of the strongest, and at least two in its loudest 0.09 s. tells.js counts both. One tone alone is what a script makes, and nothing that he picked is one, except for the low hum of `Lift-b`. `LowPower-g` and `Countdown-g` came out of the generator as one bare tone and had to go back, and so did `Countdown-h`: it had three tones, but only in the tail that was joined to the same bare beep.

**No bare whistle.** A motor, a siren or a dart that climbs is a machine: next to its tone there is air, wear and rattling. `PlugIn-g` and `Seeker-g` were one clean line that glides, and nothing around it. tells.js counted many tones in them, because the line passes through many. So look at its number for the loud moments that are one bare line: at most 33%. In all that passed or that Justin picked it is 0 to 28%, in those two 71 to 97%.

**No whine.** The generator sometimes leaves a thin, steady tone at 10,240 Hz. In every sound that passed it is at -30 dB or lower. In `Spotted-g` it is at -9 dB, and once the ping fades, the whine is most of what is left. So at most -25 dB, and here a filter may help, because it only takes a flaw out: one narrow notch at 10,240 Hz, 200 Hz wide.

**Nothing narrow gets louder.** A band that is turned up is at least half an octave wide. A narrow one puts a whistle into the sound just to meet the pitch of the reference: in `UiHover-g`, +6 dB from 10,750 to 10,950 Hz turned 8% of the sound into 31%. A recording that lacks the pitch needs another cut or another take.

**Then: is it the same event as the reference?** Compare the last line of measure.js, the one for the whole sound, with the row in MEASURED.md.

| Look at | It passes when |
| --- | --- |
| What happens | The same main sounds in the same order, each starting within 0.1 s of the reference |
| How it dies away | It is 20 dB down after the same time, give or take a third, or after the length that AGAIN.md asks for |
| Where it sits | Each of the four shares of the whole sound is within 20 points of the reference |
| Its treble | What lies above 6 kHz is at most 12 dB lower than in the reference |
| Its pitch | One of its strongest pitches is within a quarter of one of the reference's |

**A note in the last column of MEASURED.md wins over these limits.** Where it asks for less above 3 kHz, take that share off and spread it over the other three bands before you compare. Where it says an octave lower, half of the reference's pitch passes.

**A loop may be shorter than AGAIN.md asks for.** If only a part of the recording is steady, 2 s of it are enough for `Wheels` and `Skate`, as long as nothing in it stands out that the ear hears come back.

**One event can have several swells.** If measure.js divides it, but the reference does it in steps too (`Blink`, `Kill`, `Reveal`), judge all steps together: from the first start to the moment when it is 20 dB below its loudest for good.

**Don't fail a sound for a single slice.** The first version of this page did that, and it was wrong. Measured on 2026-12-25: the same shot of a shotgun, played six times in one clip, has 10 to 40% below 200 Hz in its first 0.05 s, but 40 to 44% over the whole sound. And 14 shots of one flak gun differ by 23 points over the whole sound. So these limits are about as wide as one real weapon is. If good sounds still fail on one of them, say so in the handoff.

**Treble is what makes steel sound like steel.** Since round 2 our sounds lost it. What lies above 6 kHz is 37 dB below the whole in the middle one of the sounds Justin picked, 71 dB in round 2 and 80 dB in round 3. The hits on a tank in War Thunder have 14 to 20 dB. A sound without it is dull, and he wrote "sounds like a filter was put over it or muffled".

**Last: Justin's words win over the reference.** The length in AGAIN.md counts, a reference that is too bright for him is followed only up to 10% above 3 kHz (20% for `Scattergun`), explosions carry, every ending fades, and nothing is distorted. If the maker follows the reference less on purpose, the section says where and why.

**Say what you couldn't check.** If you can't hear, write that you compared numbers and pictures. Don't write that it sounds good.

## Many at once

Justin on 2026-12-26, about all the work: "Dont skip corners on the critics but work in parallel if you're not". So every sound has its own critic, all of them run at the same time, and none of them knows about the others. The rules above don't get softer because many are waiting.

## Until it passes

- **Failed:** change the prompt and generate again. Don't repair the sound in code.
- **What worked in a prompt:** `Hit-g-1`, the first one he picked, asks for a "field recording" of a real event with several things at once: the blow, sparks, fragments, rattling panels. `HeavyHit-g` asked for a "giant industrial gong" with "shimmering treble in the ringing tail", and `PartBreak-g` for "clean, crisp detail" and a "bright ripping snap".
- **Never name a frequency in a prompt.** `PlugIn-g` and the darts were asked for "smoothly climbing in pitch from 360 Hz through 750 Hz", and a bare tone that climbs is what came out. Name the machine, what it is made of and what it does.
- **If your sound tool allows only one new take for each delivery,** that is no reason to stop for good. Go on with the next sound, and come back to this one in your next run. Justin wants it repeated until it passes.
- **After three tries that fail on the same thing,** write the prompt from the start, with other words for the material and the event, or pick another reference.
- **After ten,** leave the sound out of the pull request and write in the reply what fails. One that hasn't passed never gets delivered as if it had.
- **Every try is a line** in the pull request: the number, passed or failed, and the one thing that was off.

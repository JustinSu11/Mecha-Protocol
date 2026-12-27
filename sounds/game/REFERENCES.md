# The references behind each sound

Justin on 2026-12-25: "tell dannys agents to search for references for the sounds that its making. I can tell its not doing that". So every sound starts with a search, and this page shows what it found. Whoever makes a sound fills in its section **before** making it. `tests/soundReferences.luau` fails for every file with version `-e` or later that has no section here, and from `-g` on also without the generator and the critic. The crate film has [its own list](../../docs/HANDOFF.md).

## One reference for each sound

Justin on 2026-12-25: "Tell dannys agent to pick one reference and have it critiqued by a subagent and reiterate on the sound until it passes." So since version `-g` a sound is built on **one** reference, made with Codex's sound generator and passed by [a critic](CRITIC.md).

1. **Pick the one that is closest.** If Justin named a game or a thing, it is that one. If he didn't, take the clip where the same event is heard most clearly. The other lines of a section stay as notes.
2. **Look at the moment.** A clip called "all sounds" doesn't say which one is which. In a video of somebody playing, stop at the picture where the shot lands, the part breaks or the kill shows up, and take the sound from there. Search live, not from memory, and open the link.
3. **It has to be measured.** [MEASURED.md](MEASURED.md) has a good clip for most sounds. For another one, [measure.js](measure.js) in the console of the page plays the moment, saves nothing and answers with numbers. If you can't run it there, write the link, the second and what should happen there into your reply in the handoff, and Claude measures it.
4. **Write down what happens,** in order: start, middle, end, how long, how high, which material. The generator takes only words, so these words are the prompt.
5. **Generate, then give it to the critic,** again and again until it passes. [The critic's page](CRITIC.md) says what to hand over and what passes. Nothing is built from code.

**If you find nothing,** write that in the handoff and leave the sound out. A guess without a reference isn't wanted.

**Never copy.** No audio from a game, a film or a video goes into this repo, into a file or into the generator, and nobody downloads it. We take the idea and the numbers.

With subagents, one makes the sound and another one judges it.

## How a section looks

`measured` means with measure.js, `heard` means you listened to it, `read` means somebody describes it. Say honestly which one it was. The link behind `Built on` is the same as in its `measured` line.

```markdown
### NameOfTheSound

- **Reference:** measured, [Name of the game, what plays](https://example.com/one), 0:12: two knocks 0.2 s apart, 73/15/9/4, strongest at 90 and 390 Hz, the second one rings for 1.5 s
- **Built on:** [Name of the game, what plays](https://example.com/one), because Justin named it
- **Idea:** what we take from it, and where we leave it on purpose
- **Prompt:** the words the generator got
- **Made with:** Codex's sound generator, then cut to 1.6 s and faded
- **Ours:** `-g` 70/18/10/2, knocks 0.2 s apart, rings for 1.4 s
- **Critic:** passed on try 4. Try 1 had one knock, try 2 rang too short, try 3 was too bright
```

## Sounds

The first 14 searches are done. The `read` lines are from Danny's agent, the `measured` ones from Claude, and each of the 14 has at least one. Catalog durations are listing data. Numbers from a match in Robocraft are what a sound adds to the fight around it, because other guns fire at the same time. What is still missing is the one you build on, `Prompt`, `Made with`, `Ours` and `Critic`, written when the sound is made.

### MissileLock

- **Reference:** read, [Modern Warfare JOKR](https://www.youtube.com/watch?v=i1Q6s6nq1qY). The browser played the two-second clip through to Replay. Its audio was unavailable for analysis.
- **Reference:** read, [MW2 Javelin mod notes](https://schaken-mods.com/forums/topic/208780-mw2-javelin-missile-targeting-lock-on-sound/). The author separates acquisition beeps from the higher whine that signals lock in the original game.
- **Reference:** read, [DCS Su-25T manual](https://steamcdn-a.akamaihd.net/steam/apps/223750/manuals/DCS%20World%20Su-25T%20Flight%20Manual%20EN.pdf#page=19). A steady high tone signals radar lock to the target.
- **Reference:** measured, [the Javelin in Modern Warfare 2](https://www.youtube.com/watch?v=Y-n6rx612hA), 0:00: three quiet beeps at 0.18, 0.78 and 1.39 s, each 0.1 s long, 0/0/15/85, strongest at 4,640 and 2,460 Hz. At 2.01 s one tone, 11 dB louder and held for 0.84 s, 0/0/95/5, three pitches at once: 2,790, 3,020 and 3,260 Hz
- **Reference:** measured, [the Javelin in Call of Duty 4](https://www.youtube.com/watch?v=6IL-tOXLj38), 0:00: four beeps about 0.5 s apart, then from 2.84 s the same three pitches for 1.75 s, 10 dB louder, 0/0/90/10
- **Reference:** measured, [the JOKR in Modern Warfare](https://www.youtube.com/watch?v=i1Q6s6nq1qY), 0:00: a beep every 0.4 s (0.14, 0.54, 0.95 s), 14 dB down after 0.1 s and 28 dB down after 0.2 s, about 0/0/45/55, strongest at 2,300 to 2,390 and 4,100 Hz. The clip ends at 1.88 s, before the lock, so it can't show the held tone
- **Built on:** [Javelin](https://www.youtube.com/watch?v=Y-n6rx612hA), 2.1 s
- **Idea:** Keep the three tracking pulses separate and reserve the last 0.84 s for the continuous buzz.
- **Prompt:** Quiet triple chirp into a long vibrating warning. A cockpit targeting device makes three short quiet electronic blips evenly spaced, then switches to one continuous louder nasal buzzer tone with a distinct wobbling texture. Warm midrange small speaker. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [tracking WAV](raw/MissileLock-g-pips.wav). In mono, used 0.11 s each from 0.169, 0.788 and 1.408 s, with 5 ms edge fades and 0.11 s of quiet from the same file after each. Set the pulses 13 dB below the buzz by RMS, about 10 dB by peak. The second recording follows at 0.66 s without overlap. Both use the same EQ at -5 dB through 700 Hz, +6 dB from 850 to 2720 Hz and -6 dB from 2950 Hz up, interpolated between bands.
- **Prompt:** One isolated, dry cockpit lock-confirmation buzz. Start immediately at full strength and hold steady for one second. Three closely spaced electronic resonances around 1390, 1510 and 1620 Hz fuse into one dense, finely vibrating rasp. Clear, urgent, rounded highs. Cut off cleanly. No lead-in beeps, pulsing, pitch sweep, hiss, clipping or reverb. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/MissileLock-g.wav). I folded to mono, cut at 0.081 s, kept 0.84 s after the three pips, faded the edges and set linear gain before the 1.5 s Vorbis export.
- **Ours:** `MissileLock-g.ogg` Tracking at 0.03, 0.25 and 0.47 s, then a 0.81 s buzz at 0.69 s. Buzz 0/3/88/9, treble -15 dB, peaks 1453, 1922 and 2438 Hz.
- **Critic:** passed for three pips followed by a stronger steady buzz. The reference allows the lower octave and shorter pauses.

### LowPower

- **Reference:** read, [Zelda Universe on hearts](https://zeldauniverse.net/features/have-a-heart-container-how-energy-recovery-has-changed-in-zelda/). Repeated beeps warn of nearly empty hearts. [Isolated candidate](https://www.myinstants.com/en/instant/zelda-low-health-59989/) for playback.
- **Reference:** read, [Pokemon red health](https://bulbapedia.bulbagarden.net/wiki/Hit_Point). Later games limit the repeating warning to four fading beeps.
- **Reference:** read, [Halo 3 ODST health](https://www.halopedia.org/Stamina). The beep accelerates as health drops, separate from the breathing cue.
- **Reference:** measured, [low health in Halo](https://www.youtube.com/watch?v=Dluhm2g5OOU), 0:00: the same beep every 0.19 s, 0/82/18/0, 703 and 1,172 Hz at once. When it is over, a hum climbs from 94 to 117 Hz and from 258 to 352 Hz
- **Reference:** measured, [low hearts in Zelda](https://www.youtube.com/watch?v=RusBcec5nEU), 0:00: one beep of 0.12 s at 0.70 s, 0/0/89/11, 1,172 and 3,492 Hz, and it stops dead (36 dB down after 0.15 s)
- **Built on:** [Halo low health](https://www.youtube.com/watch?v=Dluhm2g5OOU), 0.1 s
- **Idea:** Four short pulses leave room for silence before the next warning.
- **Prompt:** Three short, low, pulsing beeps from an old electronic medical monitor in rapid succession at five pulses per second. Low 700 hertz, soft buzzy edges and a short gap between each pip. Urgent equipment noise, isolated. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/LowPower-g.wav). I folded to mono, cut at 0.030 s, used no EQ, faded the edges and set linear gain before the 0.6 s Vorbis export.
- **Ours:** `LowPower-g.ogg` Starts at 0.02, 0.19, 0.33 and 0.48 s. First pulse 0.16 s, bands 0/99/1/0, peak 680 Hz.
- **Critic:** passed on fresh review. Four pulses fit the revised rhythm and 680 Hz is close to 703 Hz. Treble is exempt for this beep.
- **Prompt:** Starts immediately. Three separate short rough alarm buzzer pulses in 0.6 seconds, buzz buzz buzz with silence between, spaced 0.19 seconds apart. Hollow old alarm at 234 Hz with very strong 700 and 1170 Hz overtones. Dry. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/LowPower-h.wav). Folded to mono, trimmed at 0.029 s, used no EQ, faded the edges and set linear gain for a 0.6 s Vorbis export.
- **Ours:** `LowPower-h.ogg` I shortened the three buzzes by cutting 60, 67 and 45 ms at 130, 400 and 650 ms in the original, with 5 ms joins. Whole 6/75/16/2, treble -28 dB, peaks 469, 164 and 1055 Hz. Decay 0.58 s.
- **Critic:** passed with three distinct pulses and 18% above 800 Hz.

### Jammed

- **Reference:** read, [Into the Radius weapon guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2879269592). A failed pull clicks once. Engaging the safety leaves it silent.
- **Reference:** read, [Glock and Walther dry fire](https://freesound.org/people/Ruben_Uitenweerde/sounds/486226/). The recording contains multiple dry clicks. Isolate one pull for timing.
- **Reference:** read, [SpeedY arc welder](https://freesound.org/people/SpeedY/sounds/62925/). A short recording of electrical zaps offers a second failure mechanism.
- **Reference:** read, [InMotionAudio ARC](https://sonniss.com/sound-effects/arc/). The designer turns coil recordings into isolated zaps, crackle and sustained buzz.
- **Reference:** measured, [sparks of a welder](https://www.youtube.com/watch?v=xdr2IPoPMnQ), 0:00: 15 bursts in 5 s, never evenly spaced (0.13 to 0.43 s apart), each 0.12 to 0.56 s long, 0/4/18/78, strongest at 4,590, 1,710 and 3,490 Hz. Take the rhythm, not the brightness
- **Reference:** measured, [the click of an empty gun](https://www.youtube.com/watch?v=sr6p9_w3ogI), 0:00: two clicks 0.12 s apart, each 0.1 s, 0/1/32/67, strongest at 2,040, 2,740 and 6,230 Hz. Too bright for Justin as it is
- **Built on:** [Welder sparks](https://www.youtube.com/watch?v=xdr2IPoPMnQ), 0.8 s
- **Idea:** Match the irregular timing of a short while keeping the bright crackle low.
- **Prompt:** Stuttering midrange motor straining in an electrical fault, uneven low raspy buzz and soft gritty crackle together, current cuts off quickly after a third of a second. Muffled by steel. No high spark hiss. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Jammed-g-1.wav). Folded to mono, trimmed at 0.026 s, faded the edges and set linear gain for a 0.35 s Vorbis export. No EQ.
- **Ours:** `Jammed-g-1.ogg` One 0.32 s burst. Whole 13/74/10/2, -20 dB above 6 kHz, peaks at 234, 469 and 117 Hz.
- **Critic:** passed for take 1 against the 0.30 s rhythm target. This one has a more continuous motor buzz than take 2.
- **Prompt:** A short broken brrzzzt from a damaged industrial machine. An electromagnetic relay chatters erratically over a low buzzy hum and cuts off in a third of a second. Rough and muffled, close, little treble. No speech. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Jammed-g-2.wav). I folded to mono, cut at 0.032 s, cut below 180 Hz by 6 dB, raised 200 to 3000 Hz by 6 dB and cut 3000 to 20000 Hz by 5 dB, faded the edges and set linear gain before the 0.35 s Vorbis export.
- **Ours:** `Jammed-g-2.ogg` Two bursts at 0.03 and 0.19 s. Combined decay 0.31 s. Whole 82/12/4/2, -18 dB above 6 kHz, peaks 141, 281 and 47 Hz.
- **Critic:** passed for take 2. The welder supplies rhythm only. Both 0.15 s bursts and the spacing fit the measured range.
- **Prompt:** Stuttering midrange motor straining in an electrical fault, uneven low raspy buzz and soft gritty crackle together, current cuts off quickly after a third of a second. Muffled by steel. No high spark hiss. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Jammed-h-2.wav). Folded to mono, trimmed at 0.032 s, adjusted 3000 to 20000 Hz by -4 dB, faded edges and set linear gain for a 0.35 s Vorbis export.
- **Ours:** `Jammed-h-2.ogg` Single 0.32 s burst. Whole 6/63/24/7, treble -16 dB, peaks 281, 188 and 398 Hz. Start 38% and 10%, too short for ring. Rise 2.1 dB.
- **Critic:** passed for the replacement second jam. The prompt is identical to Jammed-g-1 and the timing matches the welder. This replaces the bass-heavy Jammed-g-2.

### Spotted

- **Reference:** read, [Siege yellow ping test](https://gameriv.com/ubisoft-testing-new-yellow-ping-sounds-in-rainbow-six-siege/). A camera or drone gives away its position to the target with a ping.
- **Reference:** read, [Respawn audio team](https://www.asoundeffect.com/apex-legends-sound/). Ping types distinguish enemies, places and loot. Teammate cues are lighter to reduce repetition.
- **Reference:** read, [Apex ping](https://www.myinstants.com/en/instant/apex-legends-ping-46725/). The upload title identifies the game but leaves the ping type unclear.
- **Reference:** read, [Combat Interface Ping](https://pixabay.com/sound-effects/film-special-effects-ui-combat-interface-ping-537291/). The designer tags the short interface cue as soft and digital.
- **Reference:** measured, [pings in Apex Legends](https://www.youtube.com/watch?v=zURXbRwLrhw), 0:00: a small knock at 141 Hz, 57/18/7/19, right after it a tone of 0.2 s at 891, 1,102 and 1,758 Hz, 4/6/57/33, then 1,102 Hz rings on quietly
- **Not found:** the yellow ping of Siege by itself. In five clips the noise of the match covers it, and the clear beep in them repeats once a second, so it is a clock. Please don't guess its pitch
- **Built on:** [Apex ping](https://www.youtube.com/watch?v=zURXbRwLrhw), 0.1 s
- **Idea:** Keep the rounded ping. The optional low knock is absent.
- **Prompt:** A single science fiction sonar scan sound. Deep percussive button thump and a sparkling glass blip together, airy fizz ringing away for half a second. Detailed broadband digital interface sound with a clear one kilohertz ping, dry and close, no echo. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Spotted-g.wav). I folded to mono, cut at 0.021 s, raised below 800 Hz by 6 dB, cut 800 to 3000 Hz by 3 dB and 3000 to 20000 Hz by 6 dB, faded the edges and set linear gain before the 0.5 s Vorbis export.
- **Ours:** `Spotted-g.ogg` Combined decay 0.37 s. Whole 0/24/68/7, treble -11 dB, peaks 891, 773 and 633 Hz. Start 18% and 12%, ring 13%, rise 0.2 dB.
- **Critic:** passed under the updated rule comparing the bands above 200 Hz.
- **Prompt:** A single science fiction sonar scan sound. Deep percussive button thump and a sparkling glass blip together, airy fizz ringing away for half a second. Detailed broadband digital interface sound with a clear one kilohertz ping, dry and close, no echo. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Spotted-h.wav). Folded to mono, trimmed at 0.021 s, adjusted 0 to 800 Hz by +6 dB, 800 to 3000 Hz by -3 dB, 3000 to 20000 Hz by -6 dB, faded the edges and set linear gain for a 0.5 s Vorbis export.
- **Ours:** `Spotted-h.ogg` Applied the permitted 200 Hz wide notch at 10240 Hz before EQ. Whole 0/25/71/3, treble -15 dB, peaks 891, 773 and 633 Hz. Decay 0.36 s.
- **Critic:** passed with eight tones and the whine at -27 dB, down from -9 dB.

### Hit

- **Reference:** read, [War Thunder update](https://warthunder.com/en/game/changelog/current/1519). Interior hit sounds distinguish shell types even at the same calibre.
- **Reference:** read, [World of Tanks 9.16](https://thearmoredpatrol.com/2016/09/24/version-9-16-new-sound-features/). The sound communicates how much damage the shell did.
- **Reference:** read, [All Metal catalog](https://www.asoundeffect.com/wp-content/uploads/2020/05/All-Metal-Metadata.pdf). AMTL-012 lists a 0.6 s clank with a rattle and AMTL-062 a 0.9 s armor strike.
- **Reference:** measured, [shells that hit the player's own tank in War Thunder](https://www.youtube.com/watch?v=vCAdnpFpDF8), 0:11: sparks fly off the armor at 11.9 s, 53/15/23/9 over 1.2 s, strongest at 70, 422, 797 and 1,758 Hz, and what lies above 6 kHz is only 14 dB down. The hit at 10.0 s has 33/36/28/3 over 1.8 s, at 94, 375, 773 and 1,430 Hz, 20 dB down. **Not the one at 0:05,** which stood here before: the pictures show that the player shoots there
- **Reference:** measured, [ricochets in World of Tanks Blitz](https://www.youtube.com/watch?v=XV739HzSfHs), 0:07: 53/25/17/6 at 141, 234 and 352 Hz, then 45/39/15/1, rings for 2.4 s. The gun is in it too, so use it for the ring and not for the start
- **Built on:** [War Thunder](https://www.youtube.com/watch?v=vCAdnpFpDF8), incoming shell at 11.9 s
- **Idea:** A single weighty impact throws bright steel fragments across a resonating hull. Fit the 1.2 s reference to the requested 0.9 s file.
- **Prompt:** Incoming shell smashing into the outside of a heavy armored tank at point blank range. A single forceful explosive WHANG, close bright steel showering sparks, deep powerful chassis punch and sizzling fragment scatter all together, rattling metal panels resonate for almost a second. Field recording, clear full bandwidth. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Hit-g-1.wav). I folded to mono, cut at 0.059 s, cut the low band below 170 Hz by 4 dB and raised 780 to 2880 Hz by 3 dB, faded the edges and set linear gain before the 0.9 s Vorbis export.
- **Ours:** `Hit-g-1.ogg` One hit at 0.03 s. Down 20 dB after 0.68 s. Whole 56/26/14/3, treble -20 dB, strongest at 70, 188 and 398 Hz.
- **Critic:** passed for take 1 on the first try with the corrected reference. The reviewer used the requested 0.9 s duration for the decay tolerance.
- **Made with:** Codex's sound generator, identical prompt for take 2. Original [WAV](raw/Hit-g-2.wav). Folded to mono, trimmed at 0.024 s, cut below 180 Hz by 2 dB, raised 800 to 3000 Hz by 3 dB and 3000 to 20000 Hz by 4 dB. Edge fades and linear gain before the 0.9 s Vorbis export.
- **Ours:** `Hit-g-2.ogg` Down 20 dB after 0.80 s. Whole 71/17/7/4, treble -17 dB, strongest at 70, 234 and 773 Hz. Start 17% and 4%, ring 0%.
- **Critic:** passed on the replacement for take 2.
- **Made with:** Codex's sound generator, identical prompt for take 3. Original [WAV](raw/Hit-g-3.wav). Folded to mono, trimmed at 0.079 s, cut 45 to 105 Hz by 6 dB, 185 to 240 Hz by 3 dB, 800 to 3000 Hz by 2 dB and 3000 to 20000 Hz by 3 dB. Edge fades and linear gain before the 0.9 s Vorbis export.
- **Ours:** `Hit-g-3.ogg` Down 20 dB in 0.62 s. Whole 52/34/9/4, treble -17 dB. Peaks at 70, 211 and 141 Hz. Start 25% and 9%, ring 15%.
- **Critic:** passed on the replacement for take 3 using the 0.6 to 1.2 s range.

### HeavyHit

- **Reference:** read, [War Thunder interior hits](https://warthunder.com/en/game/changelog/current/1519). The listener inside the vehicle gets distinct feedback for explosive and solid impacts.
- **Reference:** read, [World of Tanks calibre feedback](https://thearmoredpatrol.com/2016/09/24/version-9-16-new-sound-features/). Approximate calibre is audible.
- **Reference:** read, [Collision catalog, page 7](https://www.asoundeffect.com/wp-content/uploads/2024/10/RTSB-COLLISION-Data-Sheet.pdf#page=7). A large plate clangs deeply while a container resonates more dully.
- **Reference:** read, [Resonant Metal](https://www.asoundeffect.com/sound-library/resonant-metal/). Heavy impacts sustain while smaller pieces give a higher tone.
- **Reference:** measured, [a big metal clang](https://www.youtube.com/watch?v=0uSj7Qaw8-Y), 0:01: at 1.89 s 35/16/31/19, strongest at 47, 234 and 164 Hz, then 74/11/11/4 for 1.5 s with a thin ring at 2,600 Hz
- **Reference:** measured, [the first shot in World of Tanks](https://www.youtube.com/watch?v=RReTMVqeA2Y), 0:00: 85/14/1/0 at 117 to 141 and 422 Hz, rings for 0.84 s. This is the gun. Which of the later sounds is the hit isn't clear from the picture
- **Reference:** measured, [War Thunder](https://www.youtube.com/watch?v=vCAdnpFpDF8), 10.0 s. Incoming shell, 33/36/28/3, 1.8 s decay and -20 dB treble.
- **Built on:** [War Thunder](https://www.youtube.com/watch?v=vCAdnpFpDF8), 10.0 s
- **Idea:** Preserve the long chassis rattle of an incoming hit without a pitched gong.
- **Prompt:** Long thunderous impact of an incoming shell blasting the side of a massive tank in a rocky valley. One chesty slam sends panels flexing and metal fragments grinding across the tracks. The roaring chassis rattle and rough rolling reflections continue loudly and unbroken for two seconds before fading. Outdoor field recording from close beside the hull. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/HeavyHit-h.wav). I folded to mono, cut at 0.035 s, reduced the low band under 174 Hz by 6 dB and raised 245 to 2200 Hz by 5 dB and 3100 to 17000 Hz by 6 dB, faded the edges and set linear gain before the 2.2 s Vorbis export.
- **Ours:** `HeavyHit-h.ogg` At 0.02 s, decay 1.71 s. Whole 28/54/16/2, treble -29 dB and peaks at 70, 305 and 375 Hz. Start 8% and 3%, ring 10%.
- **Critic:** passed on try 2. The first H take dropped 20 dB in 0.42 s. The second matches the 375 Hz peak and carries close to 1.8 s.

Previous G version, returned by Justin.

- **Previous reference:** [a big metal clang](https://www.youtube.com/watch?v=0uSj7Qaw8-Y), 2.0 s
- **Idea:** Let the metal plate vibrate audibly after the initial strike, keeping the high ring over a long low tail.
- **Prompt:** A single huge suspended steel hull panel is struck once with a massive iron sledge. Bright metallic impact with a long booming low ringing sustain, the entire steel chamber vibrates like a giant industrial gong. The bass rumble and metal groan remain strong and clear for two full seconds, slowly diminishing, with fine shimmering treble in the ringing tail. Close perspective. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/HeavyHit-g.wav). I folded to mono, cut at 0.090 s, raised the bands below 79 Hz and from 203 to 300 Hz by 6 dB each and reduced 150 to 200 Hz by 4 dB, faded the edges and set linear gain before the 2.2 s Vorbis export.
- **Ours:** `HeavyHit-g.ogg` One strike at 0.02 s, down 20 dB after 2.12 s. Whole 55/13/23/9, treble -14 dB, strongest at 70, 1617 and 211 Hz.
- **Previous critic:** passed the old checks on try 2. The first strike fell by 20 dB in 0.71 s against the reference at 2.3 s. The replacement sustains the ring.
- **Prompt:** A heavy artillery shell smashes into a large armored tank. A single very loud explosive crunch and deep metallic shudder together at the start. Steel fragments and rattling panels resonate strongly in the hull for two full seconds getting steadily quieter, broad powerful midrange, rolling gritty low end, detailed clear recording, no approach or secondary impact. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/HeavyHit-i.wav). Folded to mono, trimmed at 0.118 s, adjusted 0 to 84 Hz by -5 dB, 130 to 245 Hz by -5 dB, 305 to 430 Hz by +5 dB, 800 to 3000 Hz by +1 dB, 3000 to 20000 Hz by +1 dB, faded edges and set linear gain for a 2.2 s Vorbis export.
- **Ours:** `HeavyHit-i.ogg` One hit at 0.02 s decaying in 1.94 s. Whole 43/43/12/2, treble -24 dB, peaks 70, 375 and 211 Hz. Start 20% and 5%, ring 0%, rise 1.5 dB.
- **Critic:** passed for HeavyHit-i. Compared with HeavyHit-h, the maximum rise fell from 5.3 to 1.5 dB. Use this version for the next test.

### MortarBurst

- **Reference:** read, [Warfare 3 field recordings](https://sonniss.com/sound-effects/the-warfare-library-3-heavy-bombardment/). Separate impact-site and firing-site perspectives include falling debris and long tails.
- **Reference:** read, [Battlefield 1 team](https://www.asoundeffect.com/battlefield-1-sound/). Reflections and fragments falling nearby communicate scale after the concussion.
- **Reference:** read, [Mortar catalog](https://blanksound.org/category/mortar). The ten-second shot and explosion listing includes both events. Locate the second before measuring. Recording provenance is unclear.
- **Reference:** measured, [an incoming mortar shell](https://www.youtube.com/watch?v=0Q8zA4Ja2qg), 0:02: it whistles for 1 s at 2,230 and 2,670 Hz, then lands at 3.12 s, 22/42/35/1 at 70, 492 and 750 Hz. After 0.13 s 56/33/11/0, after 0.45 s 94/4/2/0 at 47 Hz and 16 dB quieter. It gets darker all the way, but it is over after 1 s and ours carries for 4
- **Built on:** [Incoming mortar](https://www.youtube.com/watch?v=0Q8zA4Ja2qg), 3.2 s
- **Idea:** Keep the impact and follow the falling stones and echoes through the four-second tail.
- **Prompt:** Huge artillery impact in a rock quarry. A sharp powerful gunpowder bang, then a sustained loud rolling avalanche of gravel and boulders with thunderous deep echoes for almost four seconds. Full midrange body, distant diffused perspective, no whistle. Deep 70 Hz rumble. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/MortarBurst-g.wav). I folded to mono, cut at 0.364 s, cut below 180 Hz by 6 dB, raised 600 to 3000 Hz by 6 dB and 3000 to 20000 Hz by 5 dB, faded the edges and set linear gain before the 4 s Vorbis export.
- **Ours:** `MortarBurst-g.ogg` One blast at 0.03 s. Initial event 1.42 s, then rolling echoes through 2.84 s. Combined 42/39/18/1, -24 dB above 6 kHz, peaks 70, 164 and 234 Hz. Start 17% and 3%, ring 0%.
- **Critic:** passed with the requested long rumble. The 70 Hz peak matches the measured landing.
- **Prompt:** Huge artillery impact in a rock quarry. A sharp powerful gunpowder bang, then a sustained loud rolling avalanche of gravel and boulders with thunderous deep echoes for almost four seconds. Full midrange body, distant diffused perspective, no whistle. Deep 70 Hz rumble. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/MortarBurst-h.wav). Folded to mono, trimmed at 0.364 s, adjusted 0 to 180 Hz by -6 dB, 600 to 3000 Hz by +6 dB, 3000 to 20000 Hz by +5 dB, then from the finished G file cut 1.40 to 2.40 s with a 60 ms linear crossfade into the join and set linear gain for a 3 s Vorbis export.
- **Ours:** `MortarBurst-h.ogg` Three-second revision of MortarBurst-g. Combined decay 1.81 s. Whole 41/39/18/1, treble -24 dB, peaks 70, 164 and 234 Hz. Start 17% and 3%, ring 0%, rise 1.6 dB.
- **Critic:** passed after removing the second swell. The late echo at 1.53 s is 15 dB below the blast.

### Blink

- **Reference:** read, [Tracer](https://www.icy-veins.com/overwatch/tracer-abilities-strategy). Nearby opponents hear each blink.
- **Reference:** read, [Yoru Gatecrash](https://wiki.playvalorant.com/en-us/Gatecrash). The arrival announces the destination. The listed action times describe gameplay.
- **Reference:** read, [Teleport design notes](https://freesound.org/people/guillermochicasonido/sounds/667633/). Resonant fizz reverses on departure and runs forward on arrival.
- **Reference:** read, [Tsugi teleporter](https://tsugi-studio.com/blog/2021/12/14/designing-sounds-for-a-sci-fi-movie-2/). A low accelerating layer and modulation deepen the final sweep.
- **Reference:** measured, [Tracer's blink in Overwatch](https://www.youtube.com/watch?v=dqN9LMUmWhU), 0:00: three blinks at 0.05, 0.84 and 1.54 s, each about 0.23 s. A puff of air opens each one, from 12/10/50/28 at 1,900 and 2,180 Hz to 15/19/12/53, and drops into the bass within 0.1 s
- **Reference:** measured, [Yoru's teleport in Valorant](https://www.youtube.com/watch?v=QG1l7J7eBZY), 0:04: from 4.05 s it sinks in three steps over 1 s, 28/36/30/7 at 305 and 141 Hz, then 56/24/16/4, then 71/9/9/10 at 117 Hz
- **Built on:** [Yoru teleport](https://www.youtube.com/watch?v=QG1l7J7eBZY), 4.1 s
- **Idea:** Track the connected motion from first rush to final pressure drop. Count all three swells together.
- **Prompt:** One immediate sci-fi teleport heard up close. A full, loud, sparkling airy sweep with a hollow mechanical rumble, bright at first and falling lower and lower in three connected steps over exactly one second. The whooshing air and rich rumbling body stay clearly audible together from the first instant to the fade. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Blink-g.wav). I folded to mono, cut at 0.147 s, cut the low band below 150 Hz by 4 dB and raised 230 to 2600 Hz by 6 dB, faded the edges and set linear gain before the 1 s Vorbis export.
- **Ours:** `Blink-g.ogg` Starts at 0.05, 0.17 and 0.46 s. Combined decay 0.77 s. Whole 59/28/6/7, treble -13.4 dB and peaks at 117, 328 and 47 Hz.
- **Critic:** passed on fresh review of the retained recording after the three-step measurement correction. The combined 0.77 s is within a third of the 0.9 s reference.

### Emp

- **Reference:** read, [Siege, Shadow Legacy](https://www.ubisoft.com/en-gb/game/rainbow-six/siege/news-updates/seasons/shadowlegacy). Thatcher temporarily disables electronics. Listen for the shutdown moment.
- **Reference:** read, [Electromagnetic Fields](https://www.evocativesound.com/2024/07/02/electromagnetic-fields/). Induction coils pick up hum, pulses and glitches from working equipment.
- **Reference:** read, [EMP Blast](https://pixabay.com/sound-effects/musical-emp-blast-107780/). A three-second player with tags suggesting a descending pulse. Verify its contour before use.
- **Reference:** measured, [Thatcher's EMP grenade in Siege](https://www.youtube.com/watch?v=kA0-nQAx4mM), 0:02: a crackle of 0.5 s without any bass, 1/7/58/33 at 1,100, 1,780 and 2,720 Hz, then 3/9/33/55, and it turns into a hum at 117 and 234 Hz, 77/8/4/10, that lasts for seconds
- **Reference:** measured, [the EMP grenade in Cyberpunk 2077](https://www.youtube.com/watch?v=8uQabq0f88w), 0:00: two pulses 0.16 s apart, 30/25/25/20 and 37/8/21/34, then 1.2 s of crackle that thins out, 22/9/21/48, strongest at 94, 375 and 1,310 Hz
- **Built on:** [Siege EMP](https://www.youtube.com/watch?v=kA0-nQAx4mM), 2.2 s
- **Idea:** Start with electrical crackle. Let the low field spread underneath before everything powers down.
- **Prompt:** A large electric transformer arching and sputtering as a magnetic field surges outward. Sharp shower of many gritty electrical sparks at the start, loud buzzing midrange static crackles over a swelling low electric motor rumble, gradually fading to silence in two and a half seconds. Wide frequency range, no boom. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Emp-g.wav). I folded to mono, cut at 0.060 s, raised the bands below 185 Hz and from 185 to 1200 Hz by 6 dB each, raised 1200 to 2900 Hz by 2 dB and cut 2900 to 20000 Hz by 6 dB, faded the edges and set linear gain before the 2.5 s Vorbis export.
- **Ours:** `Emp-g.ogg` Starts at 0.05 s and drops 20 dB in 1.82 s. Whole 52/13/27/8, -14 dB above 6 kHz. Peaks at 117, 234 and 1078 Hz. Start 44% and 11%, ring 2%.
- **Critic:** passed as a spreading field. Bass rises from 9% to 60% under the crackle.
- **Prompt:** Original 2.5-second EMP field. Start instantly with a coarse electrical flutter and fine, soft sparks. The field rushes outward, reaching full width and maximum loudness by 0.35 seconds. As the sparks recede, a heavy, uneven transformer hum takes over and winds down into silence. One continuous event. No boom, impact, piercing hiss. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Emp-h.wav). Folded to mono, trimmed at 0.408 s, adjusted 0 to 180 Hz by -4 dB, 800 to 2900 Hz by +4 dB, 3000 to 20000 Hz by -3 dB, faded the edges and set linear gain for a 2.5 s Vorbis export.
- **Ours:** `Emp-h.ogg` The first 0.39 s uses 0.14 to 0.53 s of Emp-g with its original prompt and source above. At 0.39 s the new 2.11 s hum follows with 3 ms edge fades and no overlap. Peak at 0.412 s. Loudest 50 ms starts at 0.482 s. Combined decay 2.39 s. Whole 53/19/22/6, treble -16 dB, peaks 141, 352 and 1055 Hz. Start 51% and 22%, ring 59%, rise 8.2 dB.
- **Critic:** passed for the revised field timing. The crackle gives way to the hum before the wave reaches its full radius.
- **Prompt:** Original 2.5-second EMP field. Start instantly with a coarse electrical flutter and fine, soft sparks. The field rushes outward, reaching full width and maximum loudness by 0.35 seconds. As the sparks recede, a heavy, uneven transformer hum takes over and winds down into silence. One continuous event. No boom, impact, piercing hiss. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Emp-i.wav). Folded to mono, trimmed at 0.408 s, adjusted 0 to 180 Hz by -4 dB, 800 to 2900 Hz by +4 dB, 3000 to 20000 Hz by -3 dB, faded the edges and set linear gain for a 2.5 s Vorbis export.
- **Ours:** `Emp-i.ogg` I used the crackle from Emp-g.ogg at 0.14 to 0.53 s and brought the new hum in at 0.27 s with a 120 ms linear crossfade. The hum fades a further 3 dB from 0.48 s. Whole 54/18/22/6, treble -16 dB, peaks 141, 352 and 1055 Hz, decay 2.23 s.
- **Critic:** passed with the loudest 50 ms starting at 0.381 s and a gradual bass onset.

### HitMark

- **Reference:** read, [Robocraft HUD patch](https://www.indiedb.com/games/robocraft/news/spectator-mode-new-tech-tree-and-new-hud-goodies). Freejam raised the confirmed-hit level so players could hear whether shots connected.
- **Reference:** read, [Freejam weapon feedback](https://store.steampowered.com/news/posts/?appids=301520&enddate=1534434457). Find a white damage number from the shooter for a normal hit. Red indicates a critical.
- **Reference:** read, [Overwatch hit confirmation](https://www.pcgamer.com/overwatchs-hit-sound-effect-is-apparently-powered-by-beer/). A shortened bottle opening provided a distinct attack independent of weapon type.
- **Reference:** measured, [a match in Robocraft](https://www.youtube.com/watch?v=Hi3TmTj7DIg), 5:54: 15 hits, each compared with the 0.4 s before it. The white number shows up first. About 0.15 s later a low thud rises 3 to 5 dB out of the fight, from 100 to 315 Hz and most at 125 and 250 Hz, for 0.3 s, with a small click (2 dB) at 2,000 to 2,500 Hz. What it adds is 58/27/11/4. The clearest ones are at 531.2 and 534.05 s, more at 354.0, 379.3, 380.0, 381.2 and 541.0 s
- **Reference:** measured, [the hit marker in Overwatch](https://www.youtube.com/watch?v=-KkysSuEZSQ), 0:00: a tick of 0.13 s at 1,055 to 1,195 Hz, 6/20/52/22
- **Built on:** [Robocraft](https://www.youtube.com/watch?v=Hi3TmTj7DIg), 5:54
- **Idea:** Confirm the hit with one short knock that leaves room for the next shot.
- **Prompt:** Dry close recording of one brief compact punch into a steel car door covered with thick cloth. A firm low knock and tiny metallic crunch at once, tight and light, fades instantly in a tenth of a second. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/HitMark-g.wav). I folded to mono, cut at 0.019 s, cut below 170 Hz by 4 dB, raised 200 to 800 Hz by 2 dB and 800 to 20000 Hz by 6 dB, faded the edges and set linear gain before the 0.12 s Vorbis export.
- **Ours:** `HitMark-g.ogg` At 0.02 s, down 20 dB in 0.07 s. Whole 50/41/8/0 with peaks at 188, 47 and 727 Hz. Above 6 kHz measures -30 dB. Start 5% and 0%.
- **Critic:** passed by measurement. The 188 Hz peak falls within a quarter of 250 Hz. Too short for a ring measurement. No isolated reference treble.

### Kill

- **Reference:** read, [Robocraft balance update](https://www.indiedb.com/games/robocraft/news/community-balance-update-now-live). The kill feed includes AI kills. Use the feed to distinguish a final hit from a large break.
- **Reference:** read, [Battlefield 1 players](https://www.reddit.com/r/battlefield_one/comments/1jerlzt/). Players describe a distinct confirmation jingle.
- **Reference:** read, [MadPanCake kill impact](https://freesound.org/people/MadPanCake/sounds/567848/). The designer describes a bass-heavy metallic reward.
- **Reference:** measured, [a match in Robocraft](https://www.youtube.com/watch?v=Hi3TmTj7DIg), 6:23: a white flash at 383.40 s, the red banner with the name at 383.85 s. From 0.2 to 0.8 s after the flash a low boom stands 3 to 6 dB above the fight at 100 to 160 Hz, 47/13/37/4 at its loudest, with 1 to 3 dB more at 1,000 to 2,500 Hz. A second kill at 549.0 s has the boom too, 3 to 7 dB at 63 to 125 Hz for 0.3 s. We found no jingle in either one, but other guns fire over both
- **Reference:** measured, [the kill sound of Titanfall 2](https://www.youtube.com/watch?v=BPlXiPgiQKw), 0:00: a knock at 0.02 s, 74/14/11/1 at 70 and 1,172 Hz, a second one at 0.26 s, 45/30/22/3 at 94, 305 and 375 Hz, a faint third at 0.65 s, then a tail of 1.3 s
- **Built on:** [Robocraft](https://www.youtube.com/watch?v=Hi3TmTj7DIg), 6:23
- **Idea:** One low blast with the weight of the collapsing robot. No victory jingle.
- **Prompt:** Close field recording of a heavy combat robot collapsing in one broad, rounded explosion. A deep rolling boom around 120 Hz swells beneath rough steel buckling, loose panels vibrating and scattered fragments rattling together. The weight peaks within half a second, then recedes steadily into a faint earthy rumble through 1.6 seconds. No sharp crack, ringing note, victory jingle, gunfire, voices, music or background ambience. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Kill-g.wav). I folded to mono, cut at 0.084 s, reduced the low band below 65 Hz by 5 dB and raised 105 to 190 Hz by 3 dB and 920 to 2400 Hz by 5 dB, faded the edges and set linear gain before the 1.6 s Vorbis export.
- **Ours:** `Kill-g.ogg` At 0.02 s, decay 1.47 s. Whole 56/20/18/5, treble -16 dB and peaks at 117, 47 and 375 Hz. Start 5% and 1%, ring 0%.
- **Critic:** passed on try 1. The 117 Hz boom falls in the measured 100 to 160 Hz range. The match did not isolate decay or treble.

### Ram

- **Reference:** read, [Robocraft Tesla introduction](https://www.moddb.com/games/robocraft/news/robocraft-tanks-are-rollin-out). Early blades discharged once on contact.
- **Reference:** read, [Maximum Loadout](https://www.moddb.com/games/robocraft/news/robocraft-maximum-loadout). Later contact damage continued. Isolate the first collision before sustained grinding.
- **Reference:** read, [RoboCo collision design](https://www.roboco.co/devblog/crashes-thuds-and-squeaks-oh-my/). The system considers both objects, their speed and direction.
- **Reference:** measured, [a robot with a ram in Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), 1:57: the two robots touch at 117.9 s and push until 119.4 s. In the first 0.2 s nothing gets louder. What rises after 0.4 s comes with the next shots. So here the collision has almost no sound of its own. It is one collision, we found no second one
- **Reference:** measured, [metal in a car crash](https://www.youtube.com/watch?v=JbbpI4nh8kE), 0:00: one slam at 0.67 s, 65/12/12/12 at 47, 188 and 563 Hz, then crushed metal, 48/17/22/13. It runs for 2.7 s, so ours takes only the start
- **Built on:** [crushed steel in a car crash](https://www.youtube.com/watch?v=JbbpI4nh8kE), 0.7 s
- **Idea:** Take only the first slam. The Robocraft contact was masked, so use the measured vehicle collision for the crunch.
- **Prompt:** One close, hard collision between two heavy steel vehicles. Immediate deep chassis slam around 50 Hz fused with a bright crunch of buckling sheet metal. Brief frame vibrations around 165 and 235 Hz carry a crisp metallic rattle as the steel folds. Lose 20 dB by half a second and fade cleanly by 0.6 seconds. No second impact. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Ram-g.wav). I folded to mono, cut at 0.376 s, reduced the low band below 146 Hz by 2 dB and raised 960 to 18000 Hz by 4 dB, faded the edges and set linear gain before the 0.6 s Vorbis export.
- **Ours:** `Ram-g.ogg` One collision at 0.02 s, down 20 dB after 0.52 s. Whole 65/26/7/2, treble -21 dB, strongest at 94, 281 and 539 Hz.
- **Critic:** passed on try 1. The reference decays in 0.50 s. The 539 Hz peak is within 12% of 609 Hz.

### PartBreak

- **Reference:** read, [Robocraft damage feedback](https://store.steampowered.com/news/posts/?appids=301520&enddate=1534434457). Losing a joint can detach several blocks at once. Focus on separation before the pieces hit ground.
- **Reference:** read, [All Metal](https://www.asoundeffect.com/wp-content/uploads/2020/05/All-Metal-Metadata.pdf). AMTL-035 lists a 1.9 s armor crash and AMTL-069 a longer strike with a ringing overtone.
- **Reference:** read, [Battlefield 1 audio team](https://www.asoundeffect.com/battlefield-1-sound/). Fragments and the initial pressure event play separate roles in conveying force.
- **Reference:** measured, [a robot blows up in Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), 1:50: at 110.6 s the cubes fly apart, and every band rises at once by 5 to 11 dB for 0.2 s, 64/20/14/3 at 47, 188, 281 and 633 Hz. After 0.4 s it is back in the fight. This is the whole robot. We found no moment where a single joint can be heard, because the cubes come off with the hit itself
- **Reference:** measured, [metal that breaks](https://www.youtube.com/watch?v=W7VKQQPk7bg), 0:00: 79/19/2/0 at 47 and 352 Hz, then torn metal for 2 s, 41/23/27/10
- **Built on:** [Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), 110.7 s
- **Idea:** Let the steel tear inside the main burst and scatter smaller pieces through a declining tail.
- **Prompt:** Close outdoor field recording of a loaded machine losing a massive section of armor. A heavy muffled explosion crumples the whole assembly. A bright, ragged steel rip cuts through the rolling blast, bolts and loose steel pieces chatter in a single cascade over a chesty thud. The weight falls away over a second, leaving loose fragments fading by two seconds. No separate snap or ringing. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/PartBreak-h.wav). I folded to mono, cut at 0.145 s, reduced the low band below 138 Hz by 1 dB and raised 920 to 14000 Hz by 3 dB, faded the edges and set linear gain before the 2.2 s Vorbis export.
- **Ours:** `PartBreak-h.ogg` At 0.04 s, decay 0.96 s. Whole 64/28/8/1, treble -26 dB and peaks at 141, 94 and 563 Hz. Start 2% and 1%, ring 12%.
- **Critic:** passed on try 2. Try 1 had less than 1% above 3 kHz. Try 2 has a softer onset than G with audible fragments.

Previous G version, returned by Justin.

- **Previous reference:** [Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), separation at 110.7 s
- **Idea:** The clip shows a whole robot. Use one compact rupture with a restrained blast for the joint. Fragments separate without a second landing.
- **Prompt:** One continuous 2.2-second mech armor rupture. At the first instant, steel shears violently with a bright ripping snap fused to a restrained, deep explosive thump. One peak. A heavy 50 Hz rumble with resonant steel around 300 Hz rolls away uninterrupted, dropping 20 dB by 0.8 seconds, fading smoothly to silence. Clean, crisp detail. No separate impacts, debris landings, distortion or music. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/PartBreak-g.wav). I folded to mono, cut at 0.222 s, cut the low band below 120 Hz by 3 dB, faded the edges and set linear gain before the 2.2 s Vorbis export.
- **Ours:** `PartBreak-g.ogg` One burst at 0.03 s. Down 20 dB after 0.71 s. Whole 74/11/9/6, treble -15 dB, strongest at 47, 188 and 328 Hz.
- **Previous critic:** passed the old checks on try 2. Try 1 split into two bursts. Try 2 matches the reference pitches at 47 and 188 Hz.

### ShieldHit

- **Reference:** read, [Freejam electroplates](https://store.steampowered.com/news/posts/?appids=301520&enddate=1406382336&feed=steam_community_announcements). A full depletion triggers an alarm. Find a shield that survives the shot to avoid sampling the wrong event.
- **Reference:** read, [Robocraft discs](https://www.moddb.com/games/robocraft/news/robocraft-maximum-loadout). Check an enemy round stopping at the disc. Friendly shots pass through.
- **Reference:** read, [Apex Legends team](https://www.asoundeffect.com/apex-legends-sound/). The Bubble Shield states use a synthesizer with further movement and texture processing.
- **Reference:** measured, [a shield that holds in Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), 1:56: the shot lands at 116.75 s, the bubble flashes white and turns blue, and the robot drives on. It rises 7 to 12 dB from 63 to 250 Hz, 8 dB at 500 to 630 Hz and up to 8 dB at 1,250 to 2,000 Hz, 82/10/5/2, strongest at 70, 328 and 727 Hz, and is gone after 0.5 s. No crackle on top
- **Reference:** measured, [behind the shield in Robocraft](https://www.youtube.com/watch?v=UE1vkCr-D0k), 0:03: whoever posted it writes that the shield puts a filter and a flanger on everything you hear. Shots start with 85/14/0/0 under the shield, and with 64/16/15/5 after it is gone at 7.7 s. So a shield sounds muffled from inside
- **Built on:** [Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), 116.8 s
- **Idea:** Use the impact that leaves the shield standing. The air disperses around the stopped shot.
- **Prompt:** Close field recording of a high-pressure pneumatic blast arrested by a flexible shock barrier. Deep broad thud right at the beginning spreads smoothly into a full second of airy electric hiss and low vibration, like energy passing through a protective membrane. Keep the hiss clear and the low pulse prominent, then ease into silence. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/ShieldHit-g.wav). I folded to mono, cut at 0.127 s, cut the low band below 109 Hz by 4 dB and raised 210 to 790 Hz by 5 dB, faded the edges and set linear gain before the 0.9 s Vorbis export.
- **Ours:** `ShieldHit-g.ogg` One impact at 0.02 s, down 20 dB in 0.38 s. Whole 68/20/6/6 at 94, 492 and 328 Hz. Start 10% and 6%, ring 6%.
- **Critic:** passed on fresh review of the retained recording after the corrected 0.35 to 0.9 s criterion. The 328 Hz peak matches, and the corrected reference excludes treble.

### Flak

- **Reference:** measured, [Flak cannon](https://www.youtube.com/watch?v=CPFPapvGQq0&t=3s), 0:03: At 3.4 s one report out of fourteen falls 20 dB in 0.4 s. Whole 56/41/4/0. Peaks at 70, 141, 234 and 328 Hz. Measurements from [MEASURED.md](MEASURED.md).
- **Built on:** [Flak cannon](https://www.youtube.com/watch?v=CPFPapvGQq0&t=3s), 3.4 s
- **Idea:** Give the shot a hollow barrel sound and let it die before the next one fires.
- **Prompt:** One long-barrel anti-aircraft cannon shot. Hard hollow thunk into a deep pressure bang, a short breech clank buried in the recoil, then a low barrel resonance that dies quickly. Smooth highs. Leave space before the next shot. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Flak-g.wav). I folded to mono, cut at 0.059 s, cut below 180 Hz by 5 dB, raised 200 to 800 Hz by 5 dB and 3000 to 20000 Hz by 6 dB, faded the edges and set linear gain before the 0.6 s Vorbis export.
- **Ours:** `Flak-g.ogg` Starts at 0.02 s and falls 20 dB in 0.48 s. Whole 37/56/5/1, -24 dB above 6 kHz. Peaks at 70, 258 and 422 Hz. Start 5% and 2%, ring 0%.
- **Critic:** passed by measurement. The 70 Hz peak matches and the report fades within the 0.6 s firing interval.
- **Prompt:** Start immediately. A loud lone cannon report from a long gun barrel in a field. One hollow punchy bang then a short low barrel resonance falling off steadily by half a second. Real full frequency gunshot recording without secondary sounds. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Flak-h.wav). Folded to mono, trimmed at 0.029 s, adjusted 0 to 150 Hz by -2 dB, 3000 to 20000 Hz by +3 dB, faded the edges and set linear gain for a 0.6 s Vorbis export.
- **Ours:** `Flak-h.ogg` Report decays in 0.50 s. Whole 59/34/4/3, treble -21 dB, peaks at 164, 47 and 352 Hz. Start 6% and 3%, ring 1%, rise 0 dB.
- **Critic:** passed for Flak-h. The 4.8 dB second rise in G is gone.
- **Prompt:** Start immediately. A loud lone cannon report from a long gun barrel in a field. One hollow punchy bang then a short low barrel resonance falling off steadily by half a second. Real full frequency gunshot recording without secondary sounds. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Flak-i.wav). Folded to mono, trimmed at 0.029 s, adjusted 0 to 150 Hz by -2 dB, 3000 to 20000 Hz by +3 dB, faded the edges and set linear gain for a 0.6 s Vorbis export.
- **Ours:** `Flak-i.ogg` I shortened Flak-h.ogg by cutting 55 to 95 ms and joining over 15 ms with equal power, leaving 55 ms of silence at the end. Whole 62/31/4/2, treble -22 dB, peaks 164, 47 and 352 Hz, decay 0.45 s.
- **Critic:** passed the second bang test. Rebound fell from 12.1 to 3.7 dB.

### Drone

- **Reference:** measured, [Light machine gun](https://www.youtube.com/watch?v=RjNT6biuqNk&t=0s), 0:00: At 0.9 s the burst gives 61/18/13/7 with peaks at 47, 305, 422 and 563 Hz. Each shot lasts about 0.1 s. From [MEASURED.md](MEASURED.md).
- **Built on:** [Light machine gun](https://www.youtube.com/watch?v=RjNT6biuqNk&t=0s), 0.9 s
- **Idea:** Separate a compact mechanical report from the burst and let its tail clear quickly.
- **Prompt:** One compact light machine gun shot. A dry, punchy pop with a brief low pressure pulse and a small steel bolt cycling within the first 0.1 s. A faint mechanical decay fades cleanly. No burst, motor whine or heavy boom. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Drone-g-3.wav). Folded to mono, trimmed at 0.021 s, adjusted 0 to 55 Hz by +6 dB, 365 to 550 Hz by +6 dB, 1200 to 1800 Hz by -5 dB, 3000 to 20000 Hz by -5 dB, faded edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Drone-g-3.ogg` One shot decays in 0.09 s. Whole 60/26/6/8, treble -12 dB, peaks 188, 70 and 445 Hz. Start 14% and 8%, too short for ring. Rise 0 dB.
- **Critic:** passed for take 3. The 445 Hz peak matches 422 Hz within tolerance.
- **Prompt:** Single punchy report of one light machine gun shot close up. Full low pressure pop and crisp midrange crack together then faint action chatter. One tenth of a second dry report, short clean fade. No burst or echo. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Drone-g-2.wav). Folded to mono, trimmed at 0.047 s, adjusted 3000 to 20000 Hz by +3 dB, faded edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Drone-g-2.ogg` One shot decays in 0.12 s. Whole 53/34/7/5, treble -15 dB, peaks 47, 516 and 563 Hz. Start 3% and 1%, too short for ring. Rise 0 dB.
- **Critic:** passed for take 2. The two peaks at 47 and 563 Hz match the burst.
- **Prompt:** Single punchy report of one light machine gun shot close up. Full low pressure pop and crisp midrange crack together then faint action chatter. One tenth of a second dry report, short clean fade. No burst or echo. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Drone-g-1.wav). Folded to mono, trimmed at 0.021 s, adjusted 0 to 160 Hz by +3 dB, 175 to 450 Hz by -3 dB, 800 to 3000 Hz by +4 dB, 3000 to 20000 Hz by +6 dB, faded the edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Drone-g-1.ogg` One shot in 0.30 s. Decay 0.09 s. Whole 51/36/11/2, treble -19 dB, peaks at 47, 164 and 117 Hz. Start 3% and 1%, too short for ring. Rise 0 dB.
- **Critic:** passed for take 1 using the same prompt as take 2. The 47 Hz peak matches and the shot fits the 0.10 s interval.

### CloakOn

- **Reference:** measured, [Spy watch engages](https://www.youtube.com/watch?v=e-KckG7pONI&t=2s), 0:02: At 2.7 s, whole 54/26/16/5 with a 117 Hz body. From [MEASURED.md](MEASURED.md).
- **Built on:** [Spy watch engages](https://www.youtube.com/watch?v=e-KckG7pONI&t=2s), 0:02
- **Idea:** Fold the higher air sound into a low hum in 0.6 seconds.
- **Prompt:** Instant science fiction camouflage field engages. A sustained breathy suction rush with low bass whoosh and static together for 0.6 seconds, deep electric rumble gradually swallowed up by silence. Weight and air texture in equal measure. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/CloakOn-g.wav). Folded to mono, trimmed at 0.218 s, adjusted 0 to 190 Hz by +5 dB, 300 to 1850 Hz by +6 dB, 2000 to 20000 Hz by -6 dB, faded the edges and set linear gain for a 0.6 s Vorbis export.
- **Ours:** `CloakOn-g.ogg` A 0.50 s decay. Whole 47/33/13/8, above 6 kHz -13 dB. Peaks 47, 328 and 281 Hz. Attack 74% and 66%, ring 20%, rise 0.1 dB.
- **Critic:** passed for cloak activation. The bright air falls into the low hum. The sharpness and ring limits apply to impacts.

### DoorShut

- **Reference:** measured, [Sliding steel door](https://www.youtube.com/watch?v=o5lCB4aG97Q&t=0s), 0:00: The travel from 0.1 s lasts two seconds, 96/4/0/0 with 47, 281, 398 and 633 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Sliding steel door](https://www.youtube.com/watch?v=o5lCB4aG97Q&t=0s), 0:00
- **Idea:** Give the rollers weight and let the latch settle quietly.
- **Prompt:** Starts instantly. A motor pulls two massive steel hangar doors together. Heavy rollers grind along rails for two seconds, slowing to a crawl. Make the slide the loudest part, with a deep 47 Hz rumble and enough gritty midrange for phone speakers. The halves meet softly, then two bolts lock in sequence with quiet, low clunks by three seconds. No slam or sharp metallic ringing. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/DoorShut-g.wav). Folded to mono, trimmed at 0.200 s, adjusted 0 to 190 Hz by +6 dB, 220 to 720 Hz by +2 dB, 800 to 3100 Hz by -6 dB, 3100 to 20000 Hz by -4 dB, lowered the final latch 11 dB from 2.36 s, faded the edges and set linear gain for a 3 s Vorbis export.
- **Ours:** `DoorShut-g.ogg` Motion begins at 0.06 s. The latches at 2.20 and 2.46 s each measure 5 dB below travel. Whole 80/14/4/2, treble -23 dB, peaks at 117, 305 and 398 Hz. Combined decay 2.54 s. Start 0% and 0%, ring 30%, rise 18.3 dB.
- **Critic:** passed as a multi-stage door, with the audible motor and rails leading the two quieter bolts.

### RepairBeam

- **Reference:** measured, [Medigun](https://www.youtube.com/watch?v=bByYTPE66Lg&t=3s), 0:03: The steady hum measures 97/2/0/0, peaks 47, 211, 281 and 352 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Medigun](https://www.youtube.com/watch?v=bByYTPE66Lg&t=3s), 0:03
- **Idea:** Keep a 120 Hz hum with soft electrical overtones and a gentle pulse.
- **Prompt:** A steady warm Tesla coil hum centered at 120 Hz, already running from the start. Soft, faint overtones reach 1 kHz. Let the volume swell and recede gently once every three seconds. Keep the hum continuous with no startup, shutdown, crackle, sparks or zaps. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/RepairBeam-g.wav). Folded to mono, trimmed at 0.650 s, applied a 6 dB low shelf through 185 Hz tapering to -6 dB from 200 Hz upward, joined the ends with a 0.25 s equal-power crossfade and rotated by 1.5 s and set linear gain for a 3 s Vorbis export.
- **Ours:** `RepairBeam-g.ogg` Steady three-second loop. Whole 79/19/1/1, treble -24 dB, peaks 188, 305 and 70 Hz. Start 1% and 1%, ring 98%, rise 2.6 dB.
- **Critic:** passed for a continuous hum. The 120 Hz component sits under a stronger overtone. The seam has no gap.

### CloakOff

- **Reference:** measured, [Spy watch releases](https://www.youtube.com/watch?v=e-KckG7pONI&t=5s), 0:05: At 5.4 s, whole 53/25/16/6 with a 117 Hz body. From [MEASURED.md](MEASURED.md).
- **Built on:** [Spy watch releases](https://www.youtube.com/watch?v=e-KckG7pONI&t=5s), 0:05
- **Idea:** Open the field with an airy tear over a low motor hum.
- **Prompt:** One sharp little tear of soft static right at the start dissolving immediately into a rumbling low frequency electric whoosh. The low growl opens outward and fades through 0.6 seconds like a science fiction forcefield disengaging. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/CloakOff-g.wav). Folded to mono, trimmed at 0.091 s, adjusted 85 to 136 Hz by +3 dB, 210 to 300 Hz by -2 dB, 650 to 3000 Hz by +6 dB, faded the edges and set linear gain for a 0.6 s Vorbis export.
- **Ours:** `CloakOff-g.ogg` Combined decay 0.54 s. Whole 71/24/1/4, treble -15 dB, peaks 141, 234 and 469 Hz. Start 26% and 21%, ring 65%, rise 3.1 dB.
- **Critic:** passed as a release. A brief static tick opens into the low sound. The strongest pitch falls within a quarter of the reference.
- **Prompt:** Instant science fiction camouflage field engages. A sustained breathy suction rush with low bass whoosh and static together for 0.6 seconds, deep electric rumble gradually swallowed up by silence. Weight and air texture in equal measure. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/CloakOff-h.wav). Folded to mono, trimmed at 0.218 s, adjusted 0 to 75 Hz by +1 dB, 85 to 163 Hz by +6 dB, 300 to 1850 Hz by +6 dB, 2000 to 20000 Hz by -6 dB, faded the edges and set linear gain for a 0.6 s Vorbis export.
- **Ours:** `CloakOff-h.ogg` The first 55 ms of CloakOff-g.ogg at 75% of the following peak blend into 570 ms from the CloakOn recording over 25 ms. Whole 42/35/15/8, treble -13 dB, peaks 94, 47 and 328 Hz, decay 0.50 s.
- **Critic:** passed with a static tear opening into a low swell and no whine.

### Scattergun

- **Reference:** measured, [M90 shotgun](https://www.youtube.com/watch?v=BtxlwAq11KA&t=3s), 0:03: At 3.9 s the report falls 20 dB in 0.85 s with bands 42/32/18/8. From [MEASURED.md](MEASURED.md).
- **Built on:** [M90 shotgun](https://www.youtube.com/watch?v=BtxlwAq11KA&t=3s), 0:03
- **Idea:** Keep one bright crack with a broad tail.
- **Prompt:** Start immediately with a big crashing, single shotgun blast in a canyon. Broad, bright coarse midrange, deep bass punch. A long, loud, smooth wash of reverberation carries under the same blast for a whole second. Clean natural recording. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Scattergun-g.wav). Folded to mono, trimmed at 0.028 s, adjusted 0 to 95 Hz by -4 dB, 120 to 220 Hz by +5 dB, 720 to 900 Hz by +5 dB, 1350 to 1650 Hz by +5 dB, faded the edges and set linear gain for a 1 s Vorbis export.
- **Ours:** `Scattergun-g.ogg` Single report decays in 0.61 s. Whole 25/39/32/4, treble -19 dB, peaks 164, 328 and 820 Hz. Start 7% and 2%, ring 0%, rise 0 dB.
- **Critic:** passed for a bright attack with a smooth echo. The pump is not separately audible.

### Countdown

- **Reference:** measured, [Lobby timer](https://www.youtube.com/watch?v=y8Czfreo90w&t=3s), 0:03: At 3.2 s one tick measures 0/0/99/1 with a 2016 Hz peak. From [MEASURED.md](MEASURED.md).
- **Built on:** [Lobby timer](https://www.youtube.com/watch?v=y8Czfreo90w&t=3s), 0:03
- **Idea:** Lower the beep an octave for a friendly countdown repeated at one-second intervals.
- **Prompt:** A quick game notification ping. Immediate hit of a resonant china mug tapped with a metal spoon, light glassy ring with many warm overtones around 1100 hertz. Fades softly for half a second, no repeat. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [contact WAV](raw/Countdown-g-contact.wav). Used 26 ms from 0.047 s with short fades at 57% of the following beep's peak.
- **Prompt:** Starts at once, one friendly electronic lobby timer tick lasting 0.30 seconds. Soft rounded onset, a clear warm ping near 1000 Hz with a faint bright overtone, then a smooth fade to silence. Light and expectant, dry, clean, isolated. No repeats or alarm. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Countdown-g.wav). Folded to mono, trimmed at 0.021 s, used no EQ, faded the edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Countdown-g.ogg` The 26 ms contact comes first, immediately followed by the beep. Combined decay 0.26 s. Whole 0/0/100/0, treble -29 dB, peaks 1055, 938 and 1172 Hz. Start 92% and 2%, too short for ring, rise 0 dB.
- **Critic:** passed for a short tick at the lower octave. The two sound recordings play in sequence.
- **Prompt:** A single science fiction sonar scan sound. Deep percussive button thump and a sparkling glass blip together, airy fizz ringing away for half a second. Detailed broadband digital interface sound with a clear one kilohertz ping, dry and close, no echo. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Countdown-h.wav). Folded to mono, trimmed at 0.021 s, adjusted 5200 to 20000 Hz by +3 dB, faded the edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Countdown-h.ogg` The first 160 ms from raw/Countdown-g.wav at 0.021 s lead into 230 ms of the sonar recording at 64% peak through a 90 ms crossfade. I used the permitted 200 Hz wide notch at 10240 Hz on the sonar. Whole 0/0/99/0, treble -30 dB, peaks 1055, 961 and 891 Hz, decay 0.23 s.
- **Critic:** passed with three tones and no whine. I listened to ten ticks one second apart.
- **Prompt:** Starts immediately. Single short resonant wooden xylophone strike at 1050 Hz with strong simultaneous woody overtones near 2100 Hz. Sweet gentle tap that rings for 0.30 seconds then fades. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Countdown-i.wav). Folded to mono, trimmed at 0.0280 s, adjusted 0 to 800 Hz by -6 dB, 800 to 3000 Hz by +6 dB, faded the edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Countdown-i.ogg` I used a 150 ms wooden strike at 165% of the following tone's peak and 235 ms from raw/Countdown-g.wav at 0.021 s with an 85 ms equal-power crossfade. Whole 0/7/92/1, treble -26 dB, peaks 1055, 2461 and 375 Hz, decay 0.28 s.
- **Critic:** passed with two tones overall and six in the loudest 90 ms. No whine. I listened to ten repetitions at one-second intervals.
- **Prompt:** Starts immediately. Single short resonant wooden xylophone strike at 1050 Hz with strong simultaneous woody overtones near 2100 Hz. Sweet gentle tap that rings for 0.30 seconds then fades. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Countdown-i.wav). Folded to mono, trimmed at 0.0280 s, adjusted 0 to 800 Hz by -6 dB, 800 to 3000 Hz by +6 dB, faded the edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Countdown-j.ogg` Same 150 ms wooden strike and 235 ms ring from raw/Countdown-g.wav at 0.021 s as Countdown-i, blended over 85 ms with the ring reduced 12 dB. Whole 0/23/74/3, treble -21 dB, peaks 2461, 375 and 1055 Hz, decay 0.27 s.
- **Critic:** passed the D12240815 correction with six tones in the loudest 90 ms.
- **Prompt k:** [Original](raw/Countdown-k.wav) Intimate field recording of a slightly out-of-tune antique upright piano. One single short A5 key struck once, warmly and playfully, then damped. Three unison strings slightly out of tune resonate with a rich sparkling woody attack, lots of audible rapid flutter and metallic string buzz. Soft mechanical clunk of the felt-covered hammer, faint rattle of the action in the resonant soundboard. A third of a second. No other notes or voices.
- **Made with:** Codex Sound, one continuous recording. Mono, trim 275–575 ms, 60 ms linear end fade and gain. No EQ or joins.
- **Ours:** `Countdown-k.ogg` 96.03% in range, five tones at peak, 29% bare line, decay 0.25 s, peak -3.06 dB. Play once a second for ten seconds.
- **Critic:** passed the five checks in D12240815 at 19:20 UTC on December 27. No whine. The timer sets the rhythm only. The new test requires a majority between 400 and 1500 Hz.
- **Prompt l:** [Original](raw/Countdown-l.wav) A field recording of one resonant plunk from the loose spring of a clockwork toy clock. Its small winding key is released once against soft felt, and the steel spring makes a warm hollow musical twang, like a rubber band stretched over a small wooden box. Several warbling metallic resonances and tiny moving gears audible together, playful, gentle rounded attack with a strong lingering midrange sound for half a second. No other events, speech or background.
- **Made with:** Codex Sound, one continuous recording. Mono, trim 380–680 ms, 60 ms linear end fade and gain. No EQ or joins.
- **Ours:** `Countdown-l.ogg` 82.52% in range, three tones at peak, 0% bare line, decay 0.11 s, peak -3.09 dB. Play once a second for ten seconds.
- **Critic:** passed the five checks in D12240815 at 19:20 UTC on December 27. No whine. The timer sets the rhythm only. The new test requires a majority between 400 and 1500 Hz.

### Blade

- **Reference:** measured, [Ronin sword](https://www.youtube.com/watch?v=iNtdZrjeISk&t=4s), 0:04: At 4.1 s the cut lasts 0.9 s. Whole 83/14/3/1, peaks 47, 117, 258 and 773 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Ronin sword](https://www.youtube.com/watch?v=iNtdZrjeISk&t=4s), 0:04
- **Idea:** The low strike carries the steel scrape.
- **Prompt:** Starts immediately with one huge low steel crunch and forceful scraping growl of a heavy industrial blade tearing through thick metal. Loud sustained pressure grinding sound underneath the initial blunt impact, lasting 0.9 seconds total, continuously fading. No metallic ring, no secondary hits. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Blade-g.wav). Folded to mono, trimmed at 0.048 s, adjusted 0 to 175 Hz by +1 dB, 3000 to 20000 Hz by +6 dB, faded the edges and set linear gain for a 0.9 s Vorbis export.
- **Ours:** `Blade-g.ogg` Whole 68/31/0/1, treble -27 dB, peaks 141, 47 and 492 Hz, decay 0.83 s.
- **Critic:** passed with a 0.4 dB rebound and 17% ring. The low mids are 17 percentage points stronger than the reference.
- **Prompt:** Starts immediately with one huge low steel crunch and forceful scraping growl of a heavy industrial blade tearing through thick metal. Loud sustained pressure grinding sound underneath the initial blunt impact, lasting 0.9 seconds total, continuously fading. No metallic ring, no secondary hits. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Blade-g.wav). Folded to mono, trimmed at 0.1180 s, adjusted 800 to 22000 Hz by +6 dB, 205 to 795 Hz by -3 dB, faded the edges and set linear gain for a 0.9 s Vorbis export.
- **Ours:** `Blade-h.ogg` I kept 260 ms from the earlier blow, beginning 70 ms later. The scrape from 0.029 s of the second recording lasts 740 ms at 51% of the blow peak with a 100 ms equal-power crossfade. Whole 67/22/5/5, treble -19 dB, peaks 117, 47 and 234 Hz, decay 0.60 s.
- **Critic:** passed with a 1% ring and no rebound. The blow is immediate, followed by grinding steel.
- **Prompt:** Starts instantly. Loud heavy metallic crash followed by a rough scraping sword grinding along steel plate and dying away in 0.9 seconds. Low rumble with lots of gritty metal texture. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Second recording [WAV](raw/Blade-h-scrape.wav).

### Turn

- **Reference:** measured, [Second latch click](https://freesound.org/people/j_soundeffects/sounds/635996/), 0:00.26: Whole 4/71/18/7, 60 ms decay and a 633 Hz peak. From [MEASURED.md](MEASURED.md).
- **Built on:** [Second latch click](https://freesound.org/people/j_soundeffects/sounds/635996/), 0:00.26
- **Idea:** A single light detent for rotating a part.
- **Prompt:** Starts immediately. Single 0.3 second pneumatic dart launch, quick rising motor whine around 700 Hz heard through an airy hiss, light and nimble. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Turn-g.wav). Folded to mono, trimmed at 0.0310 s, adjusted 200 to 800 Hz by +4 dB, 800 to 3000 Hz by -3 dB, faded the edges and set linear gain for a 0.12 s Vorbis export.
- **Ours:** `Turn-g.ogg` Whole 2/74/20/4, treble -26 dB, peaks 633, 305 and 797 Hz, decay 0.05 s.
- **Critic:** passed as a single light click with 12 tones.

### UiHover

- **Reference:** measured, [Side menu slides out](https://www.youtube.com/watch?v=gzqEDOwoxQA&t=12s), 0:12.8: Whole 4/2/4/90 with a peak at 12258 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Side menu slides out](https://www.youtube.com/watch?v=gzqEDOwoxQA&t=12s), 0:12.8
- **Idea:** Keep a soft breath of air at 60 ms. Stay under the menu limit of 50% above 3 kHz.
- **Prompt:** A single huge suspended steel hull panel is struck once with a massive iron sledge. Bright metallic impact with a long booming low ringing sustain, the entire steel chamber vibrates like a giant industrial gong. The bass rumble and metal groan remain strong and clear for two full seconds, slowly diminishing, with fine shimmering treble in the ringing tail. Close perspective. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/UiHover-g.wav). Folded to mono, trimmed at 0.1250 s, adjusted 200 to 800 Hz by +2 dB, 800 to 3150 Hz by -3 dB, 3150 to 10750 Hz by -2.5 dB, 10750 to 10950 Hz by +6 dB, 10950 to 24000 Hz by -2.5 dB, faded the edges and set linear gain for a 0.06 s Vorbis export.
- **Ours:** `UiHover-g.ogg` Whole 17/19/21/43, treble -4 dB, peaks 10852, 70 and 398 Hz, decay 0.04 s.
- **Critic:** passed with 27 tones, no whine and air on both edges.
- **Prompt:** A short loud science fiction dart swooshing past. Continuous compressed air hiss with a rising electric motor whine around 650 to 900 hertz. Quick soft whoosh with a mechanical buzz, rises and dies away in a third of a second. No impact. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/UiPress-g.wav). Folded to mono, trimmed at 0.3200 s, adjusted 0 to 3000 Hz by +6 dB, 3000 to 24000 Hz by -6 dB, faded the edges and set linear gain for a 0.06 s Vorbis export.
- **Ours:** `UiHover-h.ogg` A 12 ms fade in and 30 ms fade out. Whole 0/5/44/51, treble -5 dB, peaks 1523, 1711 and 2906 Hz, decay 0.04 s.
- **Critic:** passed under D12240815's exact recipe. Its 51% high share exceeds the general limit by one point and the peaks differ. 62 tones overall and 44 in the loudest window, no whine.

### UiPress

- **Reference:** measured, [Menu arrow click](https://www.youtube.com/watch?v=gzqEDOwoxQA&t=10s), 0:10.8: Whole 6/5/2/88 with a 9914 Hz peak. From [MEASURED.md](MEASURED.md).
- **Built on:** [Menu arrow click](https://www.youtube.com/watch?v=gzqEDOwoxQA&t=10s), 0:10.8
- **Idea:** Add a firm body to the airy menu sound so the press comes through on a phone.
- **Prompt:** A short loud science fiction dart swooshing past. Continuous compressed air hiss with a rising electric motor whine around 650 to 900 hertz. Quick soft whoosh with a mechanical buzz, rises and dies away in a third of a second. No impact. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/UiPress-g.wav). Folded to mono, trimmed at 0.2350 s, adjusted 0 to 200 Hz by +5 dB, 200 to 800 Hz by +0 dB, 3000 to 7960 Hz by -6 dB, 7960 to 8020 Hz by +6 dB, 8020 to 24000 Hz by -6 dB, 800 to 3000 Hz by +2 dB, faded the edges and set linear gain for a 0.15 s Vorbis export.
- **Ours:** `UiPress-g.ogg` Whole 14/24/17/45, treble -4 dB, peaks 47, 797 and 7992 Hz, decay 0.12 s.
- **Critic:** passed with 83 tones and no whine.
- **Prompt:** A short loud science fiction dart swooshing past. Continuous compressed air hiss with a rising electric motor whine around 650 to 900 hertz. Quick soft whoosh with a mechanical buzz, rises and dies away in a third of a second. No impact. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/UiPress-g.wav). Folded to mono, trimmed at 0.2350 s, adjusted 0 to 200 Hz by +5 dB, 800 to 3000 Hz by +2 dB, 3000 to 24000 Hz by -6 dB, faded the edges and set linear gain for a 0.15 s Vorbis export.
- **Ours:** `UiPress-h.ogg` Whole 15/26/18/41, treble -5 dB, peaks 47, 797 and 633 Hz, decay 0.12 s. Removed the boost at 7960 to 8020 Hz.
- **Critic:** passed under D12240815's specific edit. The natural peaks miss the general pitch rule. 89 tones overall and 46 during the loudest 90 ms, no whine.

### Place

- **Reference:** measured, [Glove box latch closes](https://freesound.org/people/j_soundeffects/sounds/635997/), 0:00.05: Whole 1/43/17/40 with a 50 ms decay. From [MEASURED.md](MEASURED.md).
- **Built on:** [Glove box latch closes](https://freesound.org/people/j_soundeffects/sounds/635997/), 0:00.05
- **Idea:** Use three soft separate clunks for a block locking into the grid. Reduce the high end for repeated use.
- **Prompt:** Starts immediately, 5.5 seconds seamless loop of constant speed electric roller skates on pavement. Low rolling rumble mixed with a steady 300 Hz motor whirr and gentle airy friction. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Place-g-1.wav). Folded to mono, trimmed at 0.4290 s, adjusted 0 to 190 Hz by -4 dB, 800 to 3000 Hz by +3 dB, 3000 to 20000 Hz by +1 dB, faded the edges and set linear gain for a 0.35 s Vorbis export.
- **Ours:** `Place-g-1.ogg` Whole 18/42/32/9, treble -13 dB, peaks 305, 141 and 1805 Hz, decay 0.04 s. Fade from 35 to 95 ms then silence.
- **Critic:** passed as one of three different mechanical contacts from the same recording.
- **Prompt:** Starts immediately, 5.5 seconds seamless loop of constant speed electric roller skates on pavement. Low rolling rumble mixed with a steady 300 Hz motor whirr and gentle airy friction. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Place-g-1.wav). Folded to mono, trimmed at 1.2557 s, adjusted 0 to 190 Hz by -4 dB, 800 to 3000 Hz by +3 dB, 3000 to 20000 Hz by +1 dB, faded the edges and set linear gain for a 0.35 s Vorbis export.
- **Ours:** `Place-g-2.ogg` Whole 17/54/23/6, treble -14 dB, peaks 141, 797 and 492 Hz, decay 0.04 s. Fade from 35 to 95 ms then silence.
- **Critic:** passed as one of three different mechanical contacts from the same recording.
- **Prompt:** Starts immediately, 5.5 seconds seamless loop of constant speed electric roller skates on pavement. Low rolling rumble mixed with a steady 300 Hz motor whirr and gentle airy friction. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Place-g-1.wav). Folded to mono, trimmed at 2.7485 s, adjusted 0 to 190 Hz by -4 dB, 800 to 3000 Hz by +3 dB, 3000 to 20000 Hz by +1 dB, faded the edges and set linear gain for a 0.35 s Vorbis export.
- **Ours:** `Place-g-3.ogg` Whole 9/63/24/4, treble -16 dB, peaks 258, 352 and 633 Hz, decay 0.04 s. Fade from 35 to 95 ms then silence.
- **Critic:** passed as one of three different mechanical contacts from the same recording.

### Remove

- **Reference:** measured, [Glove box latch opens](https://freesound.org/people/j_soundeffects/sounds/635996/), 0:00.05: Whole 3/60/18/19 with two clicks 210 ms apart. From [MEASURED.md](MEASURED.md).
- **Built on:** [Glove box latch opens](https://freesound.org/people/j_soundeffects/sounds/635996/), 0:00.05
- **Idea:** Open the same lock with two lower clicks and a quieter release.
- **Prompt:** Starts immediately, 5.5 seconds seamless loop of constant speed electric roller skates on pavement. Low rolling rumble mixed with a steady 300 Hz motor whirr and gentle airy friction. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Place-g-1.wav). Folded to mono, trimmed at 1.8227 s, adjusted 0 to 180 Hz by -5 dB, 800 to 3000 Hz by +4 dB, 3000 to 20000 Hz by +2 dB, faded the edges and set linear gain for a 0.4 s Vorbis export.
- **Ours:** `Remove-g.ogg` The first 90 ms lead into a 120 ms gap and a second 105 ms cut at 3.2119 s at 80% peak, then silence. Whole 17/53/24/6, treble -15 dB, peaks 305, 188 and 422 Hz, decay 0.24 s.
- **Critic:** passed with two clicks 210 ms apart. The second is 2 dB softer.

### CrateRattle

- **Reference:** measured, [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07: Whole 15/30/43/12 with peaks at 141, 1594, 1641 and 1688 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07
- **Idea:** Four uneven knocks, with a loose latch following each contact.
- **Prompt:** Starts immediately, 5.5 seconds seamless loop of constant speed electric roller skates on pavement. Low rolling rumble mixed with a steady 300 Hz motor whirr and gentle airy friction. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Place-g-1.wav). Folded to mono, trimmed at 0.3313 s, adjusted 0 to 180 Hz by -4 dB, 200 to 750 Hz by -3 dB, 850 to 3000 Hz by +6 dB, 3000 to 20000 Hz by +1 dB, faded the edges and set linear gain for a 1.25 s Vorbis export.
- **Ours:** `CrateRattle-g.ogg` Cuts at 0.3313, 0.8003, 1.2557 and 1.7265 s give four contacts spaced 238, 286 and 221 ms apart. Peaks at 100%, 82%, 91% and 79%, with the trailing latch at 38% gain after 70 ms. Whole 24/37/34/6, treble -14 dB, peaks 164, 492 and 305 Hz, decay 0.86 s.
- **Critic:** passed with four uneven knocks and no rising motor.

### Alert

- **Reference:** measured, [Screen whoosh](https://www.youtube.com/watch?v=OuIlkocPN_A&t=5s), 0:05.4: Whole 6/78/16/0, a half-second sweep with a 398 Hz peak. From [MEASURED.md](MEASURED.md).
- **Built on:** [Screen whoosh](https://www.youtube.com/watch?v=OuIlkocPN_A&t=5s), 0:05.4
- **Idea:** Swell quickly as the panel travels and finish with a small stop click.
- **Prompt:** A science fiction cloak engaging with one continuous forceful airy vacuum whoosh. Close stereo wind and a low electric rumble suck inwards together for six tenths of a second. A wispy sizzling texture disappears into the hollow wind. No impact. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Alert-g.wav). Folded to mono, trimmed at 0.3200 s, adjusted 0 to 200 Hz by +6 dB, 200 to 800 Hz by +4.5 dB, 800 to 3150 Hz by +5 dB, 3150 to 22000 Hz by -6 dB, faded the edges and set linear gain for a 0.6 s Vorbis export.
- **Ours:** `Alert-g.ogg` I joined 550 ms of the sweep to the first 60 ms of Turn-g.ogg at 34% peak with a 10 ms crossfade. Whole 4/79/15/2, treble -19 dB, peaks 398, 352 and 563 Hz, decay 0.52 s.
- **Critic:** passed with a swell, a soft closing tick and no whine.

### FightStart

- **Reference:** measured, [Heavy door unlocking](https://pixabay.com/sound-effects/film-special-effects-heavy-door-unlocking-515258/), 0:00.15: Whole 91/6/3/0 with clacks at 0.3 and 0.7 s. From [MEASURED.md](MEASURED.md).
- **Built on:** [Heavy door unlocking](https://pixabay.com/sound-effects/film-special-effects-heavy-door-unlocking-515258/), 0:00.15
- **Idea:** The lift locks, then the weapons arm with a second heavy clack. Leave the beep out.
- **Prompt:** Close exterior field recording of one incoming shell hammering thick tank armor. A broad, blunt steel slam buckles the panel, shaking the entire chassis. Deep rolling vibration swells beneath rough grinding metal as loose bolts chatter and small fragments scatter across the hull. Uneven rattles linger for 1.8 seconds and fade naturally by 2.2 seconds. No gunshot, sharp initial crack, gong, or sustained musical tone. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/FightStart-g.wav). Folded to mono, trimmed at 0.1120 s, adjusted 0 to 200 Hz by +3 dB, 3150 to 22000 Hz by -3 dB, faded the edges and set linear gain for a 2.6 s Vorbis export.
- **Ours:** `FightStart-g.ogg` I joined 550 ms of the first recording to 2.11 s of the second from 0.120 s with a 60 ms equal-power crossfade. Both use the same EQ. The first peak is at 94% of the second. Whole 91/7/2/0, treble -30 dB, peaks 70, 305 and 422 Hz, decay 0.75 s.
- **Critic:** passed with separate lift and weapon clacks at 0.13 and 0.57 s and no beep.
- **Prompt:** 2.2-second close field recording of one heavy shell striking thick tank armor. Start at contact, the loudest instant. A deep, blunt hull thump and gritty steel crunch land together. The same vibration fades steadily into a low, uneven panel shudder, silent by the end. Muted highs, clean headroom. No launch, approach, second swell, distinct echoes, ringing or distortion. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Second recording [WAV](raw/FightStart-g-arm.wav).
- **Prompt:** Close exterior field recording of one incoming shell hammering thick tank armor. A broad, blunt steel slam buckles the panel, shaking the entire chassis. Deep rolling vibration swells beneath rough grinding metal as loose bolts chatter and small fragments scatter across the hull. Uneven rattles linger for 1.8 seconds and fade naturally by 2.2 seconds. No gunshot, sharp initial crack, gong, or sustained musical tone. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/FightStart-g.wav). Folded to mono, trimmed at 0.1120 s, adjusted 0 to 200 Hz by -3 dB, 200 to 3150 Hz by +3 dB, faded the edges and set linear gain for a 2.6 s Vorbis export.
- **Ours:** `FightStart-h.ogg` Same 550 ms first cut, 2.11 s arm recording at 0.120 s and 60 ms blend as FightStart-g. Both cuts use this EQ. Whole 60/26/12/2, treble -23 dB, peaks 70, 164 and 305 Hz, decay 0.75 s.
- **Critic:** passed the revised phone balance with both clacks intact.

### Unplug

- **Reference:** measured, [Power goes down](https://freesound.org/people/noirenex/sounds/159399/), 0:00: Whole 29/71/0/0 with peaks at 188, 258, 328 and 469 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Power goes down](https://freesound.org/people/noirenex/sounds/159399/), 0:00
- **Idea:** Bring the motor down, then let the catches go.
- **Prompt:** Starts immediately. Electric motor powers off in 1.2 seconds. The motor's rich low whirr sweeps steadily down in pitch from 470 Hz to 150 Hz, collapses into silence, and a pair of catches click open. Soft dry close recording. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Unplug-g.wav). Folded to mono, trimmed at 0.0810 s, adjusted 0 to 180 Hz by +4 dB, 220 to 770 Hz by +2 dB, 800 to 22000 Hz by -6 dB, faded the edges and set linear gain for a 1.2 s Vorbis export.
- **Ours:** `Unplug-g.ogg` I blended the 1.05 s power-down into 190 ms from raw/Place-g-1.wav at 4.48 s, with a 40 ms equal-power join and the catches at 64% peak. Whole 27/62/10/1, treble -24 dB, peaks 352, 47 and 258 Hz. Decay 1.13 s.
- **Critic:** passed with a drop from 350 to 170 Hz before the clamps release.
- **Prompt:** Starts immediately. Electric motor powers off in 1.2 seconds. The motor's rich low whirr sweeps steadily down in pitch from 470 Hz to 150 Hz, collapses into silence, and a pair of catches click open. Soft dry close recording. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Unplug-g.wav). Folded to mono, trimmed at 0.1500 s, adjusted 0 to 180 Hz by +4 dB, 220 to 770 Hz by +2 dB, 800 to 22000 Hz by -6 dB, faded the edges and set linear gain for a 1.2 s Vorbis export.
- **Ours:** `Unplug-h.ogg` I joined 1.05 s of motor to 190 ms from Place-g-1.wav at 4.48 s with a 40 ms blend and catches at 90% peak. Whole 1/84/13/1, treble -25 dB, peaks 352, 258 and 492 Hz, decay 1.15 s.
- **Critic:** passed with the start 8 dB below the motor body.

### Skate

- **Reference:** measured, [Last Raven boosters](https://www.youtube.com/watch?v=Tlmswau6--I&t=1s), 0:01: At 1.6 s the glide measures 25/38/11/26, peaks 47, 211, 398 and 4266 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Last Raven boosters](https://www.youtube.com/watch?v=Tlmswau6--I&t=1s), 0:01
- **Idea:** Retain the motor whine while softening the bright edge for small speakers.
- **Prompt:** Already moving, continuous close recording from a motorized skate skimming over coarse concrete at full speed. Loud gritty wheels grinding the pavement with a wavering electric whirr around 350 Hz under the friction. A sustained scrape and pitched buzz together. Constant speed for 4.5 seconds with identical texture at both ends of a seamless loop. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Skate-h.wav). Folded to mono, trimmed at 0.1400 s, adjusted 0 to 200 Hz by +6 dB, 3000 to 21000 Hz by -5 dB, joined the ends with a 0.25 s equal-power crossfade and rotated by 2 s and set linear gain for a 4 s Vorbis export.
- **Ours:** `Skate-h.ogg` Whole 29/49/17/5, treble -14 dB, peaks 141, 703 and 328 Hz. Four seconds of rolling friction.
- **Critic:** passed by measurement with a steady motor and changing scrape. I could hear the rhythmic pattern on repeat. Check it during a long turn.

### Arena

- **Reference:** measured, [Mars match background](https://www.youtube.com/watch?v=JIR4yolAHxg&t=30s), 0:30: Whole 81/16/2/1 with peaks at 47, 211, 281 and 352 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Mars match background](https://www.youtube.com/watch?v=JIR4yolAHxg&t=30s), 0:30
- **Idea:** Compare a slow original electronic pulse to a music-free wash of wind and far machinery. Keep both clear of foreground combat.
- **Prompt:** Seamless stereo game ambience. Standing on a heap of broken machines in a vast dry wasteland. A broad low wind moves across rusted wrecks. A continuous heavy industrial drone from far away, muffled diesel rumble and faint rattling sheet metal carried on the air. Soft unchanging background texture with deep bass and just a little upper air. Already playing at the first instant. Constant level and perspective through the end, ends on the same wind and machinery as the beginning, no foreground events. No music, speech, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Arena-d.wav). Folded to mono, trimmed at 0.6500 s, adjusted 0 to 140 Hz by -2 dB, 145 to 760 Hz by -6 dB, 2900 to 22000 Hz by +6 dB, joined the ends over 1 s and rotated by 15 s and set linear gain for a 30 s Vorbis export.
- **Ours:** `Arena-d.ogg` Wind and distant machinery only. Whole 61/35/3/0, treble -34 dB, peaks 117, 234 and 469 Hz.
- **Critic:** passed with a clean loop boundary. Check the louder passing rumble at 18 to 25 s against combat.
- **Prompt:** Seamless 80 BPM original instrumental background music. Dark electronic industrial slow beat. Clean bright ticking high hats and dusty brushed snare over pulsing low bass, hazy sustained synth chords, muted metal taps. Crisp percussion is clearly present on every beat with airy high-frequency detail. Mids audible on phone. No lead melody or vocals. Consistent quiet backdrop, 4/4, begins immediately full groove. No drop or intro. Same beat and texture throughout for a seamless loop. No music, speech, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Arena-c.wav). Folded to mono, trimmed at 0.0000 s, adjusted 200 to 2500 Hz by +5 dB, 3150 to 22000 Hz by -5 dB, joined the ends over 10 ms and rotated by 30 s and set linear gain for a 60 s Vorbis export.
- **Ours:** `Arena-c.ogg` The original instrumental has 80 evenly spaced percussion accents in 60 s. Whole 90/8/0/2, treble -17 dB, peaks 47, 117 and 305 Hz. The last sentence of the generation prompt conflicted with the instrumental request. The result is music.
- **Critic:** passed with a clean wrap. The internal join at 30.01 s dips for 10 ms. Listen for the lighter beat there.
- **Prompt:** Seamless stereo game ambience. Standing on a heap of broken machines in a vast dry wasteland. A broad low wind moves across rusted wrecks. A continuous heavy industrial drone from far away, muffled diesel rumble and faint rattling sheet metal carried on the air. Soft unchanging background texture with deep bass and just a little upper air. Already playing at the first instant. Constant level and perspective through the end, ends on the same wind and machinery as the beginning, no foreground events. No music, speech, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Arena-d.wav). Folded to mono, trimmed at 0.6500 s, adjusted 0 to 140 Hz by -2 dB, 145 to 760 Hz by -6 dB, 2900 to 22000 Hz by +6 dB, used the resulting Arena-d render for the cut below and set linear gain for a 20.3 s Vorbis export.
- **Ours:** `Arena-h.ogg` Cut 16.5 to 25.2 s from Arena-d and joined over 1 s. Whole 58/37/4/0, treble -32 dB, peaks 117, 234 and 469 Hz.
- **Critic:** passed with the loudest second 2.82 dB above the median.
- **Prompt:** Original instrumental electronic game background, dark and slow at 80 BPM in 4/4. Rough growling synth bass, gritty audible midrange from 300 Hz to 2 kHz, distant sustained low metal chords, quiet soft muted drums, no hi-hats or melody. Background for a vast scrap arena. Consistent level, same chords and steady pulse. Starts already playing and continues in full through the end, seamless loop without any fade. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Arena-g.wav). Folded to mono, trimmed at 3.0000 s, adjusted 0 to 256 Hz by -6 dB, 4000 to 22000 Hz by +6 dB, joined over 0.5 s and rotated by 24 s and set linear gain for a 48 s Vorbis export.
- **Ours:** `Arena-g.ogg` I kept four complete 12 s phrases while the music was still playing. Whole 73/24/4/0, treble -34 dB, peaks 70, 211 and 328 Hz.
- **Critic:** passed with 27% midrange and a 0.9 dB change between adjacent 10 ms windows across the seam.

### Win

- **Reference:** measured, [Victory screen](https://www.youtube.com/watch?v=Y5H4Das52wk&t=0s), 0:00.1: Whole 87/5/3/5, 47 Hz body, 3.4 s decay. From [MEASURED.md](MEASURED.md).
- **Built on:** [Victory screen](https://www.youtube.com/watch?v=Y5H4Das52wk&t=0s), 0:00.1
- **Idea:** Compare a rising reactor with a three-note brass call after a heavy hit.
- **Prompt:** Immediate huge sub-bass impact. A sci-fi reactor surges upward in a broad wash of energy and bright resonant metal, then rings into silence over 3.5 seconds. Powerful triumphant victory sound effect, deep bass dominant, no melody. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Win-c.wav). Folded to mono, trimmed at 0.0010 s, adjusted 0 to 195 Hz by -6 dB, 220 to 20000 Hz by +6 dB, faded the edges and set linear gain for a 4 s Vorbis export.
- **Ours:** `Win-c.ogg` I used a 200 Hz wide notch at 10240 Hz. Whole 77/15/3/5, treble -17 dB, peaks 47, 141 and 234 Hz. Decay 3.87 s.
- **Critic:** passed with the impact leading into a rising energy sound and no whine.
- **Prompt:** Four-second instrumental victory stinger. Huge bass drum hit at the start, then just three strong rising brass notes played by a low orchestra, the last one broad and ringing into silence. Heavy low frequencies dominate, triumphant and concise. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Win-d.wav). Folded to mono, trimmed at 0.5070 s, adjusted 3100 to 21000 Hz by +6 dB, faded the edges and set linear gain for a 4 s Vorbis export.
- **Ours:** `Win-d.ogg` I prefixed the brass with 520 ms of the slam at 0.112 s and 170% of the brass peak. I kept 3.56 s of brass and joined over 80 ms. Whole 71/15/13/1, treble -25 dB, peaks 70, 141 and 258 Hz. Decay 2.33 s.
- **Critic:** passed with three rising notes following a mechanical hit.
- **Prompt:** Close exterior field recording of one incoming shell hammering thick tank armor. A broad, blunt steel slam buckles the panel, shaking the entire chassis. Deep rolling vibration swells beneath rough grinding metal as loose bolts chatter and small fragments scatter across the hull. Uneven rattles linger for 1.8 seconds and fade naturally by 2.2 seconds. No gunshot, sharp initial crack, gong, or sustained musical tone. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Opening [WAV](raw/Win-d-hit.wav).
- **Prompt:** Immediate huge sub-bass impact. A sci-fi reactor surges upward in a broad wash of energy and bright resonant metal, then rings into silence over 3.5 seconds. Powerful triumphant victory sound effect, deep bass dominant, no melody. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Win-c.wav). Folded to mono, trimmed at 0.0010 s, adjusted 0 to 195 Hz by -6 dB, 220 to 3000 Hz by +6 dB, faded the edges and set linear gain for a 4 s Vorbis export.
- **Ours:** `Win-g.ogg` I kept the 10240 Hz notch 200 Hz wide and lowered gain linearly in dB from 1.6 s to -24 dB at 3.9 s. Whole 78/18/3/1, treble -24 dB, peaks 47, 141 and 234 Hz, decay 2.99 s.
- **Critic:** passed with an even decay and no whine.
- **Prompt:** Four-second instrumental victory stinger. Huge bass drum hit at the start, then just three strong rising brass notes played by a low orchestra, the last one broad and ringing into silence. Heavy low frequencies dominate, triumphant and concise. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Win-d.wav). Folded to mono, trimmed at 0.0450 s, adjusted 800 to 22000 Hz by +3 dB, faded the edges and set linear gain for a 4 s Vorbis export.
- **Ours:** `Win-h.ogg` Only the brass take. I reduced the first 880 ms by 5 dB, restored full gain by 1 s and faded the final 400 ms. Whole 64/16/20/0, treble -34 dB, peaks 70, 141 and 1055 Hz, decay 2.37 s.
- **Critic:** passed the D12240815 single-hit correction. The specific mix has less treble than the original reference.

### Lose

- **Reference:** measured, [Defeat screen](https://www.youtube.com/watch?v=cB28Rl-W-eU&t=0s), 0:00.1: Whole 65/26/5/4, 1.6 s decay and strongest impact at 1 s. From [MEASURED.md](MEASURED.md).
- **Built on:** [Defeat screen](https://www.youtube.com/watch?v=cB28Rl-W-eU&t=0s), 0:00.1
- **Idea:** Compare a machine stopping with two low falling notes. Both start with the same mechanical stop.
- **Prompt:** Starts instantly. A motor pulls two massive steel hangar doors together. Heavy rollers grind along rails for two seconds, slowing to a crawl. Make the slide the loudest part, with a deep 47 Hz rumble and enough gritty midrange for phone speakers. The halves meet softly, then two bolts lock in sequence with quiet, low clunks by three seconds. No slam or sharp metallic ringing. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Lose-c.wav). Folded to mono, trimmed at 0.4500 s, adjusted 0 to 200 Hz by +3 dB, 800 to 3000 Hz by -3 dB, 3200 to 21000 Hz by -3 dB, faded the edges and set linear gain for a 3.2 s Vorbis export.
- **Ours:** `Lose-c.ogg` I used 280 ms of the shared opening at 0.076 s, 49% of motor peak, then an 80 ms blend. The motor runs for 1.19 s with its first 770 ms at 55% gain and an 80 ms fade up. The 840 ms bolt release from 2.24 s follows at 22% gain with a 60 ms join, then silence. Whole 62/19/15/4, treble -21 dB, peaks 117, 305 and 398 Hz, decay 1.84 s.
- **Critic:** passed with the main clack at 1.05 s followed by two release clicks.
- **Prompt:** Original 3 second defeat stinger. Immediate low drum and two slow descending bass trombone notes. Strongest blow one second in, dark and final, resonant metallic tail fading naturally away. No accompaniment. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Lose-d.wav). Folded to mono, trimmed at 0.1000 s, adjusted 0 to 192 Hz by +6 dB, 210 to 750 Hz by -2 dB, 2000 to 21000 Hz by +6 dB, faded the edges and set linear gain for a 3.2 s Vorbis export.
- **Ours:** `Lose-d.ogg` I kept 245 ms of the shared opening at 0.076 s and 69% of brass peak with a 70 ms blend. I joined the brass cuts at 0.100 to 0.495 and 0.793 to 1.273 s, then 1.273 to 1.753 and 2.276 to 3.476 s. Each pair has a 50 ms blend. The first note at 53% gain leads into the second over 30 ms, with silence after the natural tail. Whole 51/41/7/0, treble -27 dB, peaks 188, 117 and 305 Hz. Decay 1.81 s.
- **Critic:** passed with two descending notes and the strongest event starting at 1.07 s.
- **Prompt:** Immediate heavy steel clunk which cuts power to a factory machine. A loud industrial electric motor winds down audibly from high rpm and dies, followed by two small metallic relay clicks. Low chunky mechanical recording with a bright metal edge, dark and final. Three seconds. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Shared opening [WAV](raw/Lose-stop.wav).
- **Prompt:** Immediate heavy steel clunk which cuts power to a factory machine. A loud industrial electric motor winds down audibly from high rpm and dies, followed by two small metallic relay clicks. Low chunky mechanical recording with a bright metal edge, dark and final. Three seconds. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Lose-stop.wav). Folded to mono, trimmed at 0.1400 s, adjusted 200 to 3000 Hz by +3 dB, faded the edges and set linear gain for a 3.2 s Vorbis export.
- **Ours:** `Lose-g.ogg` Only the shutdown take. Gain rises 12 dB from 0.18 to 0.4 s after the blow, with an 800 ms final fade. Whole 34/58/7/1, treble -25 dB, peaks 211, 117 and 281 Hz, decay 1.68 s.
- **Critic:** passed the single-source correction with the motor audible after impact.
- **Prompt:** Original 3 second defeat stinger. Immediate low drum and two slow descending bass trombone notes. Strongest blow one second in, dark and final, resonant metallic tail fading naturally away. No accompaniment. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Lose-d.wav). Folded to mono, trimmed at 0.1000 s, adjusted 0 to 192 Hz by +6 dB, 210 to 750 Hz by -2 dB, 2000 to 21000 Hz by +6 dB, faded the edges and set linear gain for a 3.2 s Vorbis export.
- **Ours:** `Lose-h.ogg` As in Lose-d, with the opening from raw/Lose-stop.wav now at 0.171 s for 150 ms, 69% peak, 70 ms blend. Whole 52/41/7/0, treble -32 dB, peaks 188, 117 and 305 Hz, decay 1.72 s.
- **Critic:** passed under D12240815 with the loudest event at 0.98 s.

### PlugIn

- **Reference:** measured, [Power-up charge](https://freesound.org/people/zenosounds/sounds/878449/), 0:00: A 1.2 s rise with whole 0/23/51/26, peaks 281, 656, 984 and 1313 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Power-up charge](https://freesound.org/people/zenosounds/sounds/878449/), 0:00
- **Idea:** Start with the visor catches, then open the sound with a rising motor.
- **Prompt:** Starts immediately. An electric motor spins up from standstill with an audible rising whine, smoothly climbing in pitch from 360 Hz through 750 Hz to 1400 Hz over 1.4 seconds, electric buzzing and soft air rush. Dry mechanical power-up. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/PlugIn-g.wav). Folded to mono, trimmed at 0.0300 s, adjusted 0 to 775 Hz by -6 dB, 800 to 2900 Hz by +6 dB, faded the edges and set linear gain for a 1.8 s Vorbis export.
- **Ours:** `PlugIn-g.ogg` The opening catches run 520 ms from 0.397 s at twice the peak of the motor, with a 70 ms equal-power blend. The 1.35 s motor cut fades from 0.84 to 0.97 s and ends in silence. Whole 5/45/48/2, treble -22 dB, peaks 891, 375 and 211 Hz, decay 1.38 s.
- **Critic:** passed with three distinct contacts then a smooth motor rise from 117 to 891 Hz.
- **Prompt:** Start immediately. Two tiny metal catches click shut then a sci-fi visor closes softly. An electronic motor charges up, a motor whine rising continuously from 400 Hz to 1400 Hz over 1.3 seconds and opening into a wide bright airy wash. Single 1.8 second mechanical power-up. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Opening [WAV](raw/PlugIn-g-clamps.wav).
- **Idea:** Make entering and leaving the cockpit sound like the same mechanism.
- **Made with:** Codex's sound generator. Used the original [catches](raw/PlugIn-g-clamps.wav) and [motor](raw/Unplug-g.wav) with the prompts under PlugIn and Unplug. Cut 520 ms at 397 ms, set peak to 70% of motor peak and blended for 70 ms into 1.2 s from 150 ms played backwards. Lowered motor below 200 Hz by 6 dB and raised 800 to 3000 Hz by 6 dB. Motor fades in over 200 ms and out over 150 ms. Folded to mono and set gain for Vorbis export.
- **Ours:** `PlugIn-h.ogg` Whole, 20 dB down after 1.62 s: 0/31/66/3, above 6000 Hz -20 dB, 352, 891, 1008 Hz.
- **Critic:** passed independent source and measurement review. No loud moments measured as a single bare line.

### Wheels

- **Reference:** measured, [Seven-ton truck](https://www.youtube.com/watch?v=BE3N1b3z2mo&t=500s), 8:20: At steady speed the truck measures 85/12/4/0, peaks 70, 141, 352 and 469 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Seven-ton truck](https://www.youtube.com/watch?v=BE3N1b3z2mo&t=500s), 8:20
- **Idea:** Carry the engine pulses through the tread noise with no gear changes.
- **Prompt:** A steady loud diesel truck engine idling at high rpm with constant tire noise on a gravel road. Five seconds of continuous mechanical rumbling recorded behind the wheel, even volume from beginning to end. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Wheels-h.wav). Folded to mono, trimmed at 1.1200 s, adjusted 0 to 190 Hz by +5 dB, 250 to 770 Hz by -1 dB, 3100 to 22000 Hz by +4 dB, joined the ends with a 0.25 s equal-power crossfade and rotated by 1 s and set linear gain for a 2 s Vorbis export.
- **Ours:** `Wheels-h.ogg` Whole 79/15/6/0, treble -28 dB, peaks 94, 188 and 328 Hz. Over 200 ms windows, the full loop varies 1.9 dB and tire noise above 800 Hz varies 1.5 dB.
- **Critic:** passed with the 328 Hz peak near the reference's 352 Hz and a continuous tire sound.

### Seeker

- **Reference:** measured, [Halo 3 Needler](https://www.youtube.com/watch?v=DDlBj3Y33UU&t=8s), 0:08: One needle at 8.7 s. Whole 7/50/42/1, peaks 281, 633, 750 and 820 Hz. From [MEASURED.md](MEASURED.md).
- **Built on:** [Halo 3 Needler](https://www.youtube.com/watch?v=DDlBj3Y33UU&t=8s), 0:08
- **Idea:** A small motor rises out of a soft puff of air.
- **Prompt:** Starts immediately. An electric motor spins up from standstill with an audible rising whine, smoothly climbing in pitch from 360 Hz through 750 Hz to 1400 Hz over 1.4 seconds, electric buzzing and soft air rush. Dry mechanical power-up. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/PlugIn-g.wav). Folded to mono, trimmed at 0.6380 s, used no EQ, faded the edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Seeker-g-1.ogg` The 160 ms air cut starts at 0.380 s at 78% of motor peak. I joined it to 245 ms of the cockpit motor over 105 ms with equal power. Whole 0/55/43/2, treble -20 dB, peaks 797, 5063 and 117 Hz, decay 0.24 s.
- **Critic:** passed with rising pitch and no second report. The three takes share a motor and have distinct air recordings.
- **Prompt:** A small bottle rocket fizzes past the microphone. Soft breathy hiss with a low rising whistle, 0.3 seconds. Fades in and out immediately. Only the flight, no launch or impact. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Air [WAV](raw/Seeker-g-1-air.wav).
- **Prompt:** Starts immediately. An electric motor spins up from standstill with an audible rising whine, smoothly climbing in pitch from 360 Hz through 750 Hz to 1400 Hz over 1.4 seconds, electric buzzing and soft air rush. Dry mechanical power-up. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/PlugIn-g.wav). Folded to mono, trimmed at 0.6460 s, used no EQ, faded the edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Seeker-g-2.ogg` The 160 ms air cut starts at 0.289 s at 78% of motor peak. I joined it to 245 ms of the cockpit motor over 105 ms with equal power. Whole 0/50/49/1, treble -22 dB, peaks 820, 94 and 1594 Hz, decay 0.23 s.
- **Critic:** passed with rising pitch and no second report. The three takes share a motor and have distinct air recordings.
- **Prompt:** Already in flight. A tiny whistling firework streaks upward, a low 500 Hz whistle climbing through airy fizz for 0.3 seconds. Soft edges, close recording of the little rocket flying only. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Air [WAV](raw/Seeker-g-2-air.wav).
- **Prompt:** Starts immediately. An electric motor spins up from standstill with an audible rising whine, smoothly climbing in pitch from 360 Hz through 750 Hz to 1400 Hz over 1.4 seconds, electric buzzing and soft air rush. Dry mechanical power-up. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/PlugIn-g.wav). Folded to mono, trimmed at 0.6560 s, used no EQ, faded the edges and set linear gain for a 0.3 s Vorbis export.
- **Ours:** `Seeker-g-3.ogg` The 160 ms air cut starts at 0.365 s at 78% of motor peak. I joined it to 245 ms of the cockpit motor over 105 ms with equal power. Whole 0/42/55/3, treble -15 dB, peaks 820, 9914 and 1594 Hz, decay 0.26 s.
- **Critic:** passed with rising pitch and no second report. The three takes share a motor and have distinct air recordings.
- **Prompt:** Start immediately with a soft jet of compressed air, then a little rocket motor whines upward from 400 to 900 Hz and fades into the distance. 0.3 second soft pitched whoosh. No click or impact. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.
- **Made with:** Codex's sound generator. Air [WAV](raw/Seeker-g-3-air.wav).
- **Idea:** Keep the moving motor texture and lose the repeated whistle in bursts.
- **Made with:** Codex's sound generator. See the Fuse intro prompt and [original wheels](raw/Fuse-g-intro.wav). Cut 300 ms at 0.48, 3.62 and 5.04 s. Raised 800 to 3000 Hz by 3 dB and lowered 3000 to 23000 Hz by 6 dB. Raised 200 to 800 Hz by 3 dB in take three. Faded in for 80 ms and out for 120 ms. Folded to mono and set gain for Vorbis export.
- **Ours:** `Seeker-h-1.ogg` Whole, 20 dB down after 0.27 s: 7/59/29/5, above 6000 Hz -21 dB, 328, 70, 117 Hz.
- **Ours:** `Seeker-h-2.ogg` Whole, 20 dB down after 0.26 s: 6/53/36/5, above 6000 Hz -21 dB, 305, 117, 2109 Hz.
- **Ours:** `Seeker-h-3.ogg` Whole, 20 dB down after 0.26 s: 3/59/32/6, above 6000 Hz -21 dB, 328, 117, 2578 Hz.
- **Critic:** passed independent source and measurement review. No loud moments measured as a single bare line.

### Reward

- **Reference:** measured, [Legendary reward](https://www.youtube.com/watch?v=YRjiqBcclL0&t=14s), 0:14.5: Whole 75/9/9/7, peaks at 47, 211, 328 and 492 Hz, 3 s decay. From [MEASURED.md](MEASURED.md).
- **Built on:** [Legendary reward](https://www.youtube.com/watch?v=YRjiqBcclL0&t=14s), 0:14.5
- **Idea:** Fit three ascending attacks into a single card reveal.
- **Prompt:** Rapid ascending D F A sequence of THREE real orchestral chime and deep drum strikes within the first third of a second, the third rings out as one rich D minor chord of strings and tubular bells with a strong bass drum under it. Bright sparkling air and audible taps. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Reward-g.wav). Folded to mono, trimmed at 0.1050 s, adjusted 0 to 55 Hz by +6 dB, 59 to 105 Hz by -2 dB, 127 to 410 Hz by +5 dB, 3150 to 22000 Hz by +6 dB, faded the edges and set linear gain for a 1.2 s Vorbis export.
- **Ours:** `Reward-g.ogg` 58/17/21/4, above 6 kHz -18 dB, 70, 1172 and 352 Hz. Down 20 dB after 1.11 s.
- **Critic:** passed by independent source and signal review. Used three cuts at 0.105, 0.337 and 0.542 s lasting 160, 160 and 900 ms with 10 ms joins.

### LevelUp

- **Reference:** measured, [Rank increase](https://www.youtube.com/watch?v=X_ovPyKbWYY&t=0s), 0:00.1: Whole 43/19/22/16, 47 Hz body, 3.3 s decay. From [MEASURED.md](MEASURED.md).
- **Built on:** [Rank increase](https://www.youtube.com/watch?v=X_ovPyKbWYY&t=0s), 0:00.1
- **Idea:** Shorten the build to 0.6 s and let a single F major chord bloom.
- **Prompt:** Single triumphant orchestral award accent in F major. One thunderous concert bass drum and cymbal at the very beginning together with one glorious ringing sustained chord from a real brass and string section on F A C, sparkling high bells, bright natural decay. No melody, no other attacks. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/LevelUp-g.wav). Folded to mono, trimmed at 0.0210 s, adjusted 0 to 180 Hz by +2 dB, 200 to 550 Hz by -2 dB, 3150 to 22000 Hz by -2 dB, faded the edges and set linear gain for a 2.5 s Vorbis export.
- **Ours:** `LevelUp-g.ogg` 43/30/20/7, above 6 kHz -14 dB, 47, 516 and 352 Hz. Down 20 dB after 2.40 s.
- **Critic:** passed by independent source and signal review.
- **Intro:** Codex Sound [original recording](raw/LevelUp-g-intro.wav). Took 605 ms at 0.025 s, set the peak to 48% of the orchestral peak and joined over 5 ms.
- **Intro prompt:** Sci-fi rank promotion. Six quick soft metal clicks climbing for 0.6 seconds like a meter filling. Then ONE massive bass drum punch opens into a radiant, wide shimmering sustained brass and crystal chord, glittering high air fading to silence. Powerful and bright, no beat. Original game cue, isolated, no vocals, speech or clipping.
- **Idea:** Six rising latch sounds lead to a full chord with its natural ending.
- **Made with:** Codex's sound generator. See Place for the original prompts and recordings. Used the first 95 ms of Place-g-2, 3 and 1, each twice at 100 ms intervals. Peaks start 14 dB below the chord and rise 1.4 dB per tick. At 600 ms joined the [original chord](raw/LevelUp-g.wav) from 21 ms through the end with the same EQ as LevelUp-g. Faded the last 10 ms. Folded to mono and set gain for Vorbis export.
- **Ours:** `LevelUp-h.ogg` Whole, 20 dB down after 2.72 s: 41/31/21/7, above 6000 Hz -13 dB, 47, 516, 352 Hz.
- **Critic:** passed independent source and measurement review. No loud moments measured as a single bare line.

### Fuse

- **Reference:** measured, [Trade-up stamp](https://www.youtube.com/watch?v=B05XIJ57O9U&t=5s), 0:05.8: Whole 94/3/1/1, 70 Hz body, 2 s decay. From [MEASURED.md](MEASURED.md).
- **Built on:** [Trade-up stamp](https://www.youtube.com/watch?v=B05XIJ57O9U&t=5s), 0:05.8
- **Idea:** Let the small clicks gather for 0.8 s before the low stamp and D minor chord.
- **Prompt:** One huge heavy hydraulic steel press impact with a resonating D minor chord. Deep low D2 bass drum thump and metallic clang at the same instant as a real orchestral low D F A brass chord in a hall, one clean harmonious chord rings and fades to silence. Soft bright overtones. No clicks, no melody. Original game cue, isolated, no vocals, speech or clipping.
- **Made with:** Codex's sound generator. Original [WAV](raw/Fuse-g.wav). Folded to mono, trimmed at 0.0210 s, adjusted 0 to 190 Hz by +1 dB, 350 to 3150 Hz by +1 dB, 3150 to 22000 Hz by +6 dB, faded the edges and set linear gain for a 2.5 s Vorbis export.
- **Ours:** `Fuse-g.ogg` 74/14/9/4, above 6 kHz -22 dB, 94, 352 and 445 Hz. Down 20 dB after 1.93 s.
- **Critic:** passed by independent source and signal review.
- **Intro:** Codex Sound [original recording](raw/Fuse-g-intro.wav). Took 810 ms at 3.760 s, set the peak to 52% of the stamp peak and joined over 10 ms.
- **Intro prompt:** Seamless 4-second loop. Powered metal skate wheels grind continuously across a hard floor. A clear, slightly wavering electric motor whine rides over the rolling friction. Tiny irregular seam ticks and soft sparks. Steady speed, restrained treble. Isolated single sound effect on silence. No music, speech, ambient bed, or clipping.

### CrateRattle4

- **Reference:** measured, [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07. Single knock 15/30/43/12, peaks 141, 1594, 1641 and 1688 Hz. See [MEASURED.md](MEASURED.md).
- **Built on:** [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07
- **Idea:** Four distinct lid knocks with a silent hold before the burst.
- **Prompt:** [373](raw/CrateRattle4-g-373.wav) Field recording. Eight crisp short mechanical ka-chunk impacts as a metal handle knocks against the sprung latch of a steel ammunition chest eight separate times, each harder. A brief hollow metal knock and a snappy bright gritty metallic catch heard together each time. Slightly rattly, tight, detailed, dry. Full silence between. No music, speech, motor, sustained tones or room echo. [One steel latch knock with a chattering catch, moderate for two, hard for four, very hard for two.] Repeated eight times starting at 0.1 s with 0.7 s between cues. [375](raw/CrateRattle4-g-375.wav) Pristine location recording: eight individual heavy ratcheting mechanical CLACKS of a metal trunk latch popping up and snapping down into a wood-lined steel lid. Tight, chunky, rich middle frequencies with a bit of crunchy metal chatter, very short and dry. First one gentle, last one forceful. Eight separate sounds with complete quiet between each. No background or music. [One metal toolbox catch snapping shut, moderate for two, hard for four, very hard for two.] Repeated eight times starting at 0.1 s with 0.7 s between cues. [376](raw/CrateRattle4-g-376.wav) Dry realistic foley recording of a rattling steel toolbox lid, eight isolated hits. Eight powerful short meaty metallic thwacks with loose latch chatter as the lid bangs against the trunk. Damped and slightly hollow in a small space, the metal and the chunky knock are one. No pitch sweep or machine. Each impact harder and separated by silence. [One solid gritty thunk of a loose metal lid, moderate for two, hard for four, very hard for two.] Repeated eight times starting at 0.1 s with 0.7 s between cues.
- **Made with:** Codex's sound generator. Folded to mono. Cut 190 ms from 373 at 1.542 and 4.362 s, 375 at 0.786 s and 376 at 2.918 s. EQ bands 0–160, 230–670, 810–1190, 1450–2800 and 3250–24000 Hz with gains in dB of (-1,0,4,-3,-4), (1,0,2,-1,0), (-3,0,5,0,-2) and (0,0,2,-6,-4). Fades of 1.5 and 55 ms, linear gain per knock, no overlap.
- **Ours:** `CrateRattle4-g.ogg` Starts at 0, 350, 590 and 800 ms in 1.2 s. Knock shares 29/36/31/4, 30/39/26/5, 30/39/26/4 and 29/43/26/2. Treble -17 to -19 dB.
- **Critic:** passed on the four decoded knocks. Energy rises by 3 dB per 200 ms window. The third sample peak is 0.59 dB below the second. Attacks within 10 ms, last 200 ms below -110 dBFS.

### CrateOpen4

- **Reference:** measured, [Legendary card reveal](https://www.youtube.com/watch?v=37nHCjyGhUY&t=0s), 0:00.1. Whole 19/55/20/6, peaks 141, 305, 398 and 586 Hz. See [MEASURED.md](MEASURED.md).
- **Built on:** [Legendary card reveal](https://www.youtube.com/watch?v=37nHCjyGhUY&t=0s), 0:00.1
- **Idea:** The lid bursts immediately. A part lands with a single ringing D minor chord at 0.75 s.
- **Prompt:** [Burst](raw/CrateOpen4-g-burst.wav) Dry close-up cinematic sound effect. A heavy pressurized steel cargo chest latch cracks and its huge armored lid bursts outward in a single violent deep chunky KACHUNK at the very beginning. Dense low midrange steel impact with a brief spray of crisp air and small jangling latch hardware trailing the boom. The boom decays quickly to silence. Single impact only, no whistling, no tonal ringing, no other sounds or music. [Slam](raw/CrateOpen4-g-slam.wav) Original fantasy game sound effect. One single spectacular low D minor chord synchronized with a powerful deep heavy metal foot-stomp slam on the very first instant, all together. Bold, wide, victorious and richly textured. A cathedral full of deep orchestral cellos, rumbling basses and massive mellow French horns, notes D3 F3 A3 D4 all played at once. Hold that chord strongly for one and a half seconds and let it decay alone naturally to silence. Distinct metallic impact up front, rich low mids, warm diffuse reverberant detail. No chord changes, rhythm, build-up, vocals, melody or second attack.
- **Made with:** Codex's sound generator. Both recordings averaged to mono. Latch burst from take 1 at 0.395–0.640 s, 2 ms fade in and 75 ms out, EQ below 200 Hz -2 dB, 230–780 Hz +4.8 dB, 6600–16500 Hz +4.4 dB. Silence to 0.750. Slam and chord from take 3 at 0.063–2.563 s, 2 ms fade in and 420 ms out, EQ below 195 Hz -5.9 dB, 270–820 Hz +1.5 dB, 4200–17000 Hz +5.8 dB. Third order Butterworth zero phase bands. Relative normalized peak levels 1.018:1 before common gain. No overlap, no added sound. 48 kHz mono Ogg Vorbis.
- **Ours:** `CrateOpen4-g.ogg` 3.25 s. Whole 27/67/5/1, treble -25 dB, peaks 352, 141 and 70 Hz. Decay 2.74 s.
- **Critic:** passed on the second slam take with the first burst. The 50 ms levels differ by 1.68 dB. No whine or clipping.
- **Revision h:** Same original Sound recordings and prompts. Linear interpolation in dB. Same EQ, slam cut and peak ratio as g. Crossfade the last 100 ms of burst 395–685 ms into 800–1360 ms of the same recording. Fade in 2 ms and out 110 ms. Hold slam gain through 120 ms, then -3 dB at 450 ms and -8 dB from 1600 ms onward.
- **Ours:** `CrateOpen4-h.ogg` 3.25 s. Whole 39/54/5/1, treble -22 dB, peaks 141/352/70 Hz. Decay 2.61 s. First 50 ms of each hit within 1.68 dB.
- **Critic:** passed the revised timing and decay. The burst trails into the slam. The chord stays below the slam by 7.23 dB after 450 ms and 10.79 dB after 1600 ms comparing 50 ms windows.

### CrateRattle1

- **Reference:** measured, [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07. Single knock 15/30/43/12, peaks 141, 1594, 1641 and 1688 Hz. See [MEASURED.md](MEASURED.md).
- **Built on:** [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07
- **Idea:** Dry steel lid knocks matching the animation.
- **Prompt:** [373](raw/CrateRattle4-g-373.wav) Field recording. Eight crisp short mechanical ka-chunk impacts as a metal handle knocks against the sprung latch of a steel ammunition chest eight separate times, each harder. A brief hollow metal knock and a snappy bright gritty metallic catch heard together each time. Slightly rattly, tight, detailed, dry. Full silence between. No music, speech, motor, sustained tones or room echo. [One steel latch knock with a chattering catch, moderate for two, hard for four, very hard for two.] Repeated eight times starting at 0.1 s with 0.7 s between cues.
- **Made with:** Codex's sound generator. Mono 144 ms cuts with 1.5 and 55 ms fades. Gains in dB for 0–160, 230–670, 810–1190, 1450–2800 and 3250–24000 Hz respectively. 373 at 1.542 s (-1,0,4,-3,-4).
- **Ours:** `CrateRattle1-g.ogg` Starts at 0 of 200 ms. Shares 29/36/31/4. Treble -17 to -18 dB.
- **Critic:** passed within 10 ms. One knock. The hit drops 20 dB in 80 ms.

### CrateRattle2

- **Reference:** measured, [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07. Single knock 15/30/43/12, peaks 141, 1594, 1641 and 1688 Hz. See [MEASURED.md](MEASURED.md).
- **Built on:** [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07
- **Idea:** Dry steel lid knocks matching the animation.
- **Prompt:** [373](raw/CrateRattle4-g-373.wav) Field recording. Eight crisp short mechanical ka-chunk impacts as a metal handle knocks against the sprung latch of a steel ammunition chest eight separate times, each harder. A brief hollow metal knock and a snappy bright gritty metallic catch heard together each time. Slightly rattly, tight, detailed, dry. Full silence between. No music, speech, motor, sustained tones or room echo. [One steel latch knock with a chattering catch, moderate for two, hard for four, very hard for two.] Repeated eight times starting at 0.1 s with 0.7 s between cues.
- **Made with:** Codex's sound generator. Mono 144 ms cuts with 1.5 and 55 ms fades. Gains in dB for 0–160, 230–670, 810–1190, 1450–2800 and 3250–24000 Hz respectively. 373 at 1.542 s (-1,0,4,-3,-4), 373 at 4.362 s (1,0,2,-1,0).
- **Ours:** `CrateRattle2-g.ogg` Starts at 0 and 260 of 600 ms. Shares 29/36/31/4, 30/39/27/5. Treble -17 to -18 dB.
- **Critic:** passed within 10 ms. Second peak up 3.45 dB. Energy rises 3 dB per knock over 200 ms.

### CrateRattle3

- **Reference:** measured, [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07. Single knock 15/30/43/12, peaks 141, 1594, 1641 and 1688 Hz. See [MEASURED.md](MEASURED.md).
- **Built on:** [Golden chest tap](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s), 0:07
- **Idea:** Dry steel lid knocks matching the animation.
- **Prompt:** [373](raw/CrateRattle4-g-373.wav) Field recording. Eight crisp short mechanical ka-chunk impacts as a metal handle knocks against the sprung latch of a steel ammunition chest eight separate times, each harder. A brief hollow metal knock and a snappy bright gritty metallic catch heard together each time. Slightly rattly, tight, detailed, dry. Full silence between. No music, speech, motor, sustained tones or room echo. [One steel latch knock with a chattering catch, moderate for two, hard for four, very hard for two.] Repeated eight times starting at 0.1 s with 0.7 s between cues. [375](raw/CrateRattle4-g-375.wav) Pristine location recording: eight individual heavy ratcheting mechanical CLACKS of a metal trunk latch popping up and snapping down into a wood-lined steel lid. Tight, chunky, rich middle frequencies with a bit of crunchy metal chatter, very short and dry. First one gentle, last one forceful. Eight separate sounds with complete quiet between each. No background or music. [One metal toolbox catch snapping shut, moderate for two, hard for four, very hard for two.] Repeated eight times starting at 0.1 s with 0.7 s between cues.
- **Made with:** Codex's sound generator. Mono 144 ms cuts with 1.5 and 55 ms fades. Gains in dB for 0–160, 230–670, 810–1190, 1450–2800 and 3250–24000 Hz respectively. 373 at 1.542 s (-1,0,4,-3,-4), 373 at 4.362 s (1,0,2,-1,0), 375 at 0.786 s (-3,0,5,0,-2).
- **Ours:** `CrateRattle3-g.ogg` Starts at 0, 340 and 570 of 950 ms. Shares 29/36/31/4, 30/39/27/5, 30/39/26/4. Treble -17 to -18 dB.
- **Critic:** passed within 10 ms. Peaks rise 3.45 then fall 0.55 dB. Energy rises 3 dB per knock over 200 ms.

### CrateOpen1

- **Reference:** measured, [Wooden chest](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=1s), 0:01.5. Whole 13/41/43/3. See [MEASURED.md](MEASURED.md).
- **Built on:** [Wooden chest](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=1s), 0:01.5
- **Idea:** Latch burst then a D minor landing.
- **Prompt:** [burst](raw/CrateOpen1-g-burst.wav) A close field recording of a thick steel supply crate lid violently kicked off its hinges. The bolted catch lets go with one dense chunky hollow metal thock, low and punchy with a tiny bright rattle. Quick and explosive dry attack with a tight stop. Just the one hit, no ringing, no music, no voices, silent background. [slam](raw/CrateOpen1-g-slam.wav) A punchy cinematic steel stomp, metal crates crash together with a single muted D minor staccato ensemble stab D4 F4 A4 precisely on the onset. Loud textured shattering grit, metallic springs and dusty air fizz trailing the impact to silence. Bright short playful reward with tactile real-world weight. Absolutely no sustained tone, siren, speech, melody or second impact.
- **Made with:** Codex's sound generator. Both Sound recordings averaged to mono. Latch from take 3 at 0.043-0.143 s, fade 2 ms in, 20 ms out, below 175 Hz -5 dB, 850-3000 Hz +4 dB, 6100-16500 Hz +5 dB. Chord and slam from take 9 at 0.045-0.845 s with 2 ms fade in and 155 ms out. Below 190 Hz -6 dB, 275-460 Hz -3 dB, 810-3000 Hz +6 dB, 3250-14000 Hz +1 dB. Third order Butterworth zero phase bands. Peak ratio 1.05 to 1 before common gain. Straight splice at 100 ms, no overlap or extra layers. Pitch components near 149/292, 347/350 and 220/441 Hz. 48 kHz mono Ogg Vorbis.
- **Ours:** `CrateOpen1-g.ogg` 0.90 s, 26/34/32/9, treble -13 dB, 94/211/281 Hz.
- **Critic:** passed with the landing at 100 ms, 0.50 dB apart over 50 ms, ring 17%.
- **Revision h:** Same original Sound recordings and prompts. Linear interpolation in dB. Same two cuts and EQ as g. The 100 ms burst runs to the join. Relative to the slam, gain in dB stays at 0 through 65 ms, then reaches -4.3 at 108 ms, -3.8 at 270 ms and -1.65 at 500 ms through the remaining fade.
- **Ours:** `CrateOpen1-h.ogg` 0.90 s. Whole 28/35/31/6, treble -15 dB, peaks 94/211/281 Hz. Decay 0.77 s. Hits 0.50 dB apart.
- **Critic:** passed the revised timing and decay. The burst trails into the slam. The chord stays below the slam by 7.46 dB after 100 ms comparing 50 ms windows.

### CrateOpen2

- **Reference:** measured, [Golden chest](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=8s), 0:08.9. Whole 9/26/41/24. See [MEASURED.md](MEASURED.md).
- **Built on:** [Golden chest](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=8s), 0:08.9
- **Idea:** Latch burst then a D minor landing.
- **Prompt:** [burst](raw/CrateOpen2-g-burst.wav) Isolated field recording. Very first moment, a spring-loaded steel ammunition chest latch snaps open with a short punchy metallic clack and the lid blasts free in a single crunchy burst. Sturdy hollow box impact with a bright gritty ratchet snap and a short airy hiss. One crisp compact hit, immediately damped to silence. Close mic, dry, no room echo, no voices, music or ambience. [slam](raw/CrateOpen2-g-slam.wav) Original video game item acquisition sound effect. One single impactful thunderous anvil strike, metallic clang and airy chime, reinforced with a sustained victorious D minor chord of four voices D3 F3 A3 D4 played simultaneously on chunky electric piano, bright strings and mellow horns. Strike right on the first instant, instantly full and strong, ringing out for a second and a half. Crisp attack, low mid punch and soft shimmering tail into silence. No other attacks, changes, melody, voice, or riser.
- **Made with:** Codex's sound generator. Both sources averaged to mono. Take 1 at 0.256 to 0.477 s, 2 ms fade in and 67 ms out, 810–2800 Hz +3 dB, 3500–6300 Hz -4 dB, 9000–16000 Hz -3 dB. 29 ms silence. Take 6 at 0.039 to 1.389 s, 2 ms fade in and 285 ms out, below 175 Hz -4 dB, 190–750 Hz -6 dB, 810–3100 Hz +6 dB, 5100–8700 Hz +5 dB. Third order zero phase Butterworth bands, peak levels 0.94 to 1 before common gain. No overlap or added sound. 48 kHz mono Ogg Vorbis.
- **Ours:** `CrateOpen2-g.ogg` 1.60 s, 19/41/38/2, treble -18 dB, 1172/352/141 Hz.
- **Critic:** passed with the landing at 250 ms, 0.03 dB apart over 50 ms. Sustained chord accounts for 96% ring. Cannot isolate the voice count.
- **Revision h:** Same original Sound recordings and prompts. Linear interpolation in dB. Same EQ and slam as g. The burst now runs from 256 to 506 ms with a 2 ms fade in and 39 ms fade out, joining the slam at 250 ms without silence. Hold the slam through 55 ms, then drop to -8 dB by 120 ms and keep that gain through the fade.
- **Ours:** `CrateOpen2-h.ogg` 1.60 s. Whole 28/33/32/6, treble -14 dB, peaks 141/211/352 Hz. Decay 1.43 s. Hits 0.03 dB apart.
- **Critic:** passed the revised timing and decay. The burst trails into the slam. The chord stays below the slam by 7.51 dB after 120 ms comparing 50 ms windows.
- **Revision j:** Same original Sound recordings and prompts. Gain curves linear in dB. The requested i measured 19/6 at onset but only 17% upper mids overall. Keep the same cuts, fades and relative peaks as h. Start with 700–2800 Hz -3 dB and 3000–16000 -6. From 40 to 55 ms blend linearly into below 185 Hz -6, 200–720 -2, 800–2950 +6 and 3000–16000 -6. Slam below 175 Hz -6, 190–750 -6, 810–3100 +6, 5100–8700 +3. Hold to 55 ms, reach -6 dB at 200 ms and -8 at the end.
- **Ours:** `CrateOpen2-j.ogg` 1.6 s. Whole 24/38/34/4, treble -17 dB, peaks 164/211/352 Hz. Decay 1.43 s.
- **Critic:** passed with 19% above 1 kHz and 6% above 3 kHz at the start. The first 50 ms levels differ by 0.69 dB.

### CrateOpen3

- **Reference:** measured, [Epic chest](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=22s), 0:22.2. Whole 31/22/15/32. See [MEASURED.md](MEASURED.md).
- **Built on:** [Epic chest](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=22s), 0:22.2
- **Idea:** Latch burst then a D minor landing.
- **Prompt:** [burst](raw/CrateOpen3-g-burst.wav) Solo cinematic sound design effect. A single chunky metallic WHUMP as a massive pressure vault lid flies off, followed by a compressed-air jet escaping through the open seal. First the meaty low thud with thick steel clunk, then a trailing turbulent airy whoosh that quickly dies away. Short satisfying and bassy, soft top, clean and dry up close. No swell before the impact. One blow, no other hits, no music, no voices. [slam](raw/CrateOpen3-g-slam.wav) A single original cinematic game reward sound. One mechanical slam together with a short triumphant D minor orchestral stab. Starts immediately with one immense detailed metallic crunch of a component locking home over a heavy drum. A short rich D minor chord rings out of that impact in low strings, horns and resonant metal, voices on D3 F3 A3 with a bass D2 below. The brass chord fades in the rippling textured metallic reverb of a large chamber, dying away smoothly. Full and punchy lows, crisp bright airy details. Only one impact, one chord, no voices or tune or buildup.
- **Made with:** Codex's sound generator. Average stereo to mono. Take 2 burst and hiss 0.241–0.732 s, 2 ms fade in and 112 ms fade out. EQ below 170 Hz −5.4 dB, 200–850 Hz +4 dB, 990–2800 Hz +4.5 dB. Take 4 slam and chord 0.108–2.017 s inserted at 0.491 s (within 9 ms of 0.5), 2 ms fade in and 325 ms out. EQ below 150 Hz −4.2 dB, 185–575 Hz −5.9 dB, 856–2800 Hz −1.9 dB, 3400–15500 Hz −3 dB. Increase tail level linearly in dB by 5.5 dB from 0.55 to 1.11 s into the slam. Third order Butterworth zero phase bands. Relative peak levels 1.018:1 before common gain. No overlap, no added sound. 48 kHz mono Ogg Vorbis.
- **Ours:** `CrateOpen3-g.ogg` 2.40 s, 55/21/17/7, treble -15 dB, 94/211/703 Hz.
- **Critic:** passed with the landing at 500 ms, 1.22 dB apart over 50 ms. Air rush audible between hits.
- **Revision h:** Same original Sound recordings and prompts. Linear interpolation in dB. Same cuts and peak ratio as g. Burst EQ below 170 Hz -5.4 dB, 200–850 +4, 990–2500 +4.5, 3400–14600 -2.7. Slam EQ below 150 Hz -4.2, 185–575 -5.9, 856–2800 -1.9, 3400–15500 -4.6. Replace the old gain curve. Hold through 78 ms, then -7.5 dB at 120 and 500 ms, -5.5 at 700 ms, +3.5 at 1180 ms, +3 at 1350 ms and 0 at 1640 ms.
- **Ours:** `CrateOpen3-h.ogg` 2.40 s. Whole 46/24/23/8, treble -14 dB, peaks 94/211/703 Hz. Decay 1.79 s. Hits 0.72 dB apart at 500 ms.
- **Critic:** passed the revised timing and decay. The burst trails into the slam. The chord stays below the slam by 8.55 dB after 120 ms comparing 50 ms windows.
- **Revision i:** Same original Sound recordings and prompts. Gain curves linear in dB. Same cuts, fades, burst and relative peaks as h. Keep the h slam EQ to 80 ms, then blend linearly by 200 ms into below 150 Hz -6 dB, 185–800 +3, 3400–15500 -4.6. Hold level to 80 ms, reach -6 dB at 200 ms, -5 at 700 ms, 0 from 1180 to 1350 ms, -2 at 1640 ms and -3 at the end.
- **Ours:** `CrateOpen3-i.ogg` 2.4 s. Whole 38/34/21/7, treble -15 dB, peaks 94/211/281 Hz. Decay 1.71 s.
- **Critic:** passed with a fuller chord after the slam. First 50 ms levels at 0 and 500 ms differ by 0.71 dB. Some early chord windows reach 10 dB below the slam.

### Reveal

- **Reference:** measured, [Part appears](https://www.youtube.com/watch?v=GcOSf9favac&t=5s), 0:05.7. Whole 21/12/25/43, treble -11 dB. See [MEASURED.md](MEASURED.md).
- **Built on:** [Part appears](https://www.youtube.com/watch?v=GcOSf9favac&t=5s), 0:05.7
- **Idea:** Single D5 for repeated part reveals with reduced treble.
- **Prompt:** [Tap](raw/Reveal-g-tap.wav) Close-mic stereo field recording of one polished steel tine over a large wooden kalimba body, plucked exactly once on D5. Low tactile thumb knock and a very crisp, detailed metallic chink, then a soft bright D5 with many rich overtones and shivering metallic harmonics decays naturally within half a second. Real acoustic instrument, slightly gritty. Silence after the single note. No other notes, no background or voice. [Note](raw/Reveal-g-note.wav) One bright, crisp pluck of a steel string on a steel acoustic guitar at the high tenth fret, tuned to concert D5. Immediate gentle bassy tap of the palm hitting the soundboard with the note. One sparkling D5 with very strong second and third harmonics, detailed pick scrape, percussive transient and a short sustain. Damp it after half a second. Isolated studio sample with no other notes, no reverb, speech or background.
- **Made with:** Codex's sound generator. Mono. Tap 129–198 ms with 1/18 ms fades, +2 dB below 200 Hz and -6 dB at 3–14 kHz. Note 103–652 ms with 2/160 ms fades, -2.1 dB at 450–760 Hz and -2 dB at 6–16 kHz. Relative peaks 1 to 0.76 with 18 ms overlap.
- **Ours:** `Reveal-g.ogg` 0.60 s, 30/35/25/9, treble -12 dB, 1172/94/586 Hz.
- **Critic:** passed at D5 (587.4 Hz). Sustained note explains 99% ring. No bare whistle. Auditioned at 120 ms spacing with D, F and A.

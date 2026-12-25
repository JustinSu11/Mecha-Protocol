# The references behind each sound

Justin on 2026-12-25: "tell dannys agents to search for references for the sounds that its making. I can tell its not doing that". So every sound starts with a search, and this page shows what it found. Whoever makes a sound fills in its section **before** making it. `tests/soundReferences.luau` fails for every file with version `-e` or later that has no section here. The crate film has [its own list](../../docs/HANDOFF.md).

## How to search

1. **Find at least three, yourself.** The links in [AGAIN.md](AGAIN.md) are places to start, not the search. Look in this order: the game or thing Justin named, another shipped game with the same event, then the real thing or a sound designer who tells how they made theirs. Search live, not from memory, and open each link.
2. **Look at the moment.** A clip called "all sounds" doesn't say which one is which. In a video of somebody playing, stop at the picture where the shot lands, the part breaks or the kill shows up, and take the sound from there.
3. **Measure it.** Open the clip in a browser and paste [measure.js](measure.js) into the console. It plays the moment, saves nothing, and answers with how many sounds there are, when each starts, how long it lasts, where its energy lies and its strongest pitches. Measure at least one of the three.
4. **Write down what happens,** in order: start, middle, end, how long, how high, which material. The generator takes only words, so these words are the prompt.
5. **Make several takes, and measure them the same way.** Keep the two that come closest to the reference. If none is close, change the prompt and go again.

**If you can't open a clip,** say so in its line and find another one that you can open. A page with a description or a free recording is fine. **If you find nothing,** write that in the handoff and leave the sound out. A guess without a reference isn't wanted.

**Never copy.** No audio from a game, a film or a video goes into this repo, into a file or into the generator, and nobody downloads it. We take the idea and the numbers.

With subagents, each one searches for its own sound before it makes it.

## How a section looks

`measured` means with measure.js, `heard` means you listened to it, `read` means somebody describes it. Say honestly which one it was.

```markdown
### NameOfTheSound

- **Reference:** measured, [Name of the game, what plays](https://example.com/one), 0:12: two knocks 0.2 s apart, 73/15/9/4, strongest at 90 and 390 Hz, the second one rings for 1.5 s
- **Reference:** heard, [Another game, same event](https://example.com/two), 1:05: one knock, then a chain that rattles
- **Reference:** read, [A sound designer about it](https://example.com/three): steel doors and a car jack, slowed down
- **Idea:** what these have in common, and what we take from them
- **Prompt:** the words the generator got
- **Ours:** `-e` 70/18/10/2, knocks 0.2 s apart, rings for 1.4 s. `-f` the same with the chain
```

## Sounds

These four searches are in progress. All entries are read only. Each still needs a listening or measurement pass before generation.

### MissileLock

- **Reference:** read, [Modern Warfare JOKR](https://www.youtube.com/watch?v=i1Q6s6nq1qY). The browser played the two-second clip through to Replay. Its audio was unavailable for analysis.
- **Reference:** read, [MW2 Javelin mod notes](https://schaken-mods.com/forums/topic/208780-mw2-javelin-missile-targeting-lock-on-sound/). The author separates acquisition beeps from the higher whine that signals lock in the original game.
- **Reference:** read, [DCS Su-25T manual](https://steamcdn-a.akamaihd.net/steam/apps/223750/manuals/DCS%20World%20Su-25T%20Flight%20Manual%20EN.pdf#page=19). A steady high tone signals radar lock to the target.
- **Idea:** Make the transition from searching to locked unmistakable within 1.5 seconds. Check the relative level and timing of the held buzz against JOKR.

### LowPower

- **Reference:** read, [Zelda Universe on hearts](https://zeldauniverse.net/features/have-a-heart-container-how-energy-recovery-has-changed-in-zelda/). Repeated beeps warn of nearly empty hearts. [Isolated candidate](https://www.myinstants.com/en/instant/zelda-low-health-59989/) for playback.
- **Reference:** read, [Pokemon red health](https://bulbapedia.bulbagarden.net/wiki/Hit_Point). Later games limit the repeating warning to four fading beeps.
- **Reference:** read, [Halo 3 ODST health](https://www.halopedia.org/Stamina). The beep accelerates as health drops, separate from the breathing cue.
- **Idea:** Compare a fading group with a tightening pulse inside the same 0.6-second warning. Keep the remaining 0.4 seconds clear each second.

### Jammed

- **Reference:** read, [Into the Radius weapon guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2879269592). A failed pull clicks once. Engaging the safety leaves it silent.
- **Reference:** read, [Glock and Walther dry fire](https://freesound.org/people/Ruben_Uitenweerde/sounds/486226/). The recording contains multiple dry clicks. Isolate one pull for timing.
- **Reference:** read, [SpeedY arc welder](https://freesound.org/people/SpeedY/sounds/62925/). A short recording of electrical zaps offers a second failure mechanism.
- **Reference:** read, [InMotionAudio ARC](https://sonniss.com/sound-effects/arc/). The designer turns coil recordings into isolated zaps, crackle and sustained buzz.
- **Idea:** Contrast a mechanical stop with an electrical sputter that cuts out before the weapon can fire.

### Spotted

- **Reference:** read, [Siege yellow ping test](https://gameriv.com/ubisoft-testing-new-yellow-ping-sounds-in-rainbow-six-siege/). A camera or drone gives away its position to the target with a ping.
- **Reference:** read, [Respawn audio team](https://www.asoundeffect.com/apex-legends-sound/). Ping types distinguish enemies, places and loot. Teammate cues are lighter to reduce repetition.
- **Reference:** read, [Apex ping](https://www.myinstants.com/en/instant/apex-legends-ping-46725/). The upload title identifies the game but leaves the ping type unclear.
- **Reference:** read, [Combat Interface Ping](https://pixabay.com/sound-effects/film-special-effects-ui-combat-interface-ping-537291/). The designer tags the short interface cue as soft and digital.
- **Idea:** Test a distinct initial mark and a lighter repeatable ping within half a second. Check the Siege attack and decay before choosing either. No voice.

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

The first 14 searches are in progress. Gameplay descriptions identify events to locate in footage. Catalog durations are listing data. All entries are read only. Each still needs a listening or measurement pass before generation.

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

### Hit

- **Reference:** read, [War Thunder update](https://warthunder.com/en/game/changelog/current/1519). Interior hit sounds distinguish shell types even at the same calibre.
- **Reference:** read, [World of Tanks 9.16](https://thearmoredpatrol.com/2016/09/24/version-9-16-new-sound-features/). The sound communicates how much damage the shell did.
- **Reference:** read, [All Metal catalog](https://www.asoundeffect.com/wp-content/uploads/2020/05/All-Metal-Metadata.pdf). AMTL-012 lists a 0.6 s clank with a rattle and AMTL-062 a 0.9 s armor strike.
- **Idea:** For the three 0.9 s takes, vary how the plate reacts after contact. Compare a short dry clank with a trailing hardware rattle.

### HeavyHit

- **Reference:** read, [War Thunder interior hits](https://warthunder.com/en/game/changelog/current/1519). The listener inside the vehicle gets distinct feedback for explosive and solid impacts.
- **Reference:** read, [World of Tanks calibre feedback](https://thearmoredpatrol.com/2016/09/24/version-9-16-new-sound-features/). Approximate calibre is audible.
- **Reference:** read, [Collision catalog, page 7](https://www.asoundeffect.com/wp-content/uploads/2024/10/RTSB-COLLISION-Data-Sheet.pdf#page=7). A large plate clangs deeply while a container resonates more dully.
- **Reference:** read, [Resonant Metal](https://www.asoundeffect.com/sound-library/resonant-metal/). Heavy impacts sustain while smaller pieces give a higher tone.
- **Idea:** Make the larger plate audible over 2.2 s. Compare a deep enclosed crash with an open ringing strike that carries a thin overtone.

### MortarBurst

- **Reference:** read, [Warfare 3 field recordings](https://sonniss.com/sound-effects/the-warfare-library-3-heavy-bombardment/). Separate impact-site and firing-site perspectives include falling debris and long tails.
- **Reference:** read, [Battlefield 1 team](https://www.asoundeffect.com/battlefield-1-sound/). Reflections and fragments falling nearby communicate scale after the concussion.
- **Reference:** read, [Mortar catalog](https://blanksound.org/category/mortar). The ten-second shot and explosion listing includes both events. Locate the second before measuring. Recording provenance is unclear.
- **Idea:** Start at ground impact since MortarFall covers approach. Compare a sparse stone fall with an exposed low rolling decay. Let both fall continuously over four seconds.

### Blink

- **Reference:** read, [Tracer](https://www.icy-veins.com/overwatch/tracer-abilities-strategy). Nearby opponents hear each blink.
- **Reference:** read, [Yoru Gatecrash](https://wiki.playvalorant.com/en-us/Gatecrash). The arrival announces the destination. The listed action times describe gameplay.
- **Reference:** read, [Teleport design notes](https://freesound.org/people/guillermochicasonido/sounds/667633/). Resonant fizz reverses on departure and runs forward on arrival.
- **Reference:** read, [Tsugi teleporter](https://tsugi-studio.com/blog/2021/12/14/designing-sounds-for-a-sci-fi-movie-2/). A low accelerating layer and modulation deepen the final sweep.
- **Idea:** Compare mirrored resonant motion with a low motor surge. Land distinctly within one second.

### Emp

- **Reference:** read, [Siege, Shadow Legacy](https://www.ubisoft.com/en-gb/game/rainbow-six/siege/news-updates/seasons/shadowlegacy). Thatcher temporarily disables electronics. Listen for the shutdown moment.
- **Reference:** read, [Electromagnetic Fields](https://www.evocativesound.com/2024/07/02/electromagnetic-fields/). Induction coils pick up hum, pulses and glitches from working equipment.
- **Reference:** read, [EMP Blast](https://pixabay.com/sound-effects/musical-emp-blast-107780/). A three-second player with tags suggesting a descending pulse. Verify its contour before use.
- **Idea:** Compare a descending electric wave with a spreading hum whose pulses stutter out one by one. Avoid an explosive start in both 2.5 s versions.

### HitMark

- **Reference:** read, [Robocraft HUD patch](https://www.indiedb.com/games/robocraft/news/spectator-mode-new-tech-tree-and-new-hud-goodies). Freejam raised the confirmed-hit level so players could hear whether shots connected.
- **Reference:** read, [Freejam weapon feedback](https://store.steampowered.com/news/posts/?appids=301520&enddate=1534434457). Find a white damage number from the shooter for a normal hit. Red indicates a critical.
- **Reference:** read, [Overwatch hit confirmation](https://www.pcgamer.com/overwatchs-hit-sound-effect-is-apparently-powered-by-beer/). A shortened bottle opening provided a distinct attack independent of weapon type.
- **Idea:** Compare a tiny pressure pop with a sharper tick. Check twelve triggers per second so overlapping 0.12 s cues stay clean.

### Kill

- **Reference:** read, [Robocraft balance update](https://www.indiedb.com/games/robocraft/news/community-balance-update-now-live). The kill feed includes AI kills. Use the feed to distinguish a final hit from a large break.
- **Reference:** read, [Battlefield 1 players](https://www.reddit.com/r/battlefield_one/comments/1jerlzt/). Players describe a distinct confirmation jingle.
- **Reference:** read, [MadPanCake kill impact](https://freesound.org/people/MadPanCake/sounds/567848/). The designer describes a bass-heavy metallic reward.
- **Idea:** Compare a bright confirmation ring with a weightier metallic accent. Check whether the 1.6 s decay obscures the next ordinary hit.

### Ram

- **Reference:** read, [Robocraft Tesla introduction](https://www.moddb.com/games/robocraft/news/robocraft-tanks-are-rollin-out). Early blades discharged once on contact.
- **Reference:** read, [Maximum Loadout](https://www.moddb.com/games/robocraft/news/robocraft-maximum-loadout). Later contact damage continued. Isolate the first collision before sustained grinding.
- **Reference:** read, [RoboCo collision design](https://www.roboco.co/devblog/crashes-thuds-and-squeaks-oh-my/). The system considers both objects, their speed and direction.
- **Idea:** Try a full frontal slam and a glancing crunch with a short scrape. Both should finish inside 0.6 s.

### PartBreak

- **Reference:** read, [Robocraft damage feedback](https://store.steampowered.com/news/posts/?appids=301520&enddate=1534434457). Losing a joint can detach several blocks at once. Focus on separation before the pieces hit ground.
- **Reference:** read, [All Metal](https://www.asoundeffect.com/wp-content/uploads/2020/05/All-Metal-Metadata.pdf). AMTL-035 lists a 1.9 s armor crash and AMTL-069 a longer strike with a ringing overtone.
- **Reference:** read, [Battlefield 1 audio team](https://www.asoundeffect.com/battlefield-1-sound/). Fragments and the initial pressure event play separate roles in conveying force.
- **Idea:** Lead with a joint giving way. Compare a restrained pressure burst underneath with a ring of torn hardware trailing the snap over 2.2 s.

### ShieldHit

- **Reference:** read, [Freejam electroplates](https://store.steampowered.com/news/posts/?appids=301520&enddate=1406382336&feed=steam_community_announcements). A full depletion triggers an alarm. Find a shield that survives the shot to avoid sampling the wrong event.
- **Reference:** read, [Robocraft discs](https://www.moddb.com/games/robocraft/news/robocraft-maximum-loadout). Check an enemy round stopping at the disc. Friendly shots pass through.
- **Reference:** read, [Apex Legends team](https://www.asoundeffect.com/apex-legends-sound/). The Bubble Shield states use a synthesizer with further movement and texture processing.
- **Idea:** Compare a deflected kinetic knock spreading into a thin electric ripple with a modulated field briefly buckling and recovering over 0.9 s.

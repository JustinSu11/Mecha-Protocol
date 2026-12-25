# The references behind each sound

Justin on 2026-12-25: "tell dannys agents to search for references for the sounds that its making. I can tell its not doing that". So every sound starts with a search, and this page shows what it found. Whoever makes a sound fills in its section **before** making it. `tests/soundReferences.luau` fails for every file with version `-e` or later that has no section here. The crate film has [its own list](../../docs/HANDOFF.md).

## How to search

1. **Find at least three, yourself.** The links in [AGAIN.md](AGAIN.md) are places to start, not the search. Look in this order: the game or thing Justin named, another shipped game with the same event, then the real thing or a sound designer who tells how they made theirs. Search live, not from memory, and open each link.
2. **Look at the moment.** A clip called "all sounds" doesn't say which one is which. In a video of somebody playing, stop at the picture where the shot lands, the part breaks or the kill shows up, and take the sound from there.
3. **Measure it.** Open the clip in a browser and paste [measure.js](measure.js) into the console. It plays the moment, saves nothing, and answers with how many sounds there are, when each starts, how long it lasts, where its energy lies and its strongest pitches. Measure at least one of the three. **If you can't run it,** put the link, the second and what should happen there into your reply in the handoff, and Claude measures it for you.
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

The first 14 searches are done. The `read` lines are from Danny's agent, the `measured` ones from Claude, and each of the 14 has at least one. Catalog durations are listing data. Numbers from a match in Robocraft are what a sound adds to the fight around it, because other guns fire at the same time. E and F use original procedural synthesis with five candidates per take. G uses Codex Sound directly, one generation per file. Each G prompt ended with "Isolated single sound effect on silence. No music, speech, ambient bed, clipping or harsh treble." I trimmed the leads, folded to mono, equalized and faded the tails, then set level by linear gain and encoded to 48 kHz Vorbis. Ours lists the four bands for the full decoded file, then its first 50 ms, then the last time within 20 dB of peak frame energy. Multi-take entries follow file order. We used the measure.js analysis with local 2048-sample Blackman windows every 10 ms, so frame timing can differ from browser playback.

### MissileLock

- **Reference:** read, [Modern Warfare JOKR](https://www.youtube.com/watch?v=i1Q6s6nq1qY). The browser played the two-second clip through to Replay. Its audio was unavailable for analysis.
- **Reference:** read, [MW2 Javelin mod notes](https://schaken-mods.com/forums/topic/208780-mw2-javelin-missile-targeting-lock-on-sound/). The author separates acquisition beeps from the higher whine that signals lock in the original game.
- **Reference:** read, [DCS Su-25T manual](https://steamcdn-a.akamaihd.net/steam/apps/223750/manuals/DCS%20World%20Su-25T%20Flight%20Manual%20EN.pdf#page=19). A steady high tone signals radar lock to the target.
- **Reference:** measured, [the Javelin in Modern Warfare 2](https://www.youtube.com/watch?v=Y-n6rx612hA), 0:00: three quiet beeps at 0.18, 0.78 and 1.39 s, each 0.1 s long, 0/0/15/85, strongest at 4,640 and 2,460 Hz. At 2.01 s one tone, 11 dB louder and held for 0.84 s, 0/0/95/5, three pitches at once: 2,790, 3,020 and 3,260 Hz
- **Reference:** measured, [the Javelin in Call of Duty 4](https://www.youtube.com/watch?v=6IL-tOXLj38), 0:00: four beeps about 0.5 s apart, then from 2.84 s the same three pitches for 1.75 s, 10 dB louder, 0/0/90/10
- **Reference:** measured, [the JOKR in Modern Warfare](https://www.youtube.com/watch?v=i1Q6s6nq1qY), 0:00: a beep every 0.4 s (0.14, 0.54, 0.95 s), 14 dB down after 0.1 s and 28 dB down after 0.2 s, about 0/0/45/55, strongest at 2,300 to 2,390 and 4,100 Hz. The clip ends at 1.88 s, before the lock, so it can't show the held tone
- **Idea:** Make the transition from searching to locked unmistakable within 1.5 seconds. Check the relative level and timing of the held buzz against JOKR.
- **Prompt:** **E** Three quiet 100 ms search blips spaced 220 ms apart. Snap into a louder octave-lowered three-mode transducer buzz for the last 0.83 s. **F** Space three decaying radar pulses about 400 ms apart. Confirm lock with a short dense vibrating buzz under 2.8 kHz.
- **Ours:** **E** 0/3/97/0 overall (0/0/100/0 at onset), 1.50 s. **F** 0/0/100/0 overall (0/0/100/0 at onset), 1.50 s.

### LowPower

- **Reference:** read, [Zelda Universe on hearts](https://zeldauniverse.net/features/have-a-heart-container-how-energy-recovery-has-changed-in-zelda/). Repeated beeps warn of nearly empty hearts. [Isolated candidate](https://www.myinstants.com/en/instant/zelda-low-health-59989/) for playback.
- **Reference:** read, [Pokemon red health](https://bulbapedia.bulbagarden.net/wiki/Hit_Point). Later games limit the repeating warning to four fading beeps.
- **Reference:** read, [Halo 3 ODST health](https://www.halopedia.org/Stamina). The beep accelerates as health drops, separate from the breathing cue.
- **Reference:** measured, [low health in Halo](https://www.youtube.com/watch?v=Dluhm2g5OOU), 0:00: the same beep every 0.19 s, 0/82/18/0, 703 and 1,172 Hz at once. When it is over, a hum climbs from 94 to 117 Hz and from 258 to 352 Hz
- **Reference:** measured, [low hearts in Zelda](https://www.youtube.com/watch?v=RusBcec5nEU), 0:00: one beep of 0.12 s at 0.70 s, 0/0/89/11, 1,172 and 3,492 Hz, and it stops dead (36 dB down after 0.15 s)
- **Idea:** Compare a fading group with a tightening pulse inside the same 0.6-second warning. Keep the remaining 0.4 seconds clear each second.
- **Prompt:** **E** Pulse the same two-mode alarm at 703 and 1172 Hz three times, 190 ms apart. Leave a small resonating motor hum as it releases. **F** One clipped 120 ms emergency chirp with a fixed 1172 Hz center, a softer octave overtone and a small relay release. Leave the rest clear.
- **Ours:** **E** 0/82/17/0 overall (0/82/18/0 at onset), 0.54 s. **F** 0/1/99/0 overall (0/2/98/0 at onset), 0.15 s.

### Jammed

- **Reference:** read, [Into the Radius weapon guide](https://steamcommunity.com/sharedfiles/filedetails/?id=2879269592). A failed pull clicks once. Engaging the safety leaves it silent.
- **Reference:** read, [Glock and Walther dry fire](https://freesound.org/people/Ruben_Uitenweerde/sounds/486226/). The recording contains multiple dry clicks. Isolate one pull for timing.
- **Reference:** read, [SpeedY arc welder](https://freesound.org/people/SpeedY/sounds/62925/). A short recording of electrical zaps offers a second failure mechanism.
- **Reference:** read, [InMotionAudio ARC](https://sonniss.com/sound-effects/arc/). The designer turns coil recordings into isolated zaps, crackle and sustained buzz.
- **Reference:** measured, [sparks of a welder](https://www.youtube.com/watch?v=xdr2IPoPMnQ), 0:00: 15 bursts in 5 s, never evenly spaced (0.13 to 0.43 s apart), each 0.12 to 0.56 s long, 0/4/18/78, strongest at 4,590, 1,710 and 3,490 Hz. Take the rhythm, not the brightness
- **Reference:** measured, [the click of an empty gun](https://www.youtube.com/watch?v=sr6p9_w3ogI), 0:00: two clicks 0.12 s apart, each 0.1 s, 0/1/32/67, strongest at 2,040, 2,740 and 6,230 Hz. Too bright for Justin as it is
- **Idea:** Contrast a mechanical stop with an electrical sputter that cuts out before the weapon can fire.
- **Prompt:** **E** A dry trigger jams. Two sharp mechanical clicks about 120 ms apart, spring chatter between and a darker catch behind each strike. No discharge. **F** Two uneven bursts of arc welding sparks. Darken the individual snaps around 1.7 kHz and let the coil chatter die between bursts.
- **Ours:** **E** 0/18/82/1 overall (0/20/80/1 at onset), 0.19 s, 0/18/82/0 overall (0/15/85/0 at onset), 0.21 s. **F** 0/32/68/0 overall (0/42/58/0 at onset), 0.31 s, 0/30/69/0 overall (0/33/66/0 at onset), 0.34 s.

### Spotted

- **Reference:** read, [Siege yellow ping test](https://gameriv.com/ubisoft-testing-new-yellow-ping-sounds-in-rainbow-six-siege/). A camera or drone gives away its position to the target with a ping.
- **Reference:** read, [Respawn audio team](https://www.asoundeffect.com/apex-legends-sound/). Ping types distinguish enemies, places and loot. Teammate cues are lighter to reduce repetition.
- **Reference:** read, [Apex ping](https://www.myinstants.com/en/instant/apex-legends-ping-46725/). The upload title identifies the game but leaves the ping type unclear.
- **Reference:** read, [Combat Interface Ping](https://pixabay.com/sound-effects/film-special-effects-ui-combat-interface-ping-537291/). The designer tags the short interface cue as soft and digital.
- **Reference:** measured, [pings in Apex Legends](https://www.youtube.com/watch?v=zURXbRwLrhw), 0:00: a small knock at 141 Hz, 57/18/7/19, right after it a tone of 0.2 s at 891, 1,102 and 1,758 Hz, 4/6/57/33, then 1,102 Hz rings on quietly
- **Not found:** the yellow ping of Siege by itself. In five clips the noise of the match covers it, and the clear beep in them repeats once a second, so it is a clock. Please don't guess its pitch
- **Idea:** Test a distinct initial mark and a lighter repeatable ping within half a second. Check the Siege attack and decay before choosing either. No voice.
- **Prompt:** **E** A small 141 Hz knock opens into a single resonant ping at 891, 1102 and 1758 Hz. Let the center ring out softly. **F** A lighter repeatable digital marker. Soften the low knock, shorten the bright partials and pair a muted lower resonance with a short 1102 Hz ping.
- **Ours:** **E** 14/4/82/0 overall (51/15/34/0 at onset), 0.40 s. **F** 3/12/85/0 overall (5/17/78/0 at onset), 0.26 s.

### Hit

- **Reference:** read, [War Thunder update](https://warthunder.com/en/game/changelog/current/1519). Interior hit sounds distinguish shell types even at the same calibre.
- **Reference:** read, [World of Tanks 9.16](https://thearmoredpatrol.com/2016/09/24/version-9-16-new-sound-features/). The sound communicates how much damage the shell did.
- **Reference:** read, [All Metal catalog](https://www.asoundeffect.com/wp-content/uploads/2020/05/All-Metal-Metadata.pdf). AMTL-012 lists a 0.6 s clank with a rattle and AMTL-062 a 0.9 s armor strike.
- **Reference:** measured, [hits on a tank in War Thunder](https://www.youtube.com/watch?v=vCAdnpFpDF8), 0:05: a blow at 94 Hz, 65/10/18/6, after 0.05 s steel at 867 and 914 Hz for 0.1 s, 32/18/35/14, then a rumble at 47, 117 and 445 Hz
- **Reference:** measured, [ricochets in World of Tanks Blitz](https://www.youtube.com/watch?v=XV739HzSfHs), 0:07: 53/25/17/6 at 141, 234 and 352 Hz, then 45/39/15/1, rings for 2.4 s. The gun is in it too, so use it for the ring and not for the start
- **Idea:** For the three 0.9 s takes, vary how the plate reacts after contact. Compare a short dry clank with a trailing hardware rattle.
- **Prompt:** **E** War Thunder hull strike, steel ringing a moment later, then the chassis shudders. **F** Armor clank with loose fasteners rattling against the back plate. **G** Take 1. Close dry game foley. One immediate blunt shell strike on massive tank armor. A 94 Hz punch followed 50 ms later by a short double steel ring around 870 and 914 Hz. Rough chassis vibration dwindles to silence by 0.9 s. Take 2. One hard glancing impact on thick bolted steel armor close to the listener. Deep hull knock then a brief ragged metallic scrape and two tiny loose fastener ticks, dying out within 0.9 seconds. Take 3. A single heavy projectile slams into a hollow steel armored vehicle side panel. From inside the machine, low blunt thud, instant flexing plate clang with a short resonant shiver and muted debris rattle fading by 0.9 seconds.
- **Ours:** **E** 54/9/37/0 overall (66/13/21/1 at onset), 0.23 s, 53/10/38/0 overall (66/15/19/0 at onset), 0.23 s, 56/9/34/0 overall (70/11/19/0 at onset), 0.25 s. **F** 60/13/27/0 overall (68/10/21/0 at onset), 0.24 s, 56/15/29/0 overall (66/13/21/0 at onset), 0.25 s, 57/15/28/0 overall (66/13/20/1 at onset), 0.25 s. **G** 78/18/4/0 overall (65/25/10/0 at onset), 0.43 s, 19/55/25/1 overall (17/51/31/1 at onset), 0.15 s, 73/19/8/0 overall (78/7/15/0 at onset), 0.43 s.

### HeavyHit

- **Reference:** read, [War Thunder interior hits](https://warthunder.com/en/game/changelog/current/1519). The listener inside the vehicle gets distinct feedback for explosive and solid impacts.
- **Reference:** read, [World of Tanks calibre feedback](https://thearmoredpatrol.com/2016/09/24/version-9-16-new-sound-features/). Approximate calibre is audible.
- **Reference:** read, [Collision catalog, page 7](https://www.asoundeffect.com/wp-content/uploads/2024/10/RTSB-COLLISION-Data-Sheet.pdf#page=7). A large plate clangs deeply while a container resonates more dully.
- **Reference:** read, [Resonant Metal](https://www.asoundeffect.com/sound-library/resonant-metal/). Heavy impacts sustain while smaller pieces give a higher tone.
- **Reference:** measured, [a big metal clang](https://www.youtube.com/watch?v=0uSj7Qaw8-Y), 0:01: at 1.89 s 35/16/31/19, strongest at 47, 234 and 164 Hz, then 74/11/11/4 for 1.5 s with a thin ring at 2,600 Hz
- **Reference:** measured, [the first shot in World of Tanks](https://www.youtube.com/watch?v=RReTMVqeA2Y), 0:00: 85/14/1/0 at 117 to 141 and 422 Hz, rings for 0.84 s. This is the gun. Which of the later sounds is the hit isn't clear from the picture
- **Idea:** Make the larger plate audible over 2.2 s. Compare a deep enclosed crash with an open ringing strike that carries a thin overtone.
- **Prompt:** **E** Large steel clang, a deep aftershock and fine high ring drifting away. **F** Deep plate impact with a delayed War Thunder steel double resonance above the hull.
- **Ours:** **E** 72/18/10/0 overall (38/29/32/1 at onset), 0.77 s. **F** 73/13/14/0 overall (50/21/29/1 at onset), 0.93 s.

### MortarBurst

- **Reference:** read, [Warfare 3 field recordings](https://sonniss.com/sound-effects/the-warfare-library-3-heavy-bombardment/). Separate impact-site and firing-site perspectives include falling debris and long tails.
- **Reference:** read, [Battlefield 1 team](https://www.asoundeffect.com/battlefield-1-sound/). Reflections and fragments falling nearby communicate scale after the concussion.
- **Reference:** read, [Mortar catalog](https://blanksound.org/category/mortar). The ten-second shot and explosion listing includes both events. Locate the second before measuring. Recording provenance is unclear.
- **Reference:** measured, [an incoming mortar shell](https://www.youtube.com/watch?v=0Q8zA4Ja2qg), 0:02: it whistles for 1 s at 2,230 and 2,670 Hz, then lands at 3.12 s, 22/42/35/1 at 70, 492 and 750 Hz. After 0.13 s 56/33/11/0, after 0.45 s 94/4/2/0 at 47 Hz and 16 dB quieter. It gets darker all the way, but it is over after 1 s and ours carries for 4
- **Idea:** Start at ground impact since MortarFall covers approach. Compare a sparse stone fall with an exposed low rolling decay. Let both fall continuously over four seconds.
- **Prompt:** **E** Incoming shell at impact, a sharp midrange concussion collapsing into a low rolling tail. **F** Ground impact, scattered stones over a trailing field echo.
- **Ours:** **E** 71/17/11/0 overall (23/41/37/0 at onset), 1.67 s. **F** 71/17/12/0 overall (27/39/34/0 at onset), 1.63 s.

### Blink

- **Reference:** read, [Tracer](https://www.icy-veins.com/overwatch/tracer-abilities-strategy). Nearby opponents hear each blink.
- **Reference:** read, [Yoru Gatecrash](https://wiki.playvalorant.com/en-us/Gatecrash). The arrival announces the destination. The listed action times describe gameplay.
- **Reference:** read, [Teleport design notes](https://freesound.org/people/guillermochicasonido/sounds/667633/). Resonant fizz reverses on departure and runs forward on arrival.
- **Reference:** read, [Tsugi teleporter](https://tsugi-studio.com/blog/2021/12/14/designing-sounds-for-a-sci-fi-movie-2/). A low accelerating layer and modulation deepen the final sweep.
- **Reference:** measured, [Tracer's blink in Overwatch](https://www.youtube.com/watch?v=dqN9LMUmWhU), 0:00: three blinks at 0.05, 0.84 and 1.54 s, each about 0.23 s. A puff of air opens each one, from 12/10/50/28 at 1,900 and 2,180 Hz to 15/19/12/53, and drops into the bass within 0.1 s
- **Reference:** measured, [Yoru's teleport in Valorant](https://www.youtube.com/watch?v=QG1l7J7eBZY), 0:04: from 4.05 s it sinks in three steps over 1 s, 28/36/30/7 at 305 and 141 Hz, then 56/24/16/4, then 71/9/9/10 at 117 Hz
- **Idea:** Compare mirrored resonant motion with a low motor surge. Land distinctly within one second.
- **Prompt:** **E** One quick breath of displaced air with two soft upper resonances. Pull into a low rounded fold within a tenth of a second and leave a fading pocket of air. **F** Shift through three overlapping depths in one second, opening with a hollow 305 Hz motor flutter, settling into a 117 Hz arrival as the upper air recedes. **G** A single near-field sci-fi teleport. Immediate soft puff of displaced air, a brief airy shimmer around 1900 Hz swept rapidly down into a low soft pressure pulse at 120 Hz in the first quarter second, a diffuse suction sound resolving to silence before one second. No whip crack.
- **Ours:** **E** 31/24/45/0 overall (12/24/64/0 at onset), 0.27 s. **F** 52/26/21/0 overall (33/37/30/0 at onset), 0.82 s. **G** 80/20/0/0 overall (4/93/3/0 at onset), 0.32 s.

### Emp

- **Reference:** read, [Siege, Shadow Legacy](https://www.ubisoft.com/en-gb/game/rainbow-six/siege/news-updates/seasons/shadowlegacy). Thatcher temporarily disables electronics. Listen for the shutdown moment.
- **Reference:** read, [Electromagnetic Fields](https://www.evocativesound.com/2024/07/02/electromagnetic-fields/). Induction coils pick up hum, pulses and glitches from working equipment.
- **Reference:** read, [EMP Blast](https://pixabay.com/sound-effects/musical-emp-blast-107780/). A three-second player with tags suggesting a descending pulse. Verify its contour before use.
- **Reference:** measured, [Thatcher's EMP grenade in Siege](https://www.youtube.com/watch?v=kA0-nQAx4mM), 0:02: a crackle of 0.5 s without any bass, 1/7/58/33 at 1,100, 1,780 and 2,720 Hz, then 3/9/33/55, and it turns into a hum at 117 and 234 Hz, 77/8/4/10, that lasts for seconds
- **Reference:** measured, [the EMP grenade in Cyberpunk 2077](https://www.youtube.com/watch?v=8uQabq0f88w), 0:00: two pulses 0.16 s apart, 30/25/25/20 and 37/8/21/34, then 1.2 s of crackle that thins out, 22/9/21/48, strongest at 94, 375 and 1,310 Hz
- **Idea:** Compare a descending electric wave with a spreading hum whose pulses stutter out one by one. Avoid an explosive start in both 2.5 s versions.
- **Prompt:** **E** Spread a half-second fan of electrical arcs around 1100, 1780 and 2720 Hz. Draw it into a beating transformer hum near 117 and 234 Hz, gradually powering down. **F** Two smooth voltage pulses 160 ms apart open a spreading field. Scatter short arcs around 1310 Hz for 1.2 seconds, leaving the low 94 Hz coil and its 375 Hz vibration to fade.
- **Ours:** **E** 49/17/33/0 overall (0/6/90/3 at onset), 2.15 s. **F** 31/14/55/0 overall (35/24/41/0 at onset), 1.52 s.

### HitMark

- **Reference:** read, [Robocraft HUD patch](https://www.indiedb.com/games/robocraft/news/spectator-mode-new-tech-tree-and-new-hud-goodies). Freejam raised the confirmed-hit level so players could hear whether shots connected.
- **Reference:** read, [Freejam weapon feedback](https://store.steampowered.com/news/posts/?appids=301520&enddate=1534434457). Find a white damage number from the shooter for a normal hit. Red indicates a critical.
- **Reference:** read, [Overwatch hit confirmation](https://www.pcgamer.com/overwatchs-hit-sound-effect-is-apparently-powered-by-beer/). A shortened bottle opening provided a distinct attack independent of weapon type.
- **Reference:** measured, [a match in Robocraft](https://www.youtube.com/watch?v=Hi3TmTj7DIg), 5:54: 15 hits, each compared with the 0.4 s before it. The white number shows up first. About 0.15 s later a low thud rises 3 to 5 dB out of the fight, from 100 to 315 Hz and most at 125 and 250 Hz, for 0.3 s, with a small click (2 dB) at 2,000 to 2,500 Hz. What it adds is 58/27/11/4. The clearest ones are at 531.2 and 534.05 s, more at 354.0, 379.3, 380.0, 381.2 and 541.0 s
- **Reference:** measured, [the hit marker in Overwatch](https://www.youtube.com/watch?v=-KkysSuEZSQ), 0:00: a tick of 0.13 s at 1,055 to 1,195 Hz, 6/20/52/22
- **Idea:** Compare a tiny pressure pop with a sharper tick. Check twelve triggers per second so overlapping 0.12 s cues stay clean.
- **Prompt:** **E** Compress a muted 125 Hz plate thud into 120 ms with a smaller 250 Hz knock and a faint dry steel click near 2 kHz. **F** Start with a compact pressure pop. Leave a short, softened metal tick around 1.1 kHz that clears before the next round.
- **Ours:** **E** 60/27/12/0 overall (60/27/13/0 at onset), 0.08 s. **F** 5/21/74/0 overall (5/21/74/0 at onset), 0.08 s.

### Kill

- **Reference:** read, [Robocraft balance update](https://www.indiedb.com/games/robocraft/news/community-balance-update-now-live). The kill feed includes AI kills. Use the feed to distinguish a final hit from a large break.
- **Reference:** read, [Battlefield 1 players](https://www.reddit.com/r/battlefield_one/comments/1jerlzt/). Players describe a distinct confirmation jingle.
- **Reference:** read, [MadPanCake kill impact](https://freesound.org/people/MadPanCake/sounds/567848/). The designer describes a bass-heavy metallic reward.
- **Reference:** measured, [a match in Robocraft](https://www.youtube.com/watch?v=Hi3TmTj7DIg), 6:23: a white flash at 383.40 s, the red banner with the name at 383.85 s. From 0.2 to 0.8 s after the flash a low boom stands 3 to 6 dB above the fight at 100 to 160 Hz, 47/13/37/4 at its loudest, with 1 to 3 dB more at 1,000 to 2,500 Hz. A second kill at 549.0 s has the boom too, 3 to 7 dB at 63 to 125 Hz for 0.3 s. We found no jingle in either one, but other guns fire over both
- **Reference:** measured, [the kill sound of Titanfall 2](https://www.youtube.com/watch?v=BPlXiPgiQKw), 0:00: a knock at 0.02 s, 74/14/11/1 at 70 and 1,172 Hz, a second one at 0.26 s, 45/30/22/3 at 94, 305 and 375 Hz, a faint third at 0.65 s, then a tail of 1.3 s
- **Idea:** Compare a bright confirmation ring with a weightier metallic accent. Check whether the 1.6 s decay obscures the next ordinary hit.
- **Prompt:** **E** One broad, low combat boom, cresting near 110 Hz with a brief steel edge in the first instant. Let the body recede into the fight without a jingle. **F** Two steel knocks 240 ms apart. A deep 70 Hz thump carries a thin bright edge. A broader 94 Hz reply and faint third return leave a low tail.
- **Ours:** **E** 81/10/9/0 overall (50/21/29/0 at onset), 0.60 s. **F** 82/12/6/0 overall (71/10/19/0 at onset), 0.88 s.

### Ram

- **Reference:** read, [Robocraft Tesla introduction](https://www.moddb.com/games/robocraft/news/robocraft-tanks-are-rollin-out). Early blades discharged once on contact.
- **Reference:** read, [Maximum Loadout](https://www.moddb.com/games/robocraft/news/robocraft-maximum-loadout). Later contact damage continued. Isolate the first collision before sustained grinding.
- **Reference:** read, [RoboCo collision design](https://www.roboco.co/devblog/crashes-thuds-and-squeaks-oh-my/). The system considers both objects, their speed and direction.
- **Reference:** measured, [a robot with a ram in Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), 1:57: the two robots touch at 117.9 s and push until 119.4 s. In the first 0.2 s nothing gets louder. What rises after 0.4 s comes with the next shots. So here the collision has almost no sound of its own. It is one collision, we found no second one
- **Reference:** measured, [metal in a car crash](https://www.youtube.com/watch?v=JbbpI4nh8kE), 0:00: one slam at 0.67 s, 65/12/12/12 at 47, 188 and 563 Hz, then crushed metal, 48/17/22/13. It runs for 2.7 s, so ours takes only the start
- **Idea:** Try a full frontal slam and a glancing crunch with a short scrape. Both should finish inside 0.6 s.
- **Prompt:** **E** A barely perceptible close body contact. A short rounded push against padded steel gives way immediately, without a metallic report. **F** A single front-on chassis slam with 47 and 188 Hz weight. Several crumpling folds chatter around 560 Hz as the metal compresses and stops.
- **Ours:** **E** 95/5/0/0 overall (94/6/0/0 at onset), 0.12 s. **F** 74/13/13/0 overall (68/22/10/0 at onset), 0.31 s.

### PartBreak

- **Reference:** read, [Robocraft damage feedback](https://store.steampowered.com/news/posts/?appids=301520&enddate=1534434457). Losing a joint can detach several blocks at once. Focus on separation before the pieces hit ground.
- **Reference:** read, [All Metal](https://www.asoundeffect.com/wp-content/uploads/2020/05/All-Metal-Metadata.pdf). AMTL-035 lists a 1.9 s armor crash and AMTL-069 a longer strike with a ringing overtone.
- **Reference:** read, [Battlefield 1 audio team](https://www.asoundeffect.com/battlefield-1-sound/). Fragments and the initial pressure event play separate roles in conveying force.
- **Reference:** measured, [a robot blows up in Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), 1:50: at 110.6 s the cubes fly apart, and every band rises at once by 5 to 11 dB for 0.2 s, 64/20/14/3 at 47, 188, 281 and 633 Hz. After 0.4 s it is back in the fight. This is the whole robot. We found no moment where a single joint can be heard, because the cubes come off with the hit itself
- **Reference:** measured, [metal that breaks](https://www.youtube.com/watch?v=W7VKQQPk7bg), 0:00: 79/19/2/0 at 47 and 352 Hz, then torn metal for 2 s, 41/23/27/10
- **Idea:** Lead with a joint giving way. Compare a restrained pressure burst underneath with a ring of torn hardware trailing the snap over 2.2 s.
- **Prompt:** **E** A joint fails in one compact, low pressure burst. A 47 Hz core kicks loose a plate at 188 Hz and brackets around 280 and 630 Hz. Pull the main blast back within 400 ms. **F** Start with a deep shearing blow near 47 Hz and a loaded brace at 350 Hz. Pull a steel seam apart in irregular groups, the loose edges ringing down over two seconds. **G** One mechanized arm violently tears free at its joint, close dry game foley. Start with a compact deep pressure burst and heavy shear snapping bolts together, then twisting sheet steel rips in uneven strands and small fragments tick away to silence over two seconds. No ground impact.
- **Ours:** **E** 81/12/7/0 overall (62/24/14/0 at onset), 0.35 s. **F** 62/21/17/0 overall (75/20/4/0 at onset), 0.70 s. **G** 84/8/8/0 overall (63/8/28/0 at onset), 0.44 s.

### ShieldHit

- **Reference:** read, [Freejam electroplates](https://store.steampowered.com/news/posts/?appids=301520&enddate=1406382336&feed=steam_community_announcements). A full depletion triggers an alarm. Find a shield that survives the shot to identify the right event.
- **Reference:** read, [Robocraft discs](https://www.moddb.com/games/robocraft/news/robocraft-maximum-loadout). Check an enemy round stopping at the disc. Friendly shots pass through.
- **Reference:** read, [Apex Legends team](https://www.asoundeffect.com/apex-legends-sound/). The Bubble Shield states use a synthesizer with further movement and texture processing.
- **Reference:** measured, [a shield that holds in Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM), 1:56: the shot lands at 116.75 s, the bubble flashes white and turns blue, and the robot drives on. It rises 7 to 12 dB from 63 to 250 Hz, 8 dB at 500 to 630 Hz and up to 8 dB at 1,250 to 2,000 Hz, 82/10/5/2, strongest at 70, 328 and 727 Hz, and is gone after 0.5 s. No crackle on top
- **Reference:** measured, [behind the shield in Robocraft](https://www.youtube.com/watch?v=UE1vkCr-D0k), 0:03: whoever posted it writes that the shield puts a filter and a flanger on everything you hear. Shots start with 85/14/0/0 under the shield, and with 64/16/15/5 after it is gone at 7.7 s. So a shield sounds muffled from inside
- **Idea:** Compare a deflected kinetic knock spreading into a thin electric ripple with a modulated field briefly buckling and recovering over 0.9 s.
- **Prompt:** **E** A shield catches a round and holds. A cushioned 70 Hz impact briefly excites 328 and 727 Hz shell modes and subsides in half a second without sparks. **F** Hear the same shield from inside. Let a submerged blow pull the membrane inward, then sweep a muffled, delayed reflection across it.
- **Ours:** **E** 91/7/2/0 overall (83/13/4/0 at onset), 0.39 s. **F** 82/18/0/0 overall (85/14/0/0 at onset), 0.33 s.

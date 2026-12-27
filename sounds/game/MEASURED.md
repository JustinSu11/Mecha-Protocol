# References in numbers

Claude measured these clips on 2026-12-25 and 26 in a browser, for [the critic](CRITIC.md), who can't hear them. Nothing was saved and nobody listened. The clips are suggestions: a sound may be built on another one, as long as it is measured too. Where Justin named a game, the clip comes from it if we found the moment.

- **Second:** where the sound starts in the video, give or take 0.1 s.
- **20 dB down:** how long it takes until it is that much quieter than its loudest moment, in seconds.
- **Whole:** the share of the energy in % at 30 to 200, 200 to 800, 800 to 3,150 and 3,150 to 16,000 Hz, from the start until it is 20 dB down. This is what the critic compares.
- **Treble:** how far everything above 6 kHz is below the whole sound, in dB.
- **Pitches:** the four strongest, in Hz, from low to high.
- **Early, middle, late:** the same shares for each third of that time. They show where it goes, not a limit.

[measure.js](measure.js) gives the same numbers for your own file in its last line.

| Sound | Clip | Second | 20 dB down | Whole | Treble | Pitches | Early, middle, late | Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `Hit` | [a shell hits the player's tank in War Thunder, with sparks](https://www.youtube.com/watch?v=vCAdnpFpDF8&t=11s) | 11.9 | 1.2, then the next hit | 53/15/23/9 | -14 | 70, 422, 797, 1758 | 40/19/38/3, 58/13/15/14, 52/14/33/2 |  |
| `HeavyHit` | [a shell hits the player's tank in War Thunder](https://www.youtube.com/watch?v=vCAdnpFpDF8&t=10s) | 10.0 | 1.8 | 33/36/28/3 | -20 | 94, 375, 773, 1430 | 24/48/25/4, 70/15/15/1, 35/18/46/1 | the next hit comes after 1.8 s |
| `HitMark` | [the hit marker of Overwatch](https://www.youtube.com/watch?v=-KkysSuEZSQ&t=0s) | 0.1 | 0.3 | 53/15/19/12 | -13 | 94, 211, 469, 1172 | 7/19/51/23, 42/17/27/14, 62/14/13/11 | only if Robocraft's thud is too hard to follow |
| `Kill` | [the kill sound of Titanfall 2](https://www.youtube.com/watch?v=BPlXiPgiQKw&t=0s) | 0.1 | 1.6 | 58/24/15/4 | -18 | 70, 258, 422, 609 | 62/21/15/3, 56/26/14/4, 55/26/14/5 | only if Robocraft's boom is too hard to follow |
| `Ram` | [metal in a car crash](https://www.youtube.com/watch?v=JbbpI4nh8kE&t=0s) | 0.7 | 0.5 | 57/15/16/12 | -13 | 47, 164, 234, 609 | 60/15/13/12, 49/16/22/13, 48/13/24/14 | `Ram-g` is made. Justin wants it as quiet as Robocraft's, so we turn it down |
| `PartBreak` | [a robot blows up in Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM&t=110s) | 110.7 | 0.8 | 64/18/13/5 | -19 | 47, 188, 305, 633 | 63/18/14/5, 72/16/9/3, 53/25/16/6 | the fight is in it |
| `ShieldHit` | [a shield that holds in Robocraft](https://www.youtube.com/watch?v=RZ9NkjsIDwM&t=116s) | 116.8 | 0.5 | 82/10/5/2 | not measured | 70, 328, 727 | not measured | without the fight around it. From 0.35 to 0.9 s passes, and its treble isn't compared |
| `MissileLock` | [the held tone of the Javelin, Modern Warfare 2](https://www.youtube.com/watch?v=Y-n6rx612hA&t=2s) | 2.1 | 0.9 | 0/0/95/5 | -23 | 2320, 2789, 3023, 3234 | 0/0/96/4, 0/0/95/5, 0/0/94/6 | an octave lower for Justin. Three beeps 0.6 s apart come before it, 11 dB quieter. Ours has 1.5 s for all of it, so the pauses may be cut shorter |
| `LowPower` | [low health in Halo](https://www.youtube.com/watch?v=Dluhm2g5OOU&t=0s) | 0.1 | 0.6 | 0/82/17/0 | -48 | 234, 703, 1172, 1664 | 0/83/17/0, 0/82/18/0, 0/83/17/0 | the same beep every 0.19 s, so three or four quick beeps in our 0.6 s pass. Its treble isn't compared: a beep needs none, and highs hurt his ears. It is a buzz of four pitches at once, so at least 10% has to be above 800 Hz. One pure tone fails |
| `Jammed` | [sparks of a welder](https://www.youtube.com/watch?v=xdr2IPoPMnQ&t=0s) | 0.8 | 0.3 | 0/4/21/74 | -3 | 2039, 2742, 7406, 8461 | 0/4/22/74, 1/13/27/59, 1/3/18/79 | the rhythm only, it is far too bright |
| `Spotted` | [a ping in Apex Legends](https://www.youtube.com/watch?v=zURXbRwLrhw&t=0s) | 0.1 | 0.5 | 27/14/34/25 | -8 | 47, 141, 398, 1102 | 51/19/10/20, 4/9/47/41, 26/15/46/13 | less above 3 kHz for Justin. He asked for a ping, so the low knock under it may be missing: then compare only the shares above 200 Hz. From 0.3 s passes |
| `Blink` | [Yoru's teleport in Valorant](https://www.youtube.com/watch?v=QG1l7J7eBZY&t=4s) | 4.1 | 0.9 | 57/17/17/9 | -16 | 70, 234, 305, 469 | 36/31/26/7, 74/8/10/8, 70/6/10/14 | it sinks in three steps. All three count together, from the first start to 20 dB below the loudest after the last |
| `Emp` | [Thatcher's EMP grenade in Siege](https://www.youtube.com/watch?v=kA0-nQAx4mM&t=2s) | 2.2 | 2.5 | 42/8/25/25 | -9 | 117, 234, 1102, 1781 | 18/8/38/37, 84/8/3/5, 85/6/3/5 | less above 3 kHz for Justin. The wave in the game is fully open after 0.5 s, so ours is loudest by then. The hum comes up over about 0.1 s and doesn't jump in |
| `MortarBurst` | [a mortar shell lands](https://www.youtube.com/watch?v=0Q8zA4Ja2qg&t=3s) | 3.2 | 0.5 | 28/39/33/1 | -31 | 70, 141, 492, 680 | 26/40/34/1, 68/14/18/0, 87/6/6/0 | ours rumbles on for 3 to 4 s |
| `Scattergun` | [the M90 shotgun of Halo Infinite](https://www.youtube.com/watch?v=BtxlwAq11KA&t=3s) | 3.9 | 0.85 | 42/32/18/8 | -15 | 47, 305, 398, 586 | 37/33/19/10, 56/26/14/4, 28/50/21/1 | six shots in the clip, all alike. From 0.45 s passes: the guns he picked take 0.2 to 0.9 s |
| `Flak` | [a flak cannon](https://www.youtube.com/watch?v=CPFPapvGQq0&t=3s) | 3.4 | 0.4 | 56/41/4/0 | -33 | 70, 141, 234, 328 | 43/51/5/0, 75/24/1/0, 88/11/1/0 | 14 shots in the clip |
| `Seeker` | [the Needler of Halo 3](https://www.youtube.com/watch?v=DDlBj3Y33UU&t=8s) | 8.7 | 0.3 | 7/50/42/1 | -38 | 281, 633, 750, 820 | 12/70/17/1, 5/34/61/0, 7/55/37/1 | one needle in a row of them |
| `Drone` | [a light machine gun](https://www.youtube.com/watch?v=RjNT6biuqNk&t=0s) | 0.9 | 0.3 | 61/18/13/7 | -15 | 47, 305, 422, 563 | 66/16/12/6, 59/19/14/8, 59/21/14/7 | a burst, 0.1 s for each shot |
| `Blade` | [the chainsword of Space Marine 2](https://www.youtube.com/watch?v=ynb9jz7R7g0&t=1s) | 1.8 | 0.9 | 96/2/1/1 | -24 | 47, 352, 633, 703 | 95/2/2/2, 96/2/2/1, 98/1/1/0 | give it more between 350 Hz and 3 kHz, for phones |
| `Blade` | [Ronin's sword in Titanfall 2](https://www.youtube.com/watch?v=iNtdZrjeISk&t=4s) | 4.1 | 0.9 | 83/14/3/1 | -25 | 47, 117, 258, 773 | 69/26/3/1, 88/8/3/0, 92/5/2/1 |  |
| `RepairBeam` | [the medigun beam of Team Fortress 2](https://www.youtube.com/watch?v=bByYTPE66Lg&t=3s) | 3.0 | a loop | 97/2/0/0 | -36 | 47, 211, 281, 352 | 98/2/0/0, 96/3/1/0, 89/4/3/4 | his words ask for a hum with overtones up to 1 kHz |
| `Wheels` | [a 7-ton that drives](https://www.youtube.com/watch?v=BE3N1b3z2mo&t=500s) | 500 | a loop | 85/12/4/0 | -33 | 70, 141, 352, 469 | 77/18/5/0, 86/10/3/0, 91/7/2/0 |  |
| `Skate` | [boosters in Armored Core: Last Raven](https://www.youtube.com/watch?v=Tlmswau6--I&t=1s) | 1.6 | a loop | 25/38/11/26 | -10 | 47, 211, 398, 4266 | 26/37/11/27, 25/38/11/26, 25/38/11/26 | less above 3 kHz for Justin |
| `CloakOn` | [the Spy's watch in Team Fortress 2, he vanishes](https://www.youtube.com/watch?v=e-KckG7pONI&t=2s) | 2.7 | 1.5 | 54/26/16/5 | -21 | 117, 375, 492, 609 | 52/23/19/7, 51/25/18/6, 60/31/8/1 | ours has 0.6 s |
| `CloakOff` | [the same watch, he is back](https://www.youtube.com/watch?v=e-KckG7pONI&t=5s) | 5.4 | 1.5 | 53/25/16/6 | -21 | 117, 656, 773, 867 | 56/21/16/6, 48/26/19/7, 59/29/10/2 | ours has 0.6 s |
| `DoorShut` | [a large metal door slides shut](https://www.youtube.com/watch?v=o5lCB4aG97Q&t=0s) | 0.1 | 2.0 | 96/4/0/0 | -42 | 47, 281, 398, 633 | 94/6/0/0, 95/4/1/0, 98/2/0/0 | give it more between 350 Hz and 3 kHz, for phones |
| `Win` | [Victory Royale in Fortnite](https://www.youtube.com/watch?v=Y5H4Das52wk&t=0s) | 0.1 | 3.4 | 87/5/3/5 | -15 | 47, 305, 445, 586 | 85/5/4/6, 90/5/2/4, 94/2/1/3 |  |
| `Lose` | [Defeat in Overwatch](https://www.youtube.com/watch?v=cB28Rl-W-eU&t=0s) | 0.1 | 1.6 | 65/26/5/4 | -18 | 47, 234, 445, 633 | 57/25/5/12, 32/56/7/5, 74/19/4/2 | the loudest hit comes after 1 s |
| `LevelUp` | [a level up in Overwatch](https://www.youtube.com/watch?v=X_ovPyKbWYY&t=0s) | 0.1 | 3.3 | 43/19/22/16 | -12 | 47, 188, 305, 1570 | 42/18/25/15, 44/16/21/19, 45/30/17/8 | three hits, at 0.1, 1.6 and 3.5 s |
| `Alert` | [a whoosh for a screen](https://www.youtube.com/watch?v=OuIlkocPN_A&t=5s) | 5.4 | 0.5 | 6/78/16/0 | -29 | 141, 281, 398, 703 | 1/97/2/1, 13/77/9/0, 4/65/30/0 |  |
| `CrateRattle` | [Clash Royale, a tap on the golden chest](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=7s) | 7.0 | 0.7 | 15/30/43/12 | -12 | 141, 1594, 1641, 1688 | 0/0/98/2, 20/43/20/17, 34/25/27/15 | the taps on the other chests start at 0.2, 3.6, 11.2, 15.1 and 20.1 s |
| `CrateOpen1` | [Clash Royale, the wooden chest opens](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=1s) | 1.5 | 1.0 | 13/41/43/3 | -19 | 188, 422, 516, 1406 | 0/29/70/1, 25/49/24/3, 9/49/26/15 |  |
| `CrateOpen2` | [the golden chest opens](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=8s) | 8.9 | 1.6 | 9/26/41/24 | -9 | 141, 516, 1570, 8156 | 8/35/47/10, 17/18/31/35, 1/2/22/75 | less above 3 kHz for Justin |
| `CrateOpen3` | [the epic and legendary chests open](https://www.youtube.com/watch?v=kt5d-lw2IJA&t=22s) | 22.2 | 2.0 | 31/22/15/32 | -7 | 94, 211, 5273, 8367 | 38/27/18/18, 29/19/13/40, 2/8/10/80 | less above 3 kHz for Justin |
| `CrateOpen4` | [Clash Royale, a legendary card](https://www.youtube.com/watch?v=37nHCjyGhUY&t=0s) | 0.1 | 5.0 | 19/55/20/6 | -15 | 141, 305, 398, 586 | 3/76/12/10, 30/48/19/3, 20/42/32/6 |  |
| `Fuse` | [the trade-up stamp in CS:GO](https://www.youtube.com/watch?v=B05XIJ57O9U&t=5s) | 5.8 | 2.0 | 94/3/1/1 | -20 | 70, 398, 469, 9141 | 91/5/1/2, 99/1/0/0, 100/0/0/0 |  |
| `Reward` | [a legendary loot box in Overwatch 2](https://www.youtube.com/watch?v=YRjiqBcclL0&t=14s) | 14.5 | 3.0 | 75/9/9/7 | -15 | 47, 211, 328, 492 | 86/3/4/6, 78/8/7/8, 56/20/19/6 |  |
| `UiHover` | [the side menu of CS:GO slides out under the pointer](https://www.youtube.com/watch?v=gzqEDOwoxQA&t=12s) | 12.8 | 0.16 | 4/2/4/90 | -1 | 7102, 8836, 9258, 12258 | 2/1/4/94, 46/22/8/25, 53/37/7/3 | a breath of air, no tick. Up to half above 3 kHz is fine here, and up to 45% between 800 Hz and 3 kHz. Ours has 0.06 s |
| `UiPress` | [a click on the arrow of a CS:GO menu, the strip of items moves on](https://www.youtube.com/watch?v=gzqEDOwoxQA&t=10s) | 10.8 | 0.26 | 6/5/2/88 | -1 | 9914, 9961, 10008, 10219 | 3/3/1/92, 9/11/3/77, 7/5/1/87 | the click before it, at 8.7 s, has 6/15/2/77. Up to half above 3 kHz is fine here. Ours has 0.15 s |
| `Countdown` | [the timer of CS:GO while a match waits for its players](https://www.youtube.com/watch?v=y8Czfreo90w&t=3s) | 3.2 | 0.45 | 0/0/99/1 | -23 | 2016, 2391, 4031, 8039 | 0/0/99/1, 0/0/100/0, 0/0/100/0 | the same tick every second, 20 times. It is one computed beep, so don't match its shares or its pitch: more than half between 400 and 1,500 Hz, at least two tones, 20 dB down after 0.1 to 0.3 s |
| `Place` | [the latch of a glove box shuts](https://freesound.org/people/j_soundeffects/sounds/635997/) | 0.05 | 0.05 | 1/43/17/40 | -9 | 398, 492, 609, 727 | 1/31/15/53, 0/45/18/37, 3/76/13/7 | less above 3 kHz for Justin |
| `Remove` | [the same latch opens](https://freesound.org/people/j_soundeffects/sounds/635996/) | 0.05 | 0.27 | 3/60/18/19 | -12 | 258, 375, 469, 633 | 2/42/19/37, 23/55/20/2, 4/71/18/7 | two clicks 0.21 s apart. Less above 3 kHz for Justin |
| `Turn` | [only the second click of that latch](https://freesound.org/people/j_soundeffects/sounds/635996/) | 0.26 | 0.06 | 4/71/18/7 | -18 | 258, 375, 469, 633 | 3/68/19/9, 3/75/17/4, 11/82/6/0 | |
| `PlugIn` | [a power-up that charges](https://freesound.org/people/zenosounds/sounds/878449/) | 0.0 | 1.2 | 0/23/51/26 | -12 | 281, 656, 984, 1313 | 0/47/51/2, 0/2/85/13, 0/0/3/96 | it climbs all the way. Less above 3 kHz for Justin |
| `Unplug` | [power goes down](https://freesound.org/people/noirenex/sounds/159399/) | 0.0 | 1.8 | 29/71/0/0 | -41 | 188, 258, 328, 469 | 1/99/0/0, 48/52/0/0, 83/17/0/0 | it sinks all the way. Ours has 1.2 s |
| `FightStart` | [a heavy door unlocks](https://pixabay.com/sound-effects/film-special-effects-heavy-door-unlocking-515258/) | 0.15 | 0.8 | 91/6/3/0 | -28 | 47, 305, 492, 586 | 90/6/4/0, 89/6/4/1, 94/5/1/0 | two clacks, the loudest moments are at 0.3 and 0.7 s |
| `Arena` | [Robocraft's music on Mars](https://www.youtube.com/watch?v=JIR4yolAHxg&t=30s) | 30 | a loop | 81/16/2/1 | -22 | 47, 211, 281, 352 | 81/16/2/1, 81/16/2/1, 81/15/2/1 | slow and electronic, no melody |
| `Reveal` | [a bow lights up in a Genshin wish](https://www.youtube.com/watch?v=GcOSf9favac&t=5s) | 5.7 | 1.4 | 21/12/25/43 | -11 | 70, 3797, 4055, 4289 | 15/16/36/33, 39/9/15/38, 2/5/11/81 | its dark shape comes at 4.6 s with 48/19/15/19. Ours stays on D5 and has less above 3 kHz |

**Robocraft's own hit and kill** have no row, because they only show as a small rise in a loud fight. Their numbers are in the `measured` lines of [REFERENCES.md](REFERENCES.md), and the critic compares with those.

## Where the clip isn't the game Justin named

- **`Countdown`:** he named Fortnite, but music covers the tick in every clip we found. [A tick for Fortnite's own editor](https://uefngenerator.space/sounds/sound/countdown-tick) is measured too: 0.2 s, one beep at 1,000 Hz.
- **`Place`, `Remove` and `Turn`:** he said "However robocraft does it", but its build videos have music or a voice over them. The latch gives all three one family.
- **`PlugIn` and `Unplug`:** the scene from Ready Player One is full of music.
- **`HeavyHit`** had a big metal clang here, though he named War Thunder and World of Tanks. That was our mistake, and he sent `HeavyHit-g` back. The row is a hit from War Thunder now.

**`Arena`** comes with music, because he wants it "However robocraft does it", and Robocraft had music in its matches. By listening he also decides whether matches get music at all.

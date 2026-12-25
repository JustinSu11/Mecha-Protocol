# Every sound the game needs

Danny's agent makes them all, since 2026-12-24. The request is in [docs/HANDOFF.md](../../docs/HANDOFF.md). This page says what each sound is for, not how it should sound. That is up to whoever makes it.

**Don't use our old sounds.** Everything else in `sounds/`, the uploaded files in `src/shared/SoundFiles.luau` and the descriptions of sounds in the design doc belong to them. Justin on 2026-12-24: "its like training on bad data".

**One reference, the generator, a critic.** Since 2026-12-25 every new sound is built on one measured reference in [REFERENCES.md](REFERENCES.md), made with Codex's sound generator and passed by [a critic](CRITIC.md) that turns down anything built from code.

## The files

- **Name:** the name below, then the version, then the take if there are several: `Railgun-a.ogg`, `Hit-b-3.ogg`. They go into this folder.
- **Format:** `.ogg` with 48 kHz. Mono for everything with a place in the world: weapons, hits and blasts, movement, `Creak`, `PlugIn`, `Unplug`, `SquadUp` and the sets. The rest may be stereo.
- **It starts at once.** No silence before the sound, because it has to land on the picture.
- **Length:** at most what the table says, and it dies away before the end. A loop is about that long, and nobody can hear where it starts again.
- **Loudness:** make each file as loud as it goes without clipping. The code sets how loud they are next to each other.
- **Takes** are the same sound recorded again. They take turns, so a fast gun doesn't sound like a machine that repeats one file.
- **No music and no voices.** Nobody has decided on any.

## Bullets or energy

Justin on 2026-12-24: "Some of our weapons are actual bullets, where some of our weapons are energy and plasma. Their names should be pretty obvious as to which is which and their weapon sounds should sound like that too." Later that day: "When I said names I meant the part name like cannon vs railgun". So the kind of weapon decides, never the name of a single gun: a Thunderhead is a machine gun and sounds like one.

- **Bullets, shells and rockets:** `Cannon`, `MachineGun`, `Scattergun`, `Flak`, `Launcher`, `Mortar`, `Missile`, `Seeker` and `Drone`, with their hits and blasts.
- **Energy:** `Railgun`, `RailgunHit` and `RepairBeam`.
- **Plasma:** none of our weapons is called that.

## Weapons

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `Cannon` | A cannon fires, every 2.5 seconds | 2.5 s | 1 |
| `CannonHit` | Its shell lands on armor or on other steel. New: until it exists, `HeavyHit` plays | 3 s | 1 |
| `CannonGround` | Its shell lands on the ground. New | 3 s | 1 |
| `Railgun` | A railgun fires, every 6 seconds | 2.5 s | 1 |
| `MachineGun` | One shot. Each gun fires every 0.15 seconds, and many guns fire at once | 0.4 s | 4 |
| `Scattergun` | Eight pellets at once, every 1.2 seconds, at close range | 1 s | 1 |
| `Flak` | A gun against flyers fires, every 0.6 seconds | 0.7 s | 1 |
| `Launcher` | A splash launcher fires a shell, every 2 seconds | 1 s | 1 |
| `Mortar` | A mortar fires a shell high up, every 5 seconds | 1.2 s | 1 |
| `MissileLock` | A missile launcher locks on, before each missile | exactly 1.5 s | 1 |
| `Missile` | The missile leaves | 1.7 s | 1 |
| `Seeker` | A small dart that steers, 5 a second from each launcher | 0.3 s | 3 |
| `Drone` | The small gun of a drone, 5 shots a second | 0.3 s | 3 |
| `RepairBeam` | A beam that heals a squadmate, while the trigger is held | 3 s, loop | 1 |
| `Punch` | A giant arm winds up and swings | 0.6 s | 1 |
| `Blade` | A blade cuts into armor | 0.7 s | 1 |

## Hits and blasts

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `Hit` | A bullet lands on armor, up to 12 a second. Harder hits play louder | 0.9 s | 3 |
| `RailgunHit` | A railgun's shot lands on armor. New: until it exists, `Hit` plays | 1.5 s | 1 |
| `HeavyHit` | A missile or a fist lands on armor | 1 s | 1 |
| `Ram` | Two mechs crash into each other | 1.6 s | 1 |
| `Burst` | A launcher's shell goes off | 1.2 s | 1 |
| `MortarFall` | A mortar shell comes down on the player. It lands 2 seconds after this starts | 1.9 s | 1 |
| `MortarBurst` | The mortar shell lands | 2.4 s | 1 |
| `FlakBurst` | A flak shell goes off in the air next to a flyer | 1.1 s | 1 |
| `ShieldHit` | A shot hits an energy shield | 0.6 s | 1 |
| `ShieldBreak` | The shield breaks | 1.4 s | 1 |
| `ShieldUp` | The shield comes back | 1.3 s | 1 |
| `DomeHit` | A shot hits the force field around the arena | 1.2 s | 1 |
| `PartBreak` | A part breaks off a mech | 1.6 s | 1 |
| `Explode` | A mech explodes. The biggest moment of a fight | 5 s | 1 |
| `Blink` | A mech jumps 150 studs in an instant | 1 s | 1 |
| `Emp` | An EMP goes off and switches the weapons around it off | 2 s | 1 |
| `Jammed` | An electric arc on a mech with jammed weapons, every 0.4 seconds | 0.35 s | 2 |
| `Repair` | A kill repairs the player's mech at once, and lost parts snap back on. Rises to the end, together with `Explode` and `Kill` | 1.2 s | 1 |

## Only the player hears these in a fight

Each one tells the player something they have to react to, so it has to stand out from guns and explosions, also on a phone's speaker.

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `HitMark` | Their shot landed, however far away. Up to 12 a second | 0.12 s | 1 |
| `Kill` | They destroyed a mech | 1.2 s | 1 |
| `LowPower` | Their mech is close to exploding, about once a second | 0.6 s | 1 |
| `Scrap` | They pick up Scrap | 0.7 s | 1 |
| `Spotted` | Someone in their squad spotted an enemy, which gets a red tag. New: silent until it exists | 0.5 s | 1 |
| `HitSelf` | Their own mech is hit, on top of the hit itself. Up to 6 a second. New | 0.3 s | 3 |
| `PartLost` | A part breaks off their own mech, on top of `PartBreak`. New | 1 s | 1 |
| `EnergyEmpty` | They hold the trigger and have no weapon energy left. A dry click, at most twice a second. New | 0.3 s | 1 |
| `BoostEmpty` | The thrusters' fuel runs out. Quiet. New | 0.4 s | 1 |
| `AbilityReady` | Their EMP or blink is ready again. New | 0.5 s | 1 |
| `Wrecked` | Their own mech is gone | 2.2 s | 1 |

## Movement

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `Step` | A foot of a mech lands, one or two a second. A mech is about 100 studs tall | 1 s | 3 |
| `Land` | A mech lands from a jump or a fall | 1.8 s | 1 |
| `Jump` | The legs push off | 0.8 s | 1 |
| `ThrustStart` | The thrusters light | 0.8 s | 1 |
| `Thrust` | The thrusters burn | 3 s, loop | 1 |
| `Hover` | Rotors over a mech chop the air, low and heavy. Make it for rotors: they take the place of hover pads soon (Justin, 2026-12-24) | 3 s, loop | 1 |
| `Wheels` | Wheels roll over dirt | 3 s, loop | 1 |
| `Tracks` | Tank tracks run | 3 s, loop | 1 |
| `Skate` | Legs with wheels in their feet skate, with sparks | 3 s, loop | 1 |

## The match and the arena

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `Countdown` | Each of the last ten seconds before the launch | 0.3 s | 1 |
| `DoorShut` | The hangar door shuts, and there is no way back | 2.2 s | 1 |
| `Lift` | The lift carries the mech to the arena | 4 s, loop | 1 |
| `FightStart` | The lift locks into place and the weapons go live | 2.6 s | 1 |
| `Win` | Victory | 4 s | 1 |
| `Lose` | Defeat | 3.2 s | 1 |
| `LevelUp` | The player's level goes up | 2 s | 1 |
| `Arena` | The background of the arena, a junkyard full of wrecks. Very quiet | 20 s, loop | 1 |
| `Creak` | A wreck somewhere in the arena, now and then | 3.5 s | 3 |

## The hangar and the builder

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `Hangar` | The background of the hangar. Very quiet | 20 s, loop | 1 |
| `PlugIn` | A pilot plugs into their mech | 1.6 s | 1 |
| `Unplug` | A pilot leaves it | 1.1 s | 1 |
| `Travel` | Quick travel to another place in the hangar | 0.9 s | 1 |
| `Place` | A part goes onto the mech. Heard hundreds of times | 0.35 s | 3 |
| `Remove` | A part comes off | 0.4 s | 1 |
| `Turn` | A part turns or mirrors | 0.12 s | 1 |
| `Paint` | Paint goes on | 0.6 s | 1 |

## Crates, rewards and alerts

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `CrateLand` | A crate drops onto the pad | 1.1 s | 1 |
| `CrateRattle` | It rattles before it bursts | exactly 1.25 s | 1 |
| `CrateOpen1` | It opens, best part inside of grade 1 to 3 | 1.2 s | 1 |
| `CrateOpen2` | Grade 4 to 6 | 1.7 s | 1 |
| `CrateOpen3` | Grade 7 to 9 | 2.6 s | 1 |
| `CrateOpen4` | Grade 10 to 12, with lightning up to the roof | 4 s | 1 |
| `Reveal` | Each part from the crate shows up | 0.6 s | 1 |
| `Fuse` | Ten spare parts become a better one | 2.2 s | 1 |
| `Reward` | A match reward, a contract or an achievement | 1.2 s | 1 |
| `Alert` | News for the whole server slides in | 0.6 s | 1 |
| `AlertRare` | Someone got a part of grade 11 or 12 | 1.6 s | 1 |
| `Invite` | Someone invites the player to a squad or a clan | 0.9 s | 1 |
| `Announce` | The loudspeaker, before an announcement | 1.3 s | 1 |
| `Emote` | A pilot does an emote | 0.4 s | 1 |
| `SquadUp` | A pilot raises an arm to look for a squad. It repeats | 1.2 s | 1 |
| `Dance` | The beat under the dances | 4 to 5 s, loop | 1 |

## Screens

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `UiHover` | The pointer reaches a button. By far the quietest in the game | 0.05 s | 1 |
| `UiPress` | Any button or tab | 0.22 s | 1 |
| `UiOpen` | A window opens | 0.48 s | 1 |
| `UiClose` | It closes | 0.42 s | 1 |
| `UiSuccess` | The server confirmed a purchase, a save or an invite | 0.75 s | 1 |
| `UiFailure` | The server refused, or a warning shows | 0.42 s | 1 |

## The sets of grades 10 to 12

Weapons of these sets have a second sound on top of the normal one when they fire and when they hit. Players should know the set with their eyes closed. What each set looks like is in [the sets](../../docs/references/effects/sets.md). `...Fire` is up to 1 second long and `...Hit` up to 1.3 seconds, one take each.

| Set | Grade | Names |
| --- | --- | --- |
| Ice Age | 10 | `IceAgeFire`, `IceAgeHit` |
| Meteor | 10 | `MeteorFire`, `MeteorHit` |
| Fossil | 10 | `FossilFire`, `FossilHit` |
| Ashfall | 10 | `AshfallFire`, `AshfallHit` |
| Reaper | 10 | `ReaperFire`, `ReaperHit` |
| Heaven's Gate | 11 | `HeavensGateFire`, `HeavensGateHit` |
| Seraph | 11 | `SeraphFire`, `SeraphHit` |
| Sunrise | 11 | `SunriseFire`, `SunriseHit` |
| Final Judgment | 11 | `FinalJudgmentFire`, `FinalJudgmentHit` |
| Pilgrim | 11 | `PilgrimFire`, `PilgrimHit` |
| Event Horizon | 12 | `EventHorizonFire`, `EventHorizonHit` |
| Nightmare | 12 | `NightmareFire`, `NightmareHit` |
| World's End | 12 | `WorldsEndFire`, `WorldsEndHit` |
| Zero Hour | 12 | `ZeroHourFire`, `ZeroHourHit` |
| Forbidden Knowledge | 12 | `ForbiddenKnowledgeFire`, `ForbiddenKnowledgeHit` |

Three parts of grade 12 have a moment of their own:

| Name | When it plays | Length | Takes |
| --- | --- | --- | --- |
| `DragonEmp` | The dragon EMP Dragonstorm goes off, on top of `Emp` | 2.6 s | 1 |
| `WolfBlink` | The ice wolf blink Absolute Zero, on top of `Blink` | 1.1 s | 1 |
| `MirrorBreak` | The mirror shield breaks, instead of `ShieldBreak` | 1.9 s | 1 |

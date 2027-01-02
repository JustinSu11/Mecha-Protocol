# The direction

## The direction

**"Should feel like a spiritual successor to robocraft on roblox"** (Justin, 2026-12-18). This applies to the whole game: building, driving, fighting, breaking apart and coming back with a better build.

How Claude reads it:

- When this doc doesn't say how something should feel, find out how Robocraft did it and start from there.
- What Justin or Danny decided here wins over Robocraft. Squads of one to three, the junkyard story, giant mechs with the weight of Pacific Rim and crates are ours, even where Robocraft did it differently.
- Only the feel carries over. Models, maps, sounds, effects, interface, names and text are our own. Never copy Robocraft's.

## At a glance

Core loop: build a mech, fight a match, earn parts, improve the build, repeat.

Each match pays out XP, parts, and Scrap, which open up new builds for the next match. Levels, achievements, boxes, and the store feed the same builder.

## Story

Players are prisoners. They have been dumped in a junkyard full of scrapped robots, and the only way to survive is to build mechs from the wreckage and fight the other prisoners.

Death is not a way out. When a pilot dies, the yard clones them, and the new copy is sent back to build and fight again. They live, fight and die for as long as their sentence lasts.

The game tells this through the place, the parts and short lines of text. There are no cutscenes to sit through before playing.

The table ties each system to the story. These are first ideas to change freely.

| In the game    | In the story                                                                                                    |
| -------------- | --------------------------------------------------------------------------------------------------------------- |
| Starter kit    | The few working pieces a new prisoner is handed                                                                 |
| Scrap          | What the yard runs on. Prisoners trade it for parts                                                             |
| Match          | A fight announced on every prisoner's screen                                                                    |
| Squads         | Prisoners who agreed to watch each other's backs                                                                |
| Hangar ring    | The prison block around the yard, where prisoners live and build                                                |
| The start | The point of no return. The screen goes to the loading picture, and the prisoners come up on lifts, shuffled, into the fight |
| Piloting | A prisoner is wired into a rig, and the mech copies their movements |
| Losing a fight | The mech's death travels back through the rig and kills the pilot |
| Coming back | A fresh clone of the pilot wakes up in the hangar. Their saved build is untouched and ready to use at full health |
| Account level  | Standing in the yard. Higher standing gets better salvage                                                       |
| Loot boxes     | Sealed salvage crates                                                                                           |
| Paint          | How prisoners make a mech their own and get recognized                                                          |

**The prison is a show.** Justin said on 2026-12-24: "think of it as some twisted dystopian world where this prison is just a game to people. The arena works like the hunger games how theres a different arena, its just built after every match". So an audience watches every fight from the stands around the arena (Claude's reading).

**Still open:** who runs the show, what the prisoners did, whether anyone ever gets out, and what the yard is called.

## Design pillars

Three rules decide every feature. If a feature breaks one, it is cut or changed.

1. **Any shape can fight.** If a build passes the validity checks, the game makes it drivable. No body template.
2. **In a fight, you lose what gets hit until something repairs it.** Damage is per part, so how you build decides how you break. In a match, only a kill or a squadmate's repair beam gives health back, see [Health and Scrap in a match](combat.md#health-and-scrap-in-a-match). Saved builds are never harmed.
3. **Money buys an edge, never a win.** Paid-only parts look exclusive and have slightly better stats, but a free player must always be able to beat a player who bought everything. See [Paid-only parts](store.md#paid-only-parts).

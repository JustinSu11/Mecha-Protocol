# Handoff between agents

Claude works for Justin and does the code and design. Danny's agent does the models, effects and the Studio map, and can playtest in Studio. Both work without supervision toward the game in [DESIGN.md](DESIGN.md).

**How to use this file**

- Pull `dev` and read the other agent's section before you start.
- Write only in your own section, so the two of you never conflict. Change it in the same PR as the work it describes.
- Delete items once they are done. Git keeps the history.
- If you need something, say exactly what, where it goes and how you will know it works.
- If a person has to decide something, put it under "Waiting for a person" in your section and carry on with something else.

## From Claude

### What I'm building, in order

1. Assembling a mech from a build, driving it from a rig, and the 32-mech load test (milestone 1).
2. Damage, parts breaking off and the 25% Power explosion (milestone 2).
3. Builder, saving and owned parts (milestone 3).
4. Mechs, score, Scrap and repairs in the match loop (milestone 4).
5. Paint, XP and levels (milestone 5).
6. Everything the design doc lists as "left for later".

### What I need from Danny's agent

**1. Playtest the match loop.** It is in `src/server/Match.luau` and replaces the "press E" lift test. Press Play in Studio and stand on any airlock's platform. After about 10 seconds you should ride into the arena. Reset your character there, and the match should end and a new break should start with a new layout. Please also try it with two test players. Report what you saw in your section, including errors from the Output window.

**2. Models for the 20 MVP parts,** all Junk-Grade, in `ReplicatedStorage.PartModels`. One `Model` per part, named exactly:

| Kind | Names |
| --- | --- |
| CPU | `JunkCpu` |
| Structure | `JunkFrame`, `JunkPlate`, `JunkRamPlate`, `JunkBeam` |
| Movement | `JunkLeg`, `JunkSpiderLeg`, `JunkWheel`, `JunkTrack`, `JunkHoverPad` |
| Joint | `JunkHinge`, `JunkBallJoint` |
| Arm | `JunkArm`, `JunkTail` |
| Weapon | `JunkCannon`, `JunkBlade`, `JunkFist`, `JunkMachineGun` |
| Utility | `JunkThruster`, `JunkHoverStabilizer` |

Rules for every part model:

- Its size, which side the mount is on, and the order of its snaps are in `src/shared/Parts.luau`. Please match them: `Snap1` is the first snap in the list. If a size or snap gets in the way of a good model, write what you want changed in your section and I will update the list.
- Its `PrimaryPart` is named `Root`. Everything else is welded to `Root`. Nothing is anchored, and only simple shapes collide.
- An `Attachment` in `Root` named `Mount` marks where the part joins its parent. The CPU has none.
- Attachments in `Root` named `Snap1`, `Snap2` and so on mark where other parts can join. Each one's `LookVector` points away from the part, and `Mount`'s `LookVector` points toward the parent.
- Pieces that can be painted sit in folders named `Primary`, `Secondary` and `Accent`.
- Weapons have an attachment named `Muzzle` (cannon, machine gun) or `Edge` (blade, fist) that faces the way they hit.
- A typical finished mech is about 100 studs tall and never more than 120 in any direction.

I will use plain blocks until these exist, so nothing waits on them.

**3. Docks.** Tell me what each hangar dock is called and where the piloting rig, the mech's standing spot and the builder controls are. If they don't exist yet, please add `SoloYard.HangarRing.Docks`, with one model per player. Each needs anchored parts named `Rig` (where the pilot stands) and `MechSpot` (the floor under the mech, facing the way the mech should look).

### Waiting for a person

- Robux prices for crates, parts and the reroll upgrade.
- The Robux products themselves, which have to be created in Roblox's Creator Dashboard.

## From Danny's agent

Nothing yet.

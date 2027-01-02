# The six crates

Justin asked on 2026-12-21 for better crate models than the ones before, made by Claude from each crate's **name and odds** and not
from the older models, and that they **look like crates**. He approved these six the same day. They replace both Danny's agent's
Split Seal cases ([picture](six-cases.png)) and Claude's first set ([sheet](crates-sheet.jpg)). The rules are under
[Crates](../design/crates.md#crates).

Every one is a crate first: a box on feet, armor on its corners, latches, and a lid on a hinge at the back. Its idea is built into
that box. The ideas and the names of the pieces are Claude's.

- [Rustbox, Lockbox and Warden](crates-new-1.jpg), and [Doomsday, Contraband and Kingpin](crates-new-2.jpg): each taken apart with
  its pieces named, from four sides, as wireframe, as an outline and at 40 pixels.
- [Closed and open](crates-new-open.jpg), in one camera. Single renders are in [crates/](crates/).

## Spec

Sizes are the outside limits in studs, wide × high × deep. The build stops with `CASE FAIL` when a crate leaves them or doesn't
stand on its block's bottom. The front faces game −Z. Colors are Primary, Secondary, Accent, Glow, Hardware and Detail.

| Crate | Odds it shows | Idea and pieces | Size | Colors | Lid turns |
| --- | --- | --- | --- | --- | --- |
| Rustbox | 40% Junk, never above Military | A crate welded from a wrecked car. Its nose is the front, with a grille, one working headlight and a bent bumper. The hood is the lid, with the spare tire on it. | 12.8 × 10.3 × 9.6 | `#9a4f2b` `#5d8a86` `#e0a63a` `#ffc46b` `#2a2623` `#9c958a` | 72° |
| Lockbox | Mostly Street and Riot | One job: staying shut. Pressed steel plates, two straps all the way around, and a huge padlock with a lit keyhole. | 13.4 × 10.2 × 11.3 | `#2fa07a` `#33454f` `#ffd84f` `#c9ffe6` `#1b262c` `#aab6ba` | 72° |
| Warden | Mostly Riot and Military | A strongbox built like the yard's jailer. The lid is a banded helm with a lit visor, the front is a barred cell, and the keys hang on the side. | 12.7 × 10.4 × 11.3 | `#76843f` `#3b474a` `#dcc079` `#ff9a2b` `#1f2726` `#a7b0a6` | 66° |
| Doomsday | Military up to 0.05% Forbidden | A bomb crate with a rocket strapped to each side. The hours of the clock on its front are the 12 grades: 5 to 12, the ones it can hold, are lit, and it is minutes to 12. A siren sits on the lid. | 14 × 10.7 × 10.1 | `#e06a24` `#343a42` `#efe2c4` `#ff3018` `#1a1d22` `#9aa1a6` | 70° |
| Contraband | 62% Colossus, up to 0.1% Forbidden | A smuggler's shipping crate. A big octagonal customs seal, cut in two with light in the cut, sits on a torn orange stripe that runs from the lid down over the drawer. A handcuff hangs from the handle, a tracker sits on the lid, and light leaks out of a false bottom. | 14.9 × 9.4 × 8.7 | `#d3dedb` `#1d6470` `#f0603c` `#6ff5ff` `#1c2a33` `#8ba3a8` | 66° |
| Kingpin | Never below Cataclysm, 4% God | The boss's own strongbox, black and oxblood with gold on every edge and claw feet. The boss's hand holds it shut, a ring on every finger, and lifts with the lid. | 12 × 10.6 × 11.3 | `#474b5c` `#7a1526` `#f0b93a` `#ff3b5c` `#17171d` `#e9dfc8` | 68° |

Every crate has a lit floor that shows when it opens. When a player opens one, all of its Glow takes the color of the best grade
inside, so before the lid moves the light already tells the grade, as it did on the older crates.

The outside references, one for the crate and one for the idea:

- **Rustbox:** [a Borderlands loot chest](https://sketchfab.com/3d-models/borderlands-lootbox-d8518b925b5e4df09518c4317c34a012), [a crushed car](https://www.alamy.com/stock-photo/cube-of-scrap-metal-car.html)
- **Lockbox:** [a weapons crate](https://polycount.com/discussion/212501/3d-model-sci-fi-weapons-crate), [a laminated padlock](https://3dmodels.org/3d-models/laminated-steel-padlock/)
- **Warden:** [a weapon container](https://sketchfab.com/3d-models/sci-fi-weapon-container-e1a26865faf84dc5a9b2211fc695fe81), [a great helm](https://sketchfab.com/3d-models/great-helm-1a9c9bdaf84d48b2899b771bcd9bde8a)
- **Doomsday:** [a case with light inside](https://sketchfab.com/3d-models/another-sci-fi-case-animated-bf8a73eb9d234df3bef64924ca3db86e), [the Doomsday Clock](https://www.turbosquid.com/3d-models/3d-model-doomsday-clock-2209932)
- **Contraband:** [a container with ribs](https://www.turbosquid.com/3d-models/3d-sci-fi-container-1334122), [a lit weapon case](https://www.cgtrader.com/free-3d-models/industrial/other/sci-fi-nuclear-weapon-case)
- **Kingpin:** [the Diamond Loot Chest](https://www.windowscentral.com/hands-borderlands-3-diamond-loot-chest-collectors-edition), [a gauntlet](https://www.artstation.com/artwork/nYJ03K)

## Build them

```
blender --background --factory-startup --python models/kit/case.py -- <out folder>
```

Add `check` at the end to only build and export. Each crate writes `crates/<ID>.glb`, with its origin at the bottom middle, and
`crates/<ID>Lid.glb`, with its origin at the hinge. The ID is the crate's in the game, such as `Warden`.
`models/kit/studio.luau` puts them into the place as `ReplicatedStorage.CrateCases`, and `src/client/CrateModels.luau` shows them
in the shop, on rewards and in the opening. A place without them shows a plain box with a lit seam.

`ReplicatedStorage.CrateModels` in the shared place holds six older crates that nothing reads. They aren't ours, so they stay.

## Counts

`lune run models <out folder>` on 2026-12-21, all ok, at most six meshes in each model:

| Crate | Body | Lid | Together |
| --- | --- | --- | --- |
| Rustbox | 7,867 | 2,946 | 10,813 |
| Lockbox | 8,242 | 1,564 | 9,806 |
| Warden | 5,488 | 2,802 | 8,290 |
| Doomsday | 10,424 | 1,675 | 12,099 |
| Contraband | 7,256 | 1,371 | 8,627 |
| Kingpin | 4,622 | 3,072 | 7,694 |

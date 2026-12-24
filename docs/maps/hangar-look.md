# How the hangar looks

Justin asked on 2026-12-24: "Hangar needs to not look like just one texture and plain it should look AAA quality". This page says how the bay of [giant-bay.md](giant-bay.md) gets that look, so that every piece added later matches. **Nothing here is in the game yet:** Justin judges one finished bay first. Everything below is Claude's choice unless it says otherwise.

![One finished bay, rendered in Blender](hangar-look.jpg)

## References

| Taken from | What for |
| --- | --- |
| [Gundam Breaker 4](https://store.steampowered.com/app/1672500), its hangar | A bright room: white armor, grey steel, orange only as an accent, skylights |
| [MechWarrior 5: Mercenaries](https://store.steampowered.com/app/784080) and [Clans](https://store.steampowered.com/app/2000890), their mech bays | Alcoves, crossed braces, cells behind the plates, machinery around the mech |
| [Star Wars: Squadrons](https://store.steampowered.com/app/1222730), its hangars | Columns of light between the wall fields, circles on the floor |
| [War Robots: Frontiers](https://store.steampowered.com/app/1491000) | Small vehicles and cargo that show how big the mech is |
| [Roblox's Beyond the Dark](https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture) | One trim sheet for nearly all of the architecture |
| [80.lv on tiling textures](https://80.lv/articles/tiling-textures-in-game-environments/) and [CGWorld on Armored Core VI](https://cgworld.jp/article/202402-cgw305-ac6b.html) | Large calm planes with detail in about a fifth of the picture |

## Rules

1. **No surface repeats side by side.** A plate shows one whole cell of the trim sheet, with its own lines, vents and lettering, and is as wide as that cell. Fields of a wall come in versions, and two neighbors never share one.
2. **Five tiers up every wall:** a dark plinth with a hazard edge, machinery, white armor, the lit windows of a control room, and large armor with the number of the bay. A column of light stands between two fields.
3. **Colors:** white armor `#c8c5bc`, graphite, and orange `#e8761e`. Orange is for what moves, warns or carries a load. White never goes above that value, so white mechs still stand out.
4. **Bright:** a view of the bay averages 115 to 140 of 255, and nothing on a wall or the roof is near black. Lighting itself belongs to the lighting scripts.
5. **Depth is modeled, dirt is not painted on.** Plates differ in thickness and have beveled edges. Wear stays on edges and in floor marks, because blotches in the middle of a plate read as stone.
6. **Soft shadows are pieces.** Roblox's ambient light throws none, so `WallShade` darkens the foot of a wall and the space under its ledges, `MarkBlob` the floor under props, and the sides of a plate are dark.
7. **Room for the biggest mech:** nothing in the lane, on the turntable, in front of the pilot's rig, or thicker than 3 studs in the way to the lift. No piece of this look is solid.

## Files

- [bay_textures.py](../../models/map/bay_textures.py) draws the four pictures: the trim sheet (its rows are in `ROWS`), the floor, the painted marks and the displays. All of them are our own.
- [bay.py](../../models/map/bay.py) models the pieces and says in `layout()` where each one goes. `python bay.py -- <folder>` writes a `.glb` for each piece and `layout.json`.
- [bay_look.luau](../../models/map/bay_look.luau) puts the pieces of a bay in front of the plain parts of `giant_bay.luau`, in Studio.

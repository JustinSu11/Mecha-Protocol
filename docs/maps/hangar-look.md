# How the hangar looks

Justin asked on 2026-12-24: "Hangar needs to not look like just one texture and plain it should look AAA quality". After the first picture he asked for more: "I want more like mech warrior 5, they have like a lift instead of a catwalk". This page says how the bay of [giant-bay.md](giant-bay.md) gets that look, so that every piece added later matches. He approved the finished bay on 2026-12-24 ("Yes, use it"), for all 32 bays. It goes into the game together with the rest of [giant-bay.md](giant-bay.md). Everything below is Claude's choice unless it says otherwise.

![One finished bay, rendered in Blender](hangar-look.jpg)

## References

| Taken from | What for |
| --- | --- |
| **[MechWarrior 5: Mercenaries](https://store.steampowered.com/app/784080), its mech bay** (fourth screenshot, and [a clip of the hangar](https://www.tiktok.com/@jester0228/video/7246160856340385067)). Justin named it, so it wins over the rest | The mech stands free on a circle on the floor. Open towers of white square posts with dark joints, yellow robot arms at its feet and from above, a platform with a railing, a dark spine with lamps and carriages under the roof, a runway with white strips |
| [An artist's page on that bay](https://www.artstation.com/artwork/bawArg) | "mostly grey and white with orange and yellow accents" |
| [Gundam Breaker 4](https://store.steampowered.com/app/1672500), its hangar | A bright room: white armor, grey steel, orange only as an accent, skylights |
| [MechWarrior 5: Clans](https://store.steampowered.com/app/2000890), its mech bay | Alcoves, crossed braces, cells behind the plates |
| [Star Wars: Squadrons](https://store.steampowered.com/app/1222730), its hangars | Columns of light between the wall fields, circles on the floor |
| [War Robots: Frontiers](https://store.steampowered.com/app/1491000) | Small vehicles and cargo that show how big the mech is |
| [Roblox's Beyond the Dark](https://create.roblox.com/docs/resources/beyond-the-dark/building-architecture) | One trim sheet for nearly all of the architecture |
| [80.lv on tiling textures](https://80.lv/articles/tiling-textures-in-game-environments/) and [CGWorld on Armored Core VI](https://cgworld.jp/article/202402-cgw305-ac6b.html) | Large calm planes with detail in about a fifth of the picture |

## Rules

1. **No surface repeats side by side.** A plate shows one whole cell of the trim sheet, with its own lines, vents and lettering, and is as wide as that cell. Fields of a wall come in versions, and two neighbors never share one.
2. **Five tiers up every wall:** a dark plinth with a hazard edge, machinery, white armor, the lit windows of a control room, and large armor with the number of the bay. A column of light stands between two fields.
3. **Colors:** white armor `#c8c5bc`, graphite, yellow `#d9880c` for every machine that moves, and orange `#dc5412` only on warnings and small marks. White never goes above that value, so white mechs still stand out.
4. **Bright, with one direction:** a view of the bay averages 115 to 140 of 255, and nothing on a wall or the roof is near black. Light from every side at once looked flat in Studio, so the sun shines through the roof: the shell and the walls throw no shadow, and only the armor on the dock and the props do. The lighting scripts own the values.
5. **Machines, not walkways:** the pilot rides one lift up to the mech. Everything else around it is a white tower, a yellow arm or a cart. A tower is open, so the wall behind it stays visible. A railing ends at a pilot's hip, about 3 studs.
6. **Depth is modeled, dirt is not painted on.** Plates differ in thickness and have beveled edges. An edge is a little lighter than its own plate, never bright steel, because that reads as a white outline. Seams are soft and not black. Wear stays on edges and in floor marks, because blotches in the middle of a plate read as stone.
7. **Soft shadows are pieces.** Roblox's ambient light throws none, so `WallShade` darkens the foot of a wall and the space under its ledges, `MarkBlob` the floor under props, and the sides of a plate are dark.
8. **Room for the biggest mech:** nothing in the lane, on the turntable, in front of the pilot's rig, or thicker than 3 studs in the way to the yard. No piece of this look is solid. What hangs over the mechs has the tag `Overhead`, so the game can hide it for a pilot whose mech is too tall for the room. Below the roof, nothing stands behind the mech, or it would cover the pilot's view.
9. **Large meshes on purpose.** At graphics level 1, Studio drew nothing whose nearest point was more than about 500 studs from the camera, and at level 2 about 800 (tried on 2026-12-24). So `joined()` puts all that stands still into meshes that each reach through the whole bay. Never split them by place, or the far walls vanish on weak phones.
10. **The dock wears the same pictures.** `dock_skin.py` picks a material for each flat face by its paint channel and its width. Its shape stays as `dock.py` made it.

11. **Two service arms come to the mech.** They wait 292 studs from the middle of the dock, one on each side, and drive up on their carts until the welding head is 12 studs from the mech. When it leaves, they drive back first. Only the player's own device moves them ([ServiceArms.luau](../../src/client/ServiceArms.luau)). At the mech they weld in short bursts, with sparks and a flickering light, and dust floats in the sunlight of the bay ([WorldLife.luau](../../src/client/WorldLife.luau), since 2027-01-02).
12. **The gate to the yard is an open way.** The lane's runway goes on through it to a warning strip with lamps, and lit letters over it say YARD. Its walls and its ceiling have the plates of the hall. Nothing on its floor is higher than half a stud.
13. **Two pieces that meet at an angle get a cover.** A steel plate lies over the seam of two rails or two trenches, a girder hides the one between two roofs, and a pipe the corner between two door walls.
14. **Dark wall behind everything.** `Backing` closes the gaps between the pieces, because at graphics level 1 the plain parts behind them are not drawn, and the sky showed through.

## Files

- [bay_textures.py](../../models/map/bay_textures.py) draws the four pictures: the trim sheet (its rows are in `ROWS`), the floor, the painted marks and the displays. All of them are our own.
- [bay.py](../../models/map/bay.py) models the pieces and says in `layout()` where each one goes. `python bay.py -- <folder>` writes a `.glb` for each piece, and `bay_pieces.luau` with the two versions of a bay, `Odd` and `Even`, that take turns around the ring. Where the ring stands comes from [giant_plan.luau](../../models/map/giant_plan.luau): after a change there, run it again and upload the pieces that changed.
- [dock_skin.py](../../models/map/dock_skin.py) lays the dock on the trim sheet: `python dock_skin.py <the .glb files of dock.py> <folder>`.
- [bay_look.luau](../../models/map/bay_look.luau) puts the pieces of a bay in front of the plain parts of `giant_bay.luau`, in Studio. `giant_ring.luau` calls it for each bay.
- [bay_upload.py](../../models/map/bay_upload.py) packs all meshes without an ID in `models/assets.json`, those of the dock too, into a Studio plugin that uploads each one once.

## Numbers

A bay has 51 pieces and about 250,000 triangles, and its largest mesh has under 18,000. The dock with its lift adds about 92,000, less than half of what it had with walkways. All 32 bays share 42 different meshes. In a closed ring of 32 bays, a view down the hall drew 1.92 million triangles in 315 draw calls (Studio, 2026-12-24). The frame rate is **not measured yet**.

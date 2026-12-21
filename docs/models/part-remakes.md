# Three remade parts, a sample

Justin asked on 2026-12-21 to make the part models again with Claude Opus 5.6. These three come first, for them to look at before the rest: a weapon, a plate and a track. [Side by side](part-remakes.jpg) with the photos and with today's models.

Each part has a theme of its own, taken from photos of real machines. The themes are Claude's choice. No reference comes from our own build code. The pictures on the sheets are renders of the finished models. Each label points at a spot that a ray from the camera hits on that piece, and the pieces are the groups in the build script.

## Shrapnel Storm, Cataclysm scattergun

[Sheet](CataclysmScattergun-remake.jpg), `models/parts/CataclysmScattergun.py`. An early jet engine that burst and still fires. It shows its Auto style with eight combustion cans as a drum around the barrel. The roster says the drum sits under the barrel, so Danny's agent should judge that.

- **References:** [Whittle engine in Leicester](https://www.flickr.com/photos/tim_uk/7943457388) (cans, black domes, flanges), [F-16 afterburner](https://www.flickr.com/photos/mark233/8442187322) (flame holder), [jet engine fan](https://www.flickr.com/photos/elsie/6064289943) (fan). All CC BY.
- **Counts:** 22 fan blades, 1 gone and 2 snapped. 10 casing plates, 3 torn. 8 cans, 1 burst. 8 bores. 14 exhaust petals, 6 bent out. 4 bleed pipes.
- **Attached:** the fan and the compressor sit behind the shared weapon body, the cans in front of it.
- **Colors:** Primary `#65564a` (heat-stained casing), Secondary `#7d8488` (flanges and blades), Accent `#85291f` (cowl and trim), Hardware `#19181b` (domes and clutch), Detail `#a87646` (pipes and bolts), Glow `#ff5a1c`.
- **Glow:** behind the bores, in the burst can, and a thin ring in the compressor.
- **Moves:** the whole gun turns on the round mount on its side.
- **Where the photos differ:** the cans of the Whittle engine count, not the smooth outside of the newer engines.
- **Triangles:** 51,081. Primary 5,350, Secondary 13,676, Accent 2,742, Hardware 9,020, Glow 520, Detail 19,773. The model in the game has 19,336.

| Piece | Size in studs (wide × high × long) | Share of the block | Paint channels |
| --- | --- | --- | --- |
| Shared weapon mount and cheeks | 11.7 × 9.4 × 8.9 | 98% / 94% / 37% | Primary, Secondary, Accent, Hardware, Detail |
| Intake cowl, 22 fan blades (one gone, two snapped) | 9.5 × 9.5 × 2.6 | 79% / 95% / 11% | Secondary, Accent, Hardware, Detail |
| Compressor, seen through the torn casing | 9.3 × 8.8 × 5.0 | 77% / 88% / 21% | Primary, Secondary, Hardware, Glow, Detail |
| Eight combustion cans with fuel pipes, one burst | 9.2 × 9.6 × 6.4 | 77% / 96% / 27% | Primary, Secondary, Hardware, Glow, Detail |
| Fuel ring | 5.5 × 5.5 × 0.3 | 46% / 55% / 1% | Detail |
| Flame holder with eight bores, burning behind it | 4.9 × 4.9 × 1.9 | 41% / 49% / 8% | Secondary, Hardware, Glow |
| Exhaust petals, torn open on one side | 7.0 × 7.6 × 3.1 | 58% / 76% / 13% | Primary, Secondary, Accent, Detail |
| Four bleed pipes and the gearbox | 6.5 × 9.9 × 12.2 | 54% / 99% / 51% | Hardware, Detail |

## Crowd Shield, Riot plate

[Sheet](RiotPlate-remake.jpg), `models/parts/RiotPlate.py`. The door of a prison cell. It shows its Thick style with a frame, a door and a shutter in layers.

- **References:** [Kilmainham Gaol](https://www.flickr.com/photos/brood_wich/5378069135) (bolt, padlock, hatch, spy hole), [Berlin-Hohenschönhausen](https://www.flickr.com/photos/83015819@N00/3415886892) (strap, bolt, chipped paint), [Bodmin Jail](https://www.flickr.com/photos/boblinsdell/9459798804) (bars). All CC BY.
- **Counts:** 6 bars, 1 bent. 1 bolt in 3 guides. 3 hinges. 1 padlock. 1 food hatch. 2 lamps. 11 tally marks.
- **Attached:** the door sits inside the frame, and the frame on the bracket that all plates share, with 4 clamps.
- **Colors:** Primary `#5f766a` (institution green), Secondary `#40302a` (rusted straps), Accent `#a3a7a2` (worn steel), Hardware `#1b1d1f` (gaps and rails), Detail `#94683f` (rivets and cable), Glow `#ff9a3d`.
- **Glow:** two lamps behind bars.
- **Moves:** nothing.
- **Where the photos differ:** the bolt and the padlock follow Kilmainham, the paint follows Hohenschönhausen.
- **Triangles:** 12,568. Primary 930, Secondary 1,770, Accent 2,390, Hardware 2,098, Glow 40, Detail 5,340.

| Piece | Size in studs (wide × high × long) | Share of the block | Paint channels |
| --- | --- | --- | --- |
| Outer frame, chipped | 19.6 × 19.6 × 2.0 | 98% / 98% / 51% | Primary, Accent, Hardware, Detail |
| Door leaf with a pressed panel and a patch | 14.4 × 14.4 × 1.2 | 72% / 72% / 31% | Primary, Secondary, Detail |
| Tally marks, eleven days | 4.3 × 1.3 × 0.2 | 22% / 6% / 6% | Hardware |
| Barred window | 11.4 × 6.1 × 1.5 | 57% / 30% / 37% | Secondary, Accent, Hardware, Detail |
| Shutter, stuck half open | 13.8 × 6.9 × 1.6 | 69% / 35% / 39% | Primary, Hardware |
| Sliding bolt in three guides, with its handle | 12.8 × 3.3 × 1.6 | 64% / 16% / 41% | Secondary, Accent, Detail |
| Padlock | 2.8 × 3.8 × 1.0 | 14% / 19% / 24% | Accent, Hardware |
| Food hatch with a spy hole | 6.3 × 1.6 × 0.8 | 31% / 8% / 21% | Primary, Secondary, Accent |
| Three hinges on the left | 4.3 × 14.1 × 1.5 | 22% / 71% / 38% | Secondary, Detail |
| Two caged lamps | 11.3 × 1.4 × 1.1 | 56% / 7% / 27% | Secondary, Accent, Glow, Detail |

## Glacier Tread, Colossus track

[Sheet](ColossusTrack-remake.jpg), `models/parts/ColossusTrack.py`. A nuclear icebreaker on belts. It shows its Crusher style with a drum of ice picks in front.

- **References:** icebreaker [Lenin](https://www.flickr.com/photos/cmichel67/19618194891) (bow, red waterline, anchor pockets), [Yamal](https://www.flickr.com/photos/cmichel67/18924344623) (deck house), [Shirase](https://www.flickr.com/photos/hourou/7912267382) (hull). All CC BY.
- **Counts:** 2 belts. 8 road wheels, 2 sprockets, 2 idlers. 60 ice picks in 6 rows. 2 reactor cylinders. 2 stacks. 2 anchors.
- **Attached:** the hull hangs on a spine between the belts and reaches down over them. The drum hangs on two arms with rams. The mount is on the deck.
- **Colors:** Primary `#2e383b` (hull black), Secondary `#c4bba3` (casing and picks), Accent `#8f3524` (red waterline), Hardware `#1c1f22` (belts), Detail `#93a0a3` (ice-scoured steel), Glow `#6fe3ff`.
- **Glow:** the reactor, where one hull plate is left out on each side.
- **Moves:** the belts, the wheels and the drum are built around their axles. This sample is still one piece. They get split off, with their own pivots, before it goes into the game.
- **Where the photos differ:** the hull follows Lenin. The deck house of Yamal looked like a toy boat at this size, so it became a low armored casing.
- **Triangles:** 71,398. Primary 13,096, Secondary 15,170, Accent 4,636, Hardware 19,228, Glow 120, Detail 19,148.

| Piece | Size in studs (wide × high × long) | Share of the block | Paint channels |
| --- | --- | --- | --- |
| Two belts of steel links | 11.9 × 10.6 × 31.2 | 85% / 53% / 65% | Hardware |
| Drive sprockets, road wheels and idlers | 12.1 × 9.0 × 29.9 | 87% / 45% / 62% | Primary, Accent, Hardware, Detail |
| Spine with axles and suspension | 11.4 × 9.5 × 30.0 | 81% / 47% / 62% | Primary, Hardware, Detail |
| Inner hull with its frames | 13.0 × 10.6 × 46.9 | 93% / 53% / 98% | Primary |
| Riveted hull plates, red below the waterline, one left out on each side | 13.9 × 10.6 × 46.8 | 99% / 53% / 97% | Primary, Accent, Detail |
| Two reactor cylinders | 13.7 × 3.0 × 7.1 | 98% / 15% / 15% | Secondary, Hardware, Glow |
| Ice knife and cream bulwark | 12.8 × 9.8 × 15.4 | 91% / 49% / 32% | Secondary, Detail |
| Anchors in their pockets | 11.0 × 2.9 × 2.1 | 79% / 14% / 4% | Hardware, Detail |
| Drum with 60 ice picks | 10.8 × 11.2 × 11.2 | 77% / 56% / 23% | Primary, Secondary, Accent, Detail |
| Drum arms and rams | 13.9 × 8.3 × 9.0 | 99% / 42% / 19% | Primary, Accent, Hardware, Detail |
| Turntable mount | 11.4 × 4.9 × 11.4 | 81% / 25% / 24% | Secondary, Hardware |
| Armored reactor casing and stacks | 11.4 × 4.8 × 17.0 | 81% / 24% / 35% | Primary, Secondary, Accent, Hardware, Detail |
| Windlass, anchor chain and bollards | 11.8 × 3.5 × 22.4 | 84% / 18% / 47% | Accent, Hardware, Detail |

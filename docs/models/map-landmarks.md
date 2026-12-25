# The landmarks of the seven new maps

Claude built these on 2026-12-24 for the maps after The Mechyard ([#1343](https://github.com/JustinSu11/Mecha-Protocol/pull/1343)). Each map has one in its middle. The pictures are drawn in Blender. Justin saw them on the same day and said "Yeah that works for the maps". Nobody has seen these landmarks in Roblox yet.

**What they have to do:** tell a player at one glance which of the 8 maps this is, show where the middle is from everywhere, and make a mech look like a giant. Justin on the same day: "you can tell which map is which", and "pilots should feel that their mechs are larger than life [...] those things should feel like it would be crushed by our mechs". So the landmarks are nature or a dead giant, about eight mechs high, and the small town at the foot of each ends at a mech's hip. A mech has walked through every one of them.

Guess first what each one is. The answers are under the outlines.

![The seven landmarks from the camera that shows each map, without names](map-landmarks.jpg)

![Black outlines from two sides at the same scale, each with an orange mech of 100 studs](map-landmarks-outlines.png)

| Picture | Map | Landmark | What it follows |
| --- | --- | --- | --- |
| 1 | Dry Dock | A rock arch over a dried-up harbor | [Étretat](https://en.wikipedia.org/wiki/%C3%89tretat) with its needle, as high as [Shipton's Arch](https://geology.utah.gov/map-pub/survey-notes/what-is-the-biggest-natural-arch-in-the-world/) |
| 2 | Glacier Steps | A frozen wave over a research station | The [waves of blue ice](https://www.snopes.com/fact-check/antarctic-wave/) in Antarctica |
| 3 | The Crevasse | Crystals as long as a street, with a mine | The [Cave of the Crystals](https://www.nationalgeographic.com/science/article/giant-crystal-cave-mexico-mystery-solved) in Mexico |
| 4 | Old Fairground | A giant tree over a fair | The [dragon blood trees](https://en.wikipedia.org/wiki/Dracaena_cinnabari) of Socotra |
| 5 | Watch Hill | A dead giant that sits above a village | The [Great Buddha of Kamakura](https://en.wikipedia.org/wiki/K%C5%8Dtoku-in), and the robot that tends the gardens in [Castle in the Sky](https://en.wikipedia.org/wiki/Castle_in_the_Sky) |
| 6 | The Caldera | A needle of rock with lava in its cracks | The [lava spine of Mount Pelée](https://www.usgs.gov/media/images/volcanic-spine-mt-pelee) |
| 7 | Slag Works | A geyser of acid with basins down its sides | [Fly Geyser](https://en.wikipedia.org/wiki/Fly_Geyser) and [Mammoth Hot Springs](https://pubs.usgs.gov/bul/1444/report.pdf) |

Danny's agent [passed all seven](README.md#results) on 2026-12-25 and asked for four small things. Three are done: picture 2 shows the wave from its open end, picture 6 has the needle's tip against the sky (both are also the loading screen's pictures, `LOADING` in `looks.py`), and the geyser throws its water in fans that break into drops, because two people had taken it for a shrine. The fourth, the arch from its narrow side next to the needle, gets checked in the first try in Roblox.

`lune run models` passes for all seven, with at most 12 meshes in one model. The scripts are in `models/map/arenas/landmarks/` on that pull request.

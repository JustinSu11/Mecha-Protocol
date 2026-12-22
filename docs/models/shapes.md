# Free shapes and rods

Justin asked on 2026-12-22 for Robocraft's build system. These are the shapes from [its chassis list](https://wikiwiki.jp/robocraftjp/Chassis), and the rods. `models/kit/shapes.py` builds them.

![In front: point, cut corner, round slope, round corner, round inner corner, hollow slope. Behind: hollow corner, hollow inner corner, cone, short rod, elbow, hub](shapes.jpg)

A shape stands next to plain cubes, which the game draws as bare metal blocks. So each one is a single clean mesh in the same gray, without seams or bolts (Claude's choice). The slope, corner, inner corner and pyramid look just like the Roblox wedges that stood in for them, but each is one mesh instead of up to four wedges and a hidden block. They replace the paneled ones in [chassis](chassis/README.md), which were never uploaded and take five meshes each. JunkCube itself must stay without a model, because plain cubes share blocks to keep big fights fast.

Heights are shares of the cell, with x from the left and z from the front, both from 0 to 1:

| Shape | Height |
| --- | --- |
| Slope | z |
| Corner | the lower of x and z |
| Inner corner | the higher of x and z |
| Pyramid | 1 - 2 × the bigger distance from the middle, along x or z |
| Point | x + z - 1 |
| Cut corner | x + z, at most 1 |
| Round slope | √(1 - (1 - z)²) |
| Round corner | √(1 - (1 - x)² - (1 - z)²) |
| Round inner corner | √(2 - (1 - x)² - (1 - z)²), at most 1 |
| Hollow slope | 1 - √(1 - z²) |
| Hollow corner | 1 - √(2 - x² - z²) |
| Hollow inner corner | 1 - √(1 - x² - z²) |
| Cone | 1 - √((1 - x)² + (1 - z)²) |

Measured with 1,521 rays each, every shape is closed and fills its 10-stud cell. The flat ones are exact. The curved ones are off by at most 0.15 studs, and by up to 0.6 studs right at the steep rim of the round corner and the hollow inner corner, where a curve is made of flat pieces. All of them pass `lune run models`, with 4 to 1,088 triangles.

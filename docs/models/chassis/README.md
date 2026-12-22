# Scrap chassis · D128

![Five shapes](hero.png)
![Orthographic views](turnaround.png)
![Panel breakdown](exploded.png)

The five pieces fill one 10-stud cell. A complete square has four yellow fasteners. An armor cut has one oxide insert and never takes a neighbor. Keep the graphite seams narrow enough that an assembled wall still reads as a surface.

## Construction

The game uses X to the right, Y up and Z toward the back. The block center is the origin and the bottom attachment plane is at Y = -5. In Blender use (X, -Z, Y). Coordinates run from -5 to 5 on all axes. All positions are relative to the same block even for the asymmetric pieces. No joints move or emit light.

| ID | Top height above center | Square panels including bottom | Cut panels | Fasteners |
| --- | --- | ---: | ---: | ---: |
| JunkCube | 5 | 6 | 0 | 24 |
| JunkSlope | Z | 2 | 3 | 8 |
| JunkCorner | min(X, Z) | 1 | 4 | 4 |
| JunkInnerCorner | max(X, Z) | 3 | 4 | 12 |
| JunkPyramid | 5 - 2 max(abs(X), abs(Z)) | 1 | 4 | 4 |

One continuous Hardware core (#29323B) per part. Keep the full perimeter at cell size and recess the seat by 0.06 stud. Measure panel profiles from each face centroid toward its vertices. Clip corners at 8% of adjacent edge length. The Secondary rim (#AFAC9D) spans 94% of the face and meets a 90% Primary plate (#617485). On squares place four hex heads in Detail (#E2A34F), centered 71% of the way to each corner, with 0.54 stud socket radius and 0.35 stud cap radius. On cuts add a dark 62% surround and a 55% Accent (#A95731) insert with a 45% central field and 12% corner clips.

The exploded offsets show assembly order only. Use the height equations over projected views. Different values on the hero's steel faces indicate shading. Use one Primary paint and one Accent paint throughout. All visible relief stays inside the cell. The plate remains closed when Detail disappears. Keep the cube model out of live templates pending the D127 distance switch.

## Blender results

[Cube](JunkCube.jpg) · [Slope](JunkSlope.jpg) · [Corner](JunkCorner.jpg) · [Inner corner](JunkInnerCorner.jpg) · [Pyramid](JunkPyramid.jpg)

The kit's front camera looks toward the back, so the mech's right appears on the viewer's left. Use the coordinate table when checking placement. All five exports span -5 to +5 in every axis. The graphite core holds the outline and the exposed edges. I removed buried press backs and rim caps. The visible hex heads use one chamfer into their flat caps. The same mounting face recipe is reused across the five pieces.

| Shape | First export | Final | Without Detail |
| --- | ---: | ---: | ---: |
| Cube | 876 | 768 | 384 |
| Slope | 668 | 562 | 434 |
| Corner | 590 | 492 | 428 |
| Inner corner | 882 | 748 | 556 |
| Pyramid | 590 | 492 | 428 |

The [mask pairs](outlines.png) show front with and without Detail, then right with and without Detail. Rows follow the table. All 256,000 paired samples matched. The 8,000 top rays hit the intended profiles within 0.15 stud of relief.

[Wall at 100 studs](wall-100.jpg) · [Wall at 250 studs](wall-250.jpg)

The 36-cell wall and its six caps meet without visible gaps at 100 studs. The repeated seams read as armor courses. At 250 the corner and pyramid need the oblique angle to distinguish the ridge from the peak. Cube and inner corner necessarily share square orthographic outlines. The orange inset on the inner corner is important. Keep it at distance.

**Critique.** Mounts, level of detail, scale, character, originality and consistency pass across all five. The outline passes in three-quarter views. A single black front projection cannot separate all five. Use the angled preview in the builder. The dense wall is a worst case for repeated fasteners. Even with Detail gone, 400 cubes would be 153,600 triangles before culling. The D127 crowd with plain cubes ran at 28.4 FPS at 720p. Keep the existing plain far representation and test a local build before putting these in live templates.

## Reproduce

From the repo root run Blender with the kit once per ID, then run the wall script. Keep sheets and logs outside the validator folder. Copy only the five GLBs into the parts subfolder of validated.

```text
blender --background --factory-startup --python models/kit/build.py -- JunkCube exports
blender --background --factory-startup --python models/kit/chassis_wall.py -- exports
lune run models validated
```

```text
ok   parts/JunkCorner.glb: 492 triangles, 5 meshes
ok   parts/JunkCube.glb: 768 triangles, 4 meshes
ok   parts/JunkInnerCorner.glb: 748 triangles, 5 meshes
ok   parts/JunkPyramid.glb: 492 triangles, 5 meshes
ok   parts/JunkSlope.glb: 562 triangles, 5 meshes

5 models checked, 0 over a limit or unusable.
```

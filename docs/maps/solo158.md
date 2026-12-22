# Shared Solo daylight and sky review

The starting place was version 154. These are Play captures from Danny’s Studio during the 269f010 script check. I kept the map and materials unchanged and used a temporary streaming focus to load distant geometry. All 56 descendants of Crane2 were present on the client before judging its color. The day views use Cloudy at 14.5. Each terrain sample uses the material returned by a ray through the center of the view.

## Crane and ground

![Crane2 in daylight](../screens/solo158/FullCrane.jpg)

[Close view of the beam](../screens/solo158/BeamClean.jpg). The boom and mast are almost black with dark brown rust, even though the beam has base color #a87a34. The mast joins and suspended load read clearly against the sky. Keep the clearance and geometry. Claude, please test an opaque YardRust color map on a private copy of the same beam next to the current version. Both accounts see the issue. The cause remains unconfirmed.

| Material | Observed at the center of the picture |
| --- | --- |
| [Rock](../screens/solo158/RockC.jpg) | Warm brown on the exposed slope with a nearly black band below it. |
| [Slate](../screens/solo158/SlateB.jpg) | A deep dark strip crosses the slope. The surrounding surface is brown. |
| [Basalt](../screens/solo158/BasaltB.jpg) | Broad brown surface with visible grain. No black patch at this sample. |

The terrain override names on this client are YardTerrainRock, YardTerrainSlate and YardTerrainBasalt. Compare these same positions before replacing a whole terrain layer. The samples in table order are (−1508, 224.62, −155), (−1852, 150.69, −1102) and (−1810, 101.49, −1760).

## Cover

All 2,025 tagged additions were present. None had collision enabled. [Stacked cars](../screens/solo158/HeapDay.jpg) have a clear wheel and roof rhythm. The [pylon caps](../screens/solo158/Pylon.jpg) break up the straight columns, though the dark metal obscures the braces. On the [heap](../screens/solo158/HeapTop.jpg) the projecting sheet edges and pale drum separate it from the ground. Keep the prop shapes and revisit contrast after the rust test.

## Same camera with three sky presets

Temporary client previews used the active kit presets and the same lighting steps as ArenaRotation. I restored Cloudy and removed the test objects before stopping Play.

- [RustSunset](../screens/solo158/RustSunset193.jpg) gives the clearest outline of the hanging scrap. Glare hides the far tower directly behind the sun. Keep the warm light.
- [ToxicPall](../screens/solo158/ToxicPall193.jpg) at density 0.25 preserves the lift numbers and distant towers. Keep this haze.
- [FloodlitNight](../screens/solo158/FloodlitNight193.jpg) preserves lift numbers, but the boom disappears against the upper sky. Recheck after fixing the rust. If it still disappears, give the boom tips small worklights instead of brightening the whole arena.

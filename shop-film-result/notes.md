# Shop film, 2026-12-22

Filmed in Studio on local copies. The shared place was not opened. Map: a copy of `dock-test3.rbxl`.

| Part | Second in each video |
|---|---|
| featured | 0.5 |
| crates | 11.8 |
| offers (Kingpin crate) | 16.4 |
| season | 27.7 |
| starter pack | 39.0 |
| boosts | 50.0 |
| palettes | 59.0 |
| `SHOPFILM done` | 70.0 |

## How it was filmed

- Studio's recorder stops at 30 seconds. Each video is three runs of the film, joined at 27.4 s (offers to season) and 50.0 s (starter pack to boosts). No part has a cut inside it. The jump at 50 s is the film's own scroll.
- The run with the starter pack was the first of its playtest, because the shop remembers how far Extras was scrolled.
- The camera was turned to the front of the pilot, on the client only. By default the pilot rig pushes it into the pilot's hair.
- `shop-new.mp4` and `shop-old.mp4`: 1920 x 1072, 30 frames a second.
- `shop-new-phone.mp4`: Galaxy A16 on its side. Studio renders it at only 768 x 352, less than the 1280 x 720 asked for. The file is enlarged to twice that, so small text looks blurrier than on a real phone. Rendering at the phone's real pixels switched the game to the PC layout, so it was not used.
- FPS: 60 in all three, measured on this PC during boosts and palettes. That says nothing about a real phone.

## Red errors

The same one in all three, from the server at the start. No errors from the client or the shop.

    ServerScriptService.Server.ArenaRotation:18: Missing ServerStorage.ScrapyardKit

The old map copy lacks that folder. The data store warnings are normal for a place that isn't published.

## New shop, PC

Checked on still frames, not on every frame.

1. **Rays stick out of a card.** Featured: slivers of the rays show a few pixels below the bottom edge of the big card. The old shop doesn't have this. See the top two strips of `frames/close-ups.jpg`.
2. **Text covered by rays.** Season, level 15 premium: "Palette" and "Chrome Works" are hard to read on the light rays. The old shop has no rays there.
3. **Text covered by light.** Season, about second 31: the light streak crosses "400" and "Scrap" as it passes.
4. **Stamps cover titles for a moment.** Offers, about second 17.5: "BEST" and the "SAVE" stars land so large that they cover "BETTER" and "10 CRATES". Gone by second 18.
5. **"SAVE 16%" is cut off** on its right by the card next to it. The old shop has this too.
6. Buttons come in last and all stay: BUY by second 2, offers by 17.5, starter pack by 40.2, season by 29.5. In the frames checked, none went missing again.
7. Nothing stays black or invisible. The things for sale start as black shapes and have their color by second 2 (featured) and 14.5 (crates).

Many parts are plain red or green blocks. They have no model in this map copy. That isn't the animation.

## New shop, phone

1. **Season: "+10 LEVELS 799" fills its button** from edge to edge and touches both sides.
2. **Season: the premium row can't be seen** without scrolling, so its new light and rays don't show on the opening view.
3. **Boosts: the price buttons are below the edge** after the film's scroll. Only the title and "2x" show.
4. **Palettes: "412 of 500 left" is cut in half** and the price buttons are below the edge.
5. Offers: "Eye of the Storm..." and "Landslide..." are shortened. Text on the three cards is very small.
6. Season: the thumbstick shows through behind the note about the pass.
7. Offers: "Drag to turn" is hard to read.

The old shop was not filmed on a phone, so it is unknown which of these are new.

## Old against new

Clear difference in featured, crates and season. In starter pack, boosts and palettes the two look nearly the same once they stand still: the old shop already had rays, a light streak and the starter pack's reveal. New there is the entrance of the boosts and palettes.

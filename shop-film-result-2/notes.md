# Second shop film, 2026-12-22

Filmed in Studio on a local copy, with `film-kit/code-new-2.rbxl` from `tmp/shop-film` (4518f52). The shared place was not opened. Map: the same copy of `dock-test3.rbxl` as the first film.

| Part | Second in both videos |
|---|---|
| featured | 0.5 |
| crates | 11.8 |
| offers | 16.3 |
| season | 27.7 |
| starter pack | 39.0 |
| boosts | 50.0 |
| palettes | 59.0 |
| `SHOPFILM done` | 70.0 |

## The five fixes

Checked on still frames, not on every frame.

| | Right? | What the frames show |
|---|---|---|
| a. Featured, rays | **No** | Slivers of the rays still show a few pixels below the bottom edge of the big card, on PC and on the phone, as in the first film. The old shop has none. `frames/close-up-a-rays.png` |
| b. Season, level 15 | Yes | "Palette" and "Chrome Works" are readable. The passing light goes behind "400 Scrap", but the text is hard to read for the moment the light is right behind it. `frames/close-up-b-season-light.jpg` |
| c. Offers, PC | Yes | BEST and the SAVE stars leave "BETTER" and "10 CRATES" free while they land. "SAVE 16%" is complete. `frames/close-up-c-offers-pc.jpg` |
| c. Offers, phone | **No** | BEST covers the top of "10 CRATES" when it lands, and still does at second 23. The SAVE stars are fine. `frames/close-up-c-offers-phone.jpg` |
| d. Phone season | Yes | The free and the premium row both show without scrolling. "+10 LEVELS 799" has room on both sides. Only the last level is cut, at the right edge, because the row scrolls sideways. |
| e. Phone boosts and palettes | Yes | The price buttons and "412 of 500 left" are inside the screen. That line and "30 minutes for all" are very small. `frames/close-up-e-phone.jpg` |

## Red errors

The same one in both runs, from the server at the start. No errors from the client or the shop.

    ServerScriptService.Server.ArenaRotation:18: Missing ServerStorage.ScrapyardKit

The old map copy lacks that folder. The data store warnings are normal for a place that isn't published.

## Anything invisible, black or overlapping

- Nothing stays invisible or black. The things for sale start as black shapes and have their color by about second 2 (featured) and 14.5 (crates).
- Offers: the price buttons land larger than their cards at about second 17.5, touch each other and cover the bottom of "1 crate" and "3 crates" for a moment. On the phone the button still touches that line at second 23.
- Starter pack: its button is wider than its card for a moment at second 40.2.
- Phone season: the thumbstick shows through behind "PREMIUM" and the note about the pass.
- Phone offers: "Eye of the Storm..." and "Landslide..." are still shortened, and "Drag to turn" is hard to read.
- Plain red or green blocks are parts without a model in this map copy.

## How it was filmed

- Studio's recorder stops at 30 seconds, so each video is three runs of the film, joined where offers become season and where the starter pack becomes boosts.
- The camera was turned to the front of the pilot, on the client only.
- PC: 1920 x 1072, 30 frames a second.
- Phone: Galaxy A16 on its side. Studio renders it at only 768 x 352, and the file is enlarged to twice that, so small text looks blurrier than on a real phone.
- The game ran at 60 FPS in both, on this PC. That says nothing about a real phone.

---
name: "reference-visual-development"
description: "Use before designing any map, level, character, UI or art: from 1 or 2 titles, find real stills by itself, sort them, extract the design language, then make original designs from it."
---

# Reference visual development

The art stage before anything gets built. In: 1 or 2
titles (anime, manhwa, manhua, webtoon, comic, show,
game). Out: sorted real stills, a short design language
per type, and original designs made from it.

Order: titles, types, stills, sort, analyze, design,
compare. Never design first and look later. Never ask
the person for links or pictures: find them.

**Called by `map-generation-workflow`:** do steps 0 to 4
and hand over. That skill does the design, the building
and the critics. For a single model hand over to
`design-spec-modeling`.

## Rules

- LOOK at every still. A text description, a file name
  or memory is not a reference. If stills won't load,
  fix that or say so. Do not design without them.
- Several sources per type. One still gives you a copy.
  Many stills give you a pattern.
- Do not use your own earlier or rejected designs as a
  reference. No reused layout, pieces or palette.
- Take the pattern, not the picture: no copied layouts,
  names, characters or logos.
- Link to copyrighted stills. Do not put them in a
  public repo or ship them in the product.

## 0. Read the titles

1. Look each title up: medium, year, studio or artist,
   adaptations. Several works share the name: take the
   best known that fits the project, and say which.
2. A comic with an anime or game version: use the
   version with painted backgrounds for color and light,
   the comic for shapes.
3. Two titles: the first leads shapes and world, the
   second leads color and light. Never mix them half and
   half. If the person says it differently, that counts.
4. Write one line: what each title gives the project.

## 1. Set the types

List what the project needs, then map each type to its
match in the source:

| Source has | Project needs |
|---|---|
| town, safe place | hub |
| wild land, ruins | fight zone |
| throne room, big gate | boss zone |
| camp, shrine | rest or checkpoint |

If the source has no exact match, find the thing with
the same JOB and say it is a stand-in. If the leading
title has no such place at all, take the real places
behind its world and the second title. Don't bend a
still into a type where it doesn't belong. If nothing
fits, say so.

## 2. Collect stills

Three kinds, because a comic alone is often blank behind
its characters:

| Kind | Gives | Where |
|---|---|---|
| **Source:** the titles | mood, shapes, light | the title's wiki, official pages, artbook scans on wikis, trailers |
| **Real:** the places and buildings behind it | material, scale, how it is built | Wikimedia Commons, museums, park pages |
| **Built:** finished games with such a place | what works in 3D | Steam pages, game wikis |

- 6 to 9 per type, from at least 3 different places, at
  least 2 kinds.
- Prefer final stills. Add concept art for layouts.
- Mix wide shots (layout) with eye-level shots (feel).
- Keep file name, place, and page link for each.
- Thin wiki (under 10 good stills): say so, and lean on
  Real and Built, found by what the title shows.

**For a map, also save compare sets:** 6 pictures each
of 2 finished maps from the same platform and genre and
of 1 top commercial game. Whole pictures of the place,
no menus, no text, no unfinished stages. The critics
grade our map against these.

**Fandom wikis and Wikimedia Commons:** open one page of
the site in a browser at 1280 x 720 and run this there:

```js
window.api = async p => (await fetch(
  (/\.wiki[mp]edia\.org$/.test(location.host) ? '/w' : '')
  + '/api.php?format=json&' + p)).json()
window.each = async (list, n, ask) => {
  const out = []
  for (let i = 0; i < list.length; i += n) {
    const q = await api('action=query&' + ask + '&titles='
      + encodeURIComponent(list.slice(i, i + n).join('|')))
    out.push(...Object.values(q.query?.pages || {}))
  }
  return out
}
// big pictures only. shape: wide, tall or any
window.big = async (names, shape, from = {}) => {
  const hit = (await each(names, 50,
    'prop=imageinfo&iiprop=size')).filter(p => {
    const { width: w, height: h } = p.imageinfo?.[0] || {}
    return Math.max(w, h) >= 500 && (shape === 'any'
      || (shape === 'wide') === (w / h > 1.2))
  }).map(p => (from[p.title] || '') + ' | '
    + p.title.split(':').slice(1).join(':'))
  return [hit.length + ' found', ...hit.slice(0, 120)]
}
// which categories hold places?
window.cats = async () => (await api('action=query'
  + '&list=allcategories&acprop=size&aclimit=500'))
  .query.allcategories
  .filter(c => /locat|place|dungeon|gate|cit(y|ies)|world|map|region|realm|landmark|building|facilit|sect|clan|screens/i
    .test(c['*']) && c.pages + c.files > 0)
  .map(c => `${c['*']}: ${c.pages} pages, ${c.files} files`)
// pictures on every page of a category
window.stills = async (cat, shape = 'wide') => {
  const m = await api('action=query&list=categorymembers'
    + '&cmlimit=500&cmtitle='
    + encodeURIComponent('Category:' + cat))
  const from = {}
  for (const p of await each(m.query.categorymembers
    .map(p => p.title), 40,
    'redirects=1&prop=images&imlimit=500')) {
    if (p.title.startsWith('File:')) from[p.title] = cat
    for (const i of p.images || []) from[i.title] ??= p.title
  }
  return big(Object.keys(from), shape, from)
}
// pictures by search words, also on Wikimedia Commons
window.find = async (words, shape = 'wide') =>
  big((await api('action=query&list=search&srnamespace=6'
    + '&srlimit=50&srsearch=' + encodeURIComponent(words)))
    .query.search.map(p => p.title), shape)
// up to 9 pictures as one sheet, or 1 picture full screen
window.board = async files => {
  const one = files.length === 1, m = {}
  for (const p of await each(files.map(f => 'File:' + f),
    50, 'prop=imageinfo&iiprop=url&iiurlwidth='
    + (one ? 1280 : 480)))
    m[p.title.split(':').slice(1).join(':')]
      = p.imageinfo?.[0].thumburl
  document.head.querySelectorAll('style,link')
    .forEach(e => e.remove())
  const d = document.createElement('div')
  d.style.cssText = 'position:fixed;inset:0;display:grid;'
    + 'gap:4px;background:#222;grid-template:'
    + (one ? '1fr/1fr' : 'repeat(3,1fr)/repeat(3,1fr)')
  document.body.replaceChildren(d)
  let ok = 0
  await Promise.all(files.map(f => new Promise(r => {
    const i = new Image()
    i.style.cssText = 'width:100%;height:100%;'
      + 'min-height:0;object-fit:contain'
    i.onload = () => i.decode().then(() => ok++, () => 0)
      .then(r)
    i.onerror = r
    i.src = m[f.replaceAll('_', ' ')] || ''
    d.append(i)
    setTimeout(r, 9000)
  })))
  await new Promise(r => setTimeout(r, 1000))
  return [ok, files.filter(f => !m[f.replaceAll('_', ' ')])]
}
```

1. `await cats()` lists the categories with places. The
   names differ on every wiki.
2. `await stills('Places')` lists the wide pictures on
   all pages of a category. Comic panels are often tall:
   `stills('Places', 'any')`.
3. `await find('palace')` searches file names. Use it on
   thin wikis, and on Commons for the real places.
4. `await board(['Still 1.png', ...])` shows up to 9 at
   once. Take a screenshot and look. It returns how many
   loaded and which names are missing.
5. `await board(['Still 1.png'])` shows one full screen.
   Take that screenshot for every still you keep: it is
   your saved copy. Crops from a sheet are too small.

Stay on one page, it reaches the whole wiki. Opening
another page forgets the code: run it again. The boards
are only on your screen, reload to undo.

**Steam:** screenshots of finished games, plain JSON:
`store.steampowered.com/api/storesearch/?term=<game>&cc=us&l=en`
for the id, then
`store.steampowered.com/api/appdetails?appids=<id>&filters=screenshots`.

They are often fights full of effects. Then take the
pictures from the game's wiki.

**Roblox:** the thumbnails on a game's page are drawn
advertising, not the map. Use the game's wiki.

If a site blocks you, use another source. Do not work
around the block.

## 3. Sort

One contact sheet per type, from the saved copies:

```python
# python sheet.py fight.jpg still1.jpg still2.jpg ...    one sheet per type, plus the 5 main colors of all its stills
import sys
from PIL import Image, ImageOps
out, pics = sys.argv[1], [Image.open(p).convert("RGB") for p in sys.argv[2:11]]
sheet = Image.new("RGB", (1440, 270 * ((len(pics) + 2) // 3)))
for i, p in enumerate(pics):
    sheet.paste(ImageOps.pad(p, (480, 270)), (i % 3 * 480, i // 3 * 270))
sheet.save(out, quality=90)
small = Image.new("RGB", (100 * len(pics), 100))
for i, p in enumerate(pics):
    small.paste(p.resize((100, 100)), (i * 100, 0))
few = small.quantize(5, kmeans=5)
for n, c in sorted(few.getcolors(), reverse=True):
    print("#%02x%02x%02x" % tuple(few.getpalette()[c * 3:c * 3 + 3]), f"{n / small.width / small.height:.0%}")
```

Sort by the JOB of the place, not its colors. Drop
stills that show only characters. Move a still if it
fits another type better.

## 4. Analyze: the design language

For each type, fill this table from the stills. Write
only what you can point to in at least 3 of them.

| Look at | Ask |
|---|---|
| Layout | round or long, open or closed, where is the center? |
| Focal | what is the first thing you see? |
| Scale | how big are people against the place? |
| Depth | how many layers from near to far, and what fades? |
| Light | from where, how much, warm or cold? |
| Color | how many main colors, which one is reserved? |
| Material | what is it made of, how plain or rich? |
| Edge | what is around it: walls, sky, dark, a drop? |
| Path | how does the eye or the player get led? |
| Empty | what is missing on purpose? |

Then write, per type:

1. **Essence:** one sentence on how it feels and why.
2. **Must have:** 3 to 5 traits.
3. **Never:** 1 to 3 things no still in the type does.
4. **Contrast:** what separates it from the other types.
   Two types that read the same mean step 3 or 4 is
   wrong.
5. **Numbers:** the 5 main colors that `sheet.py`
   prints, and the biggest thing against a person.

**Depth map of a still (optional, 99 MB model):** shows
near, middle and far as gray, also for painted stills.
Use it to count layers and to see where the focal piece
sits. It gives order, not meters: never read sizes from
it.

```python
# pip install onnxruntime pillow numpy. Model (99 MB): github.com/fabio-sim/Depth-Anything-ONNX
# releases/download/v2.0.0/depth_anything_v2_vits.onnx
# python depth.py model.onnx still1.jpg still2.jpg ...
import sys, numpy as np, onnxruntime as ort
from PIL import Image
net = ort.InferenceSession(sys.argv[1])
for path in sys.argv[2:]:
    im = Image.open(path).convert("RGB")
    x = np.asarray(im.resize((518, 518)), np.float32) / 255
    x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)
    d = np.squeeze(net.run(None, {net.get_inputs()[0].name: x})[0])
    d = (d - d.min()) / np.ptp(d)                                 # 1 = near, 0 = far
    light = np.asarray(im.convert("L").resize((518, 518))) / 255
    near, far = light[d > .35], light[(d > .02) & (d < .12)]      # under .02 is sky
    print(path, f"far minus near lightness {far.mean() - near.mean():+.2f}" if far.size > .05 * d.size and near.size > .1 * d.size else "no near or no far layer")
    Image.fromarray((d * 255).astype("uint8")).resize(im.size).save(path.rsplit(".", 1)[0] + "-depth.png")
```

## 5. Design our own

Per type:

1. Keep every "must have".
2. Swap the subject for the project's own theme, story
   and rules (hazards, colors, gameplay sizes).
3. Add one idea that is in none of the stills.
4. Write one line: "From the stills: ... Ours: ...".
   If "Ours" is only a new color, redesign it.
5. Build a rough version first (clay, graybox, sketch),
   then color.

Link the types with one shared signal across designs,
such as one color that always means safe.

## 6. Compare and fix

Put each design beside its contact sheet:

- Can someone name the type from the picture alone, at
  160 px wide?
- Tick each "must have". Any "never" present?
- Too close to one still? Change the layout.
- Name the 3 biggest gaps and fix them.

**Then critic rounds, until each design passes:** run
`art-critic-loop` per design, before the person sees it.

- References: the 3 to 6 best stills of that type.
- Views: the design at full size and at 160 px wide.
- Say in GIVEN how finished it is (sketch, clay, color),
  so that a sketch isn't judged as a finished picture.
- Checks to add: `job`: you can name the type of place or
  thing. `must have`: each trait shows, no "never" does.
  `ours`: it isn't a copy of one still. `world`: it could
  stand in the same world as the stills.
- Not installed: a fresh subagent that sees only pictures
  and references answers these with yes or no. Fix,
  repeat, and let a second one confirm the pass.

## Hand over

- Table: type, stills with links, essence, must have.
- The contact sheets, and for a map the compare sets.
- After step 6: one design per type with its "From the
  stills / Ours" line, and one question: which design
  misses the feel, and why?
- What was not tested.

Save the design language in the project's docs so later
work starts there. When a design is rejected, write down
the person's words and go back to step 4, not to the
rejected design.

## Status

- Steps 0 to 4 ran twice for Roblox games: once on one
  anime (36 stills, 4 types), once from two titles alone,
  Nano Machine and Made in Abyss (12 stills, 2 types).
- The wiki code ran on Fandom wikis and Commons.
- The depth script put near and far in the right order
  on 6 of 6 drawn stills.
- Steps 5 and 6 have not been run to the end.

## Sources

- Depth: Depth Anything V2, arxiv.org/abs/2406.09414
  (the small model is Apache 2.0, the bigger ones are
  not for commercial use)
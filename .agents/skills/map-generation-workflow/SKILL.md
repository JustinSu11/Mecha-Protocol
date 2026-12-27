---
name: "map-generation-workflow"
description: "Make a game map from 1 or 2 titles (anime, manhwa, comic, show, game): finds references, sets a score bar, builds, passes blind critics, then asks final approval. Use for any new map or level."
---

# Map generation workflow

In: a game and 1 or 2 titles. Out: a map that beat its
score bar with blind critics, sent for final approval.

The person names no references, sets no bar and judges
no half-done map. They hear from you twice: your reading
in one line, then final approval, or one card instead if
the rounds are stuck (step 9).

## Who does what

| Step | Skill | Gets | Gives back |
|---|---|---|---|
| 1 | `reference-visual-development` | titles, place types | boards, design language, compare sets |
| 5, 7 painterly or anime look | `kitbash-clay-pass` | map page, greybox, style sheet | dressed map |
| 5, 7 landmarks, props, hard surfaces | `design-spec-modeling`, then `detail-pass-part-modeling` | design language, box size | finished models |
| 10 Roblox | `roblox-model-perf-pass` | the passed map | before and after numbers |

This skill owns the map page, greybox, noise land, bar,
critics and approval. If a called skill has its own
step for one of these, skip that step there.

Load each skill when its step starts. If one isn't
installed, look in the repo (`.agents/skills/<name>/`).
Still missing: say so and do the step by its table row.

## 0. Start

1. Read the project's docs: camera, player size and
   speed, biggest vehicle, player count, art rules,
   approved looks. Measure what is missing.
2. Post your reading in one line, titles and roles only:
   "Nano Machine (2020 manhwa) leads shapes, Made in
   Abyss (2017 anime) leads light and color, for a
   6-player boss fight." Keep going, unless the
   project's rules say to ask first.
3. Work through the steps in order. Greybox changes are
   cheap, finished art is not.
4. Several maps: finish ONE first, until it passes. Then
   use its style sheet and method on all the others in
   one batch, and have each one graded for its own pass.

## 1. References

Run `reference-visual-development` steps 0 to 4 with
the titles. No map idea before the boards exist.

## 2. The map on one page

- Story in two sentences: what is this place, and what
  happened here? Every big thing follows from it.
- 3 to 7 zones. Each has a job (spawn, cross, fight,
  boss, rest) and the board it comes from.
- One landmark you can steer by from most of the map.
- 5 colors with their share. Ground, road and walls
  differ in lightness. One color is reserved for goals.
- Numbers: map size, routes, cover height, seconds from
  zone to zone.
- "From the stills: ... Ours: ...", one line per zone.

Take the shapes, light and mood of the titles. Never
rebuild one of their places, characters or symbols.

## 3. Set the bar, before building

Three sets of pictures from finished games, 6 each:

- 2 **peers**: the best finished maps on the same
  platform in the same genre.
- 1 **top**: the best commercial game with such a place
  and a look your platform can reach. Not a photoreal
  one for Roblox: that lifts the bar out of reach.

Each set, yours too: 3 at player height, 2 wide, 1
close. If a game has no wide view, say so. A small hero
is fine. No vehicle or character filling the frame, no
text or logo, no unfinished maps. Wikis show greybox
stages too, so look at every picture.

And 4 boards for the world test: ours (the 9 best
Source stills over all types) and 3 of other worlds, for
example Steam screenshots of three games with a clearly
different setting.

**The bar: halfway between the best peer and the top
game,** in the same critic's own grades. Then a strict
or a kind critic moves the bar and your map alike.
Also needed:

- no point more than 1 below the best peer
- nothing of ours marked `broken`
- critics match our map to our board out of 4 boards

If the person or project already set a bar, that one
counts. Tell them how the finished games score on it.
Write the bar and the sets down. They stay the same
until the map is done.

## 4. Greybox

Every zone, wall, cover and route as plain gray boxes
at final size, in the engine. Then check:

1. **Silhouette:** each zone and landmark has its own
   outline, from player height and from above.
2. **Sizing:** doors, cover, ramps and gaps fit the
   player and the biggest vehicle. Put both in the shot.
3. **Spacing:** no large stretch with nothing to use or
   look at.
4. **Travel time:** seconds between neighbor zones at
   normal speed. Too long or short: fix it now.
5. **Spawns:** the first view of EVERY spawn shows a
   goal and a way to it.
6. **Depth:** main views have a near, a middle and a far
   layer. Render them as depth pictures.
7. **Traps:** no gap or slope a player gets stuck in.

Repeat until all seven pass. Box sizes are then locked.
Now lay the land between them (see Noise maps).

Fix the cameras now: every spawn, the landmark, each
zone, one from the air. You check all of them each
round. Pick 6 for the critics in the mix of step 3, the
same 6 every round. Never move one to flatter the map.

## 5. Hero sample

ONE corner at final quality in the engine: ground,
wall or rock, a piece of the landmark, one prop. Use the
strongest model you have for this step only.

Put it beside its board and fix what differs. Work with
the lean critic of step 8. When that finds nothing big,
one full critic grades it and the bar sets, all on
`ground`, `big_shapes`, `small_things` and `light` only.
Go on when it reaches the bar on these four.

Later too: try every big change on this corner before it
goes into the whole map.

## 6. Style sheet

Write down how the sample is made: materials and colors,
part sizes, how pieces join, how dense the detail is,
light settings, pieces to reuse. Every zone follows it.

## 7. Full build

Zone by zone in this order: ground, rock and walls,
landmark, houses, small things. Each piece stays in its
box. A cheaper model is fine here.

- Things stand in groups with a reason, not evenly
  spread. Never three equal pieces in a row.
- Earth or rubble piles up against whatever fell down
  or was built. Nothing hovers.
- Roads show use: ruts, tracks, worn edges.
- Far things are paler and lower in contrast.

Then walk the whole map and fix what you find: flicker
(two faces in one place), gaps, crooked or floating
parts, empty stretches, and collisions (walk into walls,
stairs and props; nothing blocks or drops you by
mistake). Critics are not for bugs you can find.

## 8. Critic rounds

Two critics. Both are fresh subagents that never saw the
map. Never grade your own map.

| | Lean critic | Full critic |
|---|---|---|
| Job | steers the rounds | decides the pass |
| When | every round | two, once the lean one says `ready` |
| Sees | old and new state, 6 references, on 3 sheets | all sets of step 3 in full size |
| Tokens | about 70,000 | about 140,000 to 153,000 |

**Each round:**

1. Take the fixed cameras in the REAL engine at player
   settings. Not Blender: critics gave drawings of one
   map 8 of 10, and the same map in Roblox about 5.5.
   Roblox: meshes don't need an upload for this. A
   Studio plugin can show them in Edit with
   `AssetService:CreateEditableMesh` (up to 60,000
   vertices and 20,000 triangles each). Same file names
   every round.
2. Let scripts find what can be measured: gaps, blocked
   ways, floating parts, ground burnt out to white
   (`lineup.py lean` prints it, stay near the
   references). They can't grade: none of 27 picture
   measures followed the critics' averages.
3. `python lineup.py lean look3 refs=... now=... old=...`
   `refs`: the 6 pictures of the bar sets closest to
   your map, the same every round. Up to 8 views. Leave
   out `old` in round 1. Copy TASK-LEAN.md into the new
   folder as TASK.md, with GIVEN filled in (player size,
   looks the person approved).
4. Subagent: "In ONE step, read these files together:
   <every file in the folder>. Then do exactly what
   TASK.md says and answer right away. Use no other
   tools or files, don't read memory, don't post
   anywhere."
5. `python lineup.py picks look3 LRR==LLR` turns the
   answer into new, old or same for each view. Clearly
   more new than old, and the causes of last round gone:
   the round worked. About even: it changed nothing a
   player sees. Read why the old state won a view.
   Never let a lean critic grade, or pick one side for
   the whole map (see Status).
6. Fix the two worst causes together, in one batch.
   Causes, not spots: one often explains five faults.
   Real errors go along.

**For the pass:**

1. `python lineup.py make round5/a ours=... peer-x=...
   peer-y=... top-z=... board-ours=... board-p=...
   board-q=... board-r=...`, each a folder of pictures.
   Copy TASK.md into it. The same again for `round5/b`.
2. One subagent for each: "Read <folder>/TASK.md and do
   exactly what it says. Work only in that folder. Don't
   read memory, don't post anywhere."
3. `python lineup.py score round5/a round5/b`.
4. Not a pass: their critique.md gives the causes for
   the next rounds.

Never tell a critic earlier grades, what you fixed or
which map is yours. Neutral folder names. Same model and
task every time. If critics want to change a look the
person approved, the approved look wins.

**Long threads cost too:** every step reads the whole
thread again. After the greybox, the sample and the
build, or after about 45 steps, write a handover of one
page (map page, style sheet, bar, sets, cameras, open
causes, file paths) and go on in a fresh thread. If you
can't start one, ask for it.

## 9. When rounds stop helping

- The same cause twice in a row, or no clear win for the
  new state: stop polishing. Collect new references for
  that point, change the approach on the sample corner,
  or go back one step (style sheet, greybox).
- After 5 rounds ask the two full critics anyway. Still
  under the bar: never lower it, never call the map
  done. Send ONE card: best pictures, real score against
  the bar, what blocks it, and the options (go on,
  change the idea, take it as it is), with your pick.

## 10. Final approval

Only after a PASS. Send:

- 3 best pictures, 1 from the air, and the board
- the score against the bar, and the finished games'
- the worst fault the critics still see
- one question: approve, or what misses the feel?

A no goes back to step 2 or 5 with the person's words
written down. After a yes on Roblox:
`roblox-model-perf-pass`. If that changes the look, take
the cameras again and compare.

## Noise maps

Good for what nobody designs by hand. They know nothing
about routes, sight lines or story.

| Use noise for | Never for |
|---|---|
| hills between zones | routes, zones, spawns |
| where grass, stones and bushes go | landmarks, houses, cover |
| mixing two ground tones | steps in rock (it draws rings) |
| breaking up straight edges | water level (use height) |

- Octaves (big plus small bumps) alone look the same
  everywhere. Mix soft hills with sharp crests.
- Scatter: keep a minimum distance (Poisson), then thin
  out by a noise map so clearings appear.
- Loose ground: one hue in steps of about 6%.
- Then shape by hand: roads, slopes at walls, rubble.

```python
import numpy as np

def noise(shape, cell, rng):          # one smooth bump every `cell` pixels, 0 to 1
    g = rng.random((shape[0] // cell + 3, shape[1] // cell + 3))
    y, x = np.mgrid[:shape[0], :shape[1]] / cell
    i, j = y.astype(int), x.astype(int)
    u, v = (t**3 * (t * (t * 6 - 15) + 10) for t in (y - i, x - j))
    return (g[i, j] * (1-u) + g[i+1, j] * u) * (1-v) + (g[i, j+1] * (1-u) + g[i+1, j+1] * u) * v

def fbm(shape, cell, rng, octaves=5):               # big bumps plus smaller, weaker ones
    return sum(noise(shape, max(2, cell >> o), rng) * .5**o for o in range(octaves)) / (2 - .5**(octaves - 1))

def hills(grey, keep, high, cell=64, seed=1):
    """grey: greybox heights. keep: 1 on routes, zones and spawns, 0 in the open, blurred in between."""
    rng = np.random.default_rng(seed)
    soft = fbm(grey.shape, cell, rng)
    crest = (1 - abs(2 * fbm(grey.shape, cell, rng) - 1)) ** 2
    rough = np.clip(3 * fbm(grey.shape, cell * 4, rng) - 1, 0, 1)      # rough here, calm there
    return grey + (1 - keep) * high * (soft * (1 - rough) + crest * rough)
```

Roblox can import the result as a heightmap: .png or
.jpg, up to 4096 x 4096, 1 pixel = 1 voxel (4 studs) for
most detail. An 8-bit picture has 256 heights, so land
over 1,024 studs high comes out in steps of more than a
voxel. In Blender, `kitbash-clay-pass` takes it as a
height function.

## Depth maps

Gray pictures of distance: near is white, far is black.

- **Greybox:** render the main views as depth. Three
  clear gray layers, landmark apart from what is behind.
- **Look trials (optional):** give a depth picture of
  the greybox to an image model with depth control. The
  layout stays, the style changes. For ideas, never as
  proof of quality.
- **Finished map:** is the far layer lighter than the
  near one in the screenshots? It was in 70% to 92% of
  the pictures from five of six finished games. If not,
  add haze. It is a warning, not a grade.

The script that renders depth in Blender is in
`design-spec-modeling`. The one that reads depth from a
picture is in `reference-visual-development`.

## TASK.md, for the full critic

```
You are an outside critic of game maps. This folder
holds one folder of pictures per map: A, B, C... Nobody
tells you which games they are or who made them. Ignore
notes about maps in your context. Work only here.
A kind grade costs the owner more than a hard one.
Grade what a player sees, the same way for every map.

1. Make one contact sheet per map, then open every
   picture once at full size. At most 10 crops in all.
2. Grade each map 1 to 10 on each point. First name the
   map that does the point best and the one that does it
   worst, then place the others between them.
   5 = you notice at once that it is unfinished,
   6 = fine but plain, 8 = a good commercial game.
   Not shown in the pictures: null. Never guess.
   - ground: texture, borders, tracks, plants, contact
   - big_shapes: rock, walls, terrain, architecture
   - small_things: houses, props, do they belong there
   - landmark: a thing to steer by, outline and story
   - light: color, shade, near to far, sky
   - edges: starting places, borders, what lies beyond
   - reading: where am I, where to go, what is cover
   - layout: ways, zones and open areas in a wide view
   Don't grade vehicles, characters, effects, menus,
   on-screen signs or file sharpness.
3. Write grades.json: {"A": {"ground": 6, ...}, ...}
4. Write critique.md: the table, the order with one
   reason each, and at most 8 faults per map, worst
   first: picture and pixel box, what a player sees,
   which map here does it better, what to change in
   numbers, and the cause if one explains several.
   Mark it `broken` if something floats, has holes,
   flickers or misses its texture. Invent nothing.
5. If there is a folder boards: which board shows the
   same kind of world as each map? Judge shapes,
   materials, light and mood. Write world.json:
   {"A": 2, ...}, with 0 for none.
Last message: table, order, two worst faults per map.
```

## TASK-LEAN.md, for the lean critic

```
You judge the look of a game map from pictures. You
don't know who made it. Ignore notes about projects in
your context. Read this file and every picture in this
folder in ONE step, then answer. No other tools, no
scripts, no crops.

refs.jpg: finished games. They are the bar.
map-1.jpg, map-2.jpg...: views of the map, numbered.
With 1L and 1R every row shows one view twice, in an
older and a newer state. Which side is newer changes
from row to row. Judge each row for itself.
As given, not to be judged: GIVEN, vehicles,
characters, menus, signs on the screen.

Answer with this only, 300 words at most:
picks: only with L and R. For each view the side that is
  closer to the references, L, R or = for no clear
  difference, and why in at most 8 words
cause 1: what costs this map the most against the
  references, in which pictures, what has to change
cause 2: the next one, the same way
faults: at most five real errors (floating, cut
  through, stretched, flickering), with picture numbers
ready: yes if nothing big is left, else no
```

## lineup.py

```python
"""make OUT ours=DIR peer-NAME=DIR top-NAME=DIR board-ours=DIR board-NAME=DIR ...   a blind folder for one critic
lean OUT refs=DIR now=DIR [old=DIR]   sheets for the lean critic. Old and new need the same file names
picks OUT LR=RLLRR   the lean critic's side for each view, turned into new or old
score OUT OUT2 ...   our map against the bar, in each critic's own grades. The key lies beside OUT, never in it."""
import json, pathlib, random, statistics as st, sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps

def files(d):
    found = [p for p in sorted(pathlib.Path(d).rglob("*")) if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
    assert found, f"no pictures in {d}"
    return found
def frame(p, size, how=ImageOps.fit): return how(Image.open(p).convert("RGB"), size)
def sheet(pics, across, wide, out, names=(), how=ImageOps.fit):
    tall = wide * 9 // 16
    page = Image.new("RGB", (across * wide, -(-len(pics) // across) * tall))
    for i, p in enumerate(pics):
        x, y = i % across * wide, i // across * tall
        page.paste(frame(p, (wide, tall), how), (x, y))
        if names: ImageDraw.Draw(page).text((x + 8, y + 4), names[i], font_size=32, stroke_width=3, stroke_fill="black")
    page.save(out, quality=88)
def burnt(pics):                                       # % of the lower picture that is burnt out to white
    low = [np.asarray(frame(p, (1280, 720)))[288:540] for p in pics]
    return round(float(np.mean([((a >= 243).sum(-1) >= 2).mean() * 100 for a in low])), 2)

def make(out, *sets):
    out, sets = pathlib.Path(out), [s.split("=", 1) for s in sets]
    random.shuffle(sets)                               # no names, no metadata, one size
    maps = [s for s in sets if not s[0].startswith("board-")]
    boards = [s for s in sets if s[0].startswith("board-")]
    counts, key = {name: len(files(d)) for name, d in maps}, {}
    assert len(set(counts.values())) == 1, f"give every map the same number of pictures: {counts}"
    for letter, (name, d) in zip("ABCDEFGH", maps):
        (out / letter).mkdir(parents=True)
        key[letter] = name
        for i, p in enumerate(random.sample(files(d), len(files(d))), 1):
            frame(p, (1280, 720)).save(out / letter / f"{i}.jpg", quality=90)
    for number, (name, d) in enumerate(boards, 1):
        (out / "boards").mkdir(exist_ok=True)
        key[str(number)] = name
        sheet(files(d)[:9], 3, 480, out / "boards" / f"{number}.jpg", how=ImageOps.pad)
    pathlib.Path(f"{out}.key.json").write_text(json.dumps(key))

def lean(out, *sets):
    out, sets = pathlib.Path(out), {n: files(d) for n, d in (s.split("=", 1) for s in sets)}
    now, old = ({p.stem: p for p in sets.get(n, [])} for n in ("now", "old"))
    views = sorted(now.keys() & old.keys() if old else now)
    assert 0 < len(views) <= 8, f"1 to 8 views with the same names in now and old, not {len(views)}"
    sides = [i % 2 for i in range(len(views))]         # critics favor one side: new is left in half of the rows
    random.shuffle(sides)
    pics = [v[name] for name, side in zip(views, sides) for v in ([now, old] if side else [old, now])] if old else list(now.values())
    names = [f"{i}{side}" for i in range(1, len(views) + 1) for side in ("LR" if old else [""])]
    step, wide = (8, 800) if old else (4, 960)
    out.mkdir(parents=True)
    sheet(sets["refs"][:6], 3, 640, out / "refs.jpg")
    for i in range(0, len(pics), step):
        sheet(pics[i:i + step], 2, wide, out / f"map-{i // step + 1}.jpg", names[i:i + step])
    pathlib.Path(f"{out}.key.json").write_text(json.dumps({"new": "".join("RL"[s] for s in sides), "views": views}))
    print("views:", *views, "| burnt out %:", {n: burnt(pics) for n, pics in sets.items()})

def picks(out, sides):                                 # sides: the critic's answer, one of L, R, = for each view
    key = json.loads(pathlib.Path(f"{out}.key.json").read_text())
    assert len(sides) == len(key["new"]), "one letter for each view"
    better = {name: "same" if side == "=" else "new" if side == new else "old" for name, side, new in zip(key["views"], sides, key["new"])}
    print(better, {n: list(better.values()).count(n) for n in ("new", "old", "same")})

def score(*outs):
    edges, weak, worlds = [], [], []
    for out in map(pathlib.Path, outs):
        key = json.loads(pathlib.Path(f"{out}.key.json").read_text())
        raw = json.loads((out / "grades.json").read_text())
        g = {key[k]: {p: v for p, v in points.items() if v is not None} for k, points in raw.items()}
        avg = {n: st.mean(points.values()) for n, points in g.items()}
        peer, top = (max((n for n in g if n.startswith(kind)), key=avg.get) for kind in ("peer", "top"))
        bar = (avg[peer] + avg[top]) / 2                # halfway from the best peer to the best top game
        edges.append(avg["ours"] - bar)
        weak += [p for p, v in g["ours"].items() if v < g[peer].get(p, 0) - 1]
        if (out / "world.json").exists():
            letter = next(k for k, n in key.items() if n == "ours")
            worlds.append(key.get(str(json.loads((out / "world.json").read_text())[letter])) == "board-ours")
        print(out.name, {n: round(a, 1) for n, a in avg.items()}, f"bar {bar:.1f}")
    edge, weak = st.mean(edges), {p for p in weak if weak.count(p) * 2 > len(outs)}
    print(f"ours against the bar {edge:+.2f}, far below the best peer in {weak or 'nothing'}, right world {worlds or 'not asked'}")
    if len(outs) < 2: print("ONE CRITIC: a working round, never a pass")
    elif edge >= 0 and not weak and all(worlds): print("PASS, if no critic marked anything of ours `broken`")
    elif edge > -.35 and len(outs) == 2: print("CLOSE: ask a third critic, then score all three")
    else: print("NOT YET")

{"make": make, "lean": lean, "picks": picks, "score": score}[sys.argv[1]](*sys.argv[2:])
```

## Output

- Map page, style sheet, boards with links
- Greybox table: zone, seven checks, travel seconds
- Walk list: issue, place, fixed or not
- Rounds: score against the bar, causes, what changed
- What was not tested

## Status

- The loop (blind critics, fix causes, repeat) took one
  Roblox arena through 19 rounds to approval.
- The bar was tested with 4 blind critics: the approved
  arena came out 0.07 under it on average (+0.15 and
  -0.30 per pair), a map the person had turned down 0.8
  under it. So it asks for about the approved quality.
  Single critics gave the same arena 6.4 to 7.1.
- Steps 0 to 3 ran once from two titles alone (Nano
  Machine + Made in Abyss): 12 stills on 2 boards, a map
  page and 18 pictures for the bar, in 9 minutes.
- The top game moves the bar: with a photoreal one
  (Black Myth: Wukong, 8.9) the same arena was 0.5 under
  it, with Crossout and World of Tanks (8.0 to 8.4) level.
- Lean critic, 7 runs on Sonnet 5.6: 70,300 to 71,200
  tokens and 9 to 16 seconds each. An empty agent alone
  takes 49,249, a full critic took 153,345.
  - Old state left and new state right on the whole
    sheet, or the other way round: it chose the RIGHT
    side 4 of 4 times, wrong twice. So `lean` mixes the
    sides from row to row.
  - Mixed, one run each: new beat old 7 to 0 and 7 to 1
    where full critics saw +1.5 and +1.25, and 5 to 1
    where they saw +0.2 and the person approved the new
    one.
  - Its grades were up to 1.1 off on five known sets.
- Not measured: what a whole map costs this way.
- Board match, one critic: the arena went to the right
  one of 3 boards.
- Nobody has built a whole map from titles with this
  version yet.

## Sources

- Stages: @luxite7 (TikTok), "Building a GOOD Roblox map"
- Noise: redblobgames.com/maps/terrain-from-noise;
  F. K. Musgrave, "Procedural Fractal Terrains"
- Noise first, then hand work: 80.lv, "Procedural
  Technology in Ghost Recon Wildlands"
- Heightmap import: create.roblox.com/docs/parts/terrain
- Depth control: docs.comfy.org, depth ControlNet
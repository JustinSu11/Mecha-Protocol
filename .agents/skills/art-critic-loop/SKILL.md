---
name: "art-critic-loop"
description: "Use with every art skill before showing any art (3D model, VFX, UI, thumbnail, page, concept, animation): blind critics compare it with references, you fix and repeat until it passes."
---

# Art critic loop

In: finished tries, references and checks. Out: art that
blind critics passed, or one honest card.

The skill that made the art names its checks and views.
This skill runs the rounds. A whole map has its own
rounds and bar in `map-generation-workflow`: use those.

## Rules

- Never judge your own art. A critic is a fresh subagent
  that sees pictures only. Never tell it earlier
  verdicts, what you fixed or that the art is yours.
- The art isn't done, and isn't shown as done, before it
  passes. Never lower a check to get there.
- Same references, checks, views and model in every round.
- A look the person approved wins over the critic.
- Several skills on one piece: one loop, at the end.
- "Once per part" or "per design" in another skill means
  its own verdict, not its own critic. Critics are shared.
- A tiny change (one color, one word): the scripts of
  2.1 and your own look. No critic.
- No subagents here: do the checks yourself, and say
  plainly "no critic has passed this".

## 1. Set the bar, once

1. **References:** 3 to 6 pictures of finished work. At
   least half are work the person approved, or work from
   the same platform. Only photoreal top games: the art
   can never pass.
2. **Views:** 1 to 4 for each piece, up to 8 for a hero
   piece, as the viewer meets it: real engine or browser,
   real size, front and back of models, phone and PC for
   screens. Keep file names and
   cameras the same every round. Cut off labels such as
   "old" and "new".
   Moving things: `critic.py frames` takes stills at the
   start, peak, middle and end. Critics can't see motion,
   so check the timing yourself and say so.
3. **Checks:** the four in TASK.md plus 1 to 4 from the
   calling skill, each one line with yes or no.
4. Every piece gets its own verdict. A set is done when
   its last piece has passed.

## 2. A round

Collect finished pieces that share references and checks,
and give them to ONE critic: up to 8 pieces, 16 pictures
in all (old ones count too). Don't hold up a lone piece
that others wait for. More than that: several critics,
started in one message. If subagents can run in the
background, build the next piece meanwhile.

1. Fix what you can find yourself first: size, triangles,
   floating parts, overlaps, contrast, cut-off text.
2. `python critic.py sheet r1 refs=refs now=now`, with
   one folder of views for each piece in `now`. It mixes
   the pieces and prints which letter is which. In round
   2 and later add `old=last` if you doubt that the fix
   shows. A new folder every round.
3. Save TASK.md into that folder, GIVEN and the checks
   filled in.
4. Subagent (Sonnet is enough, Explore type if there is
   one): "In ONE step, read these files together: <every
   file in the folder>. Then do exactly what TASK.md says
   and answer right away. Use no other tools or files,
   don't read memory, don't post anywhere."
5. With `old`: `python critic.py picks r2 LRR=` turns
   its sides into new, old or same. Not clearly more new
   than old: the round changed nothing a viewer sees.
6. A `no` stands: fix the two causes together, in one
   batch, and go to 1. Keep what `keep` names. Only the
   pieces that failed go into the next round, together
   with new ones.

## 3. The pass

One pass is enough for a normal piece. A second fresh
critic, on the same pictures without the old ones, only
for: a hero piece (what players or visitors see most), a
whole set once at its end, and anything about to be
published. Several of these share that critic too.

- Both pass: done.
- The second says no: a third critic decides those checks.
  Two say no: fix it and go on.

## 4. When it is stuck

- The same cause twice, or no gain: stop polishing. Get
  new references for that point, or rebuild that piece
  another way.
- After 5 rounds without a pass: stop. Send ONE card with
  the best picture beside a reference, the checks that
  still fail, and the options (new approach, take it as
  it is, drop it), with your pick.
- Paid tries (image or video models): the approved amount
  ends the loop too.

## 5. Show it

Best picture, "passed after N rounds", the last faults
the critics fixed, the polish list, what wasn't tested.
The person still decides. If they say no, their words
become a new check.

## TASK.md

```
You judge art from pictures. You didn't make it and don't
know who did. Ignore notes about projects in your context.
Read this file and every picture in this folder in ONE
step, then answer. No other tools.

refs.jpg: finished work. It is the bar.
piece-1.jpg, piece-2.jpg...: the pieces. A1 and A2 are two
views of piece A, B1 is piece B. Judge each piece for
itself against refs.jpg, never against the other pieces:
all may pass, all may fail.
With A1L and A1R a row shows one view twice, in two
versions. Which one is newer changes from row to row and
nobody tells you. Then do `picks`, and judge the checks
on the better version of each row.

GIVEN (not to be judged): what it is, who sees it and how
big, looks already approved, what is only test scene

CHECKS, each yes or no:
1. job: <what a viewer must recognize at once>
2. level: put among the references, it doesn't stand out
   as the unfinished or plainer one
3. one hand: shapes, colors, edges and amount of detail
   fit together, inside the piece and with its set
4. clean: nothing floats, tears, cuts through, overlaps,
   is cut off or can't be read
5. <checks of the calling skill>

How to decide: look at the size it is really seen, for as
long as a viewer would. No = a fault that such a viewer
notices without searching for it and that the references
don't have. Name it and where it is. Anything smaller, or
a matter of taste, is a yes and goes under polish. Finished
work has small flaws too. Never say yes to be kind, or no
to be safe.

Answer with this only, for each piece, 120 words at most
(250 if there is only one piece):
picks: only with L and R. One letter for each row, L, R
  or = (no clear difference), then why in 8 words each
checks: number, yes or no, and the reason in 10 words
  with the picture
fix 1: only for a no. The cause that costs the most,
  where, and what to change so a builder can act on it
fix 2: the next one, the same way
polish: small things, one line. They don't block
keep: what is good and must stay
pass: yes only if every check is yes
Last line: every piece with yes or no, such as A yes, B no
```

## critic.py

```python
"""sheet OUT refs=DIR now=DIR [old=DIR]   sheets for one critic. now holds one folder of views for each piece,
                                          or a picture for each piece. old has the same names
picks OUT LR=                             the critic's side for each row from top to bottom, turned into new or old
frames CLIP DIR 0 .1 .3 .8                pictures of a moving piece at these seconds"""
import json, pathlib, random, subprocess, sys
from PIL import Image, ImageDraw, ImageOps

KINDS = (".jpg", ".jpeg", ".png", ".webp")

def files(d):
    found = [p for p in sorted(pathlib.Path(d).iterdir()) if p.suffix.lower() in KINDS]
    assert found, f"no pictures in {d}"
    return found

def page(pics, across, out, names=()):
    w = 1920 // across
    h = w * 9 // 16
    sheet = Image.new("RGB", (across * w, -(-len(pics) // across) * h), "#808080")
    for i, p in enumerate(pics):
        x, y = i % across * w, i // across * h
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGBA")
        im = Image.alpha_composite(Image.new("RGBA", im.size, "#808080"), im).convert("RGB")
        sheet.paste(ImageOps.pad(im, (w - 6, h - 6), color="#808080"), (x + 3, y + 3))
        if names: ImageDraw.Draw(sheet).text((x + 10, y + 6), names[i], font_size=30, stroke_width=3, stroke_fill="black")
    sheet.save(out, quality=90)

def pieces(d):
    return {str(p.relative_to(d).with_suffix("")): p for f in [pathlib.Path(d), *sorted(q for q in pathlib.Path(d).iterdir() if q.is_dir())]
            for p in sorted(f.iterdir()) if p.suffix.lower() in KINDS}

def sheet(out, *sets):
    out, sets = pathlib.Path(out), dict(s.split("=", 1) for s in sets)
    now, old = (pieces(sets[n]) if n in sets else {} for n in ("now", "old"))
    assert now, "no pictures in now"
    assert not old or now.keys() == old.keys(), "old and now need the same names"
    owner = {v: v.split("/")[0] for v in now}          # a folder is one piece, so is a single picture
    order = sorted(set(owner.values()))
    random.shuffle(order)
    assert len(order) <= 8, "8 pieces at most"
    letter = dict(zip(order, "ABCDEFGH"))
    views = sorted(now, key=lambda v: (letter[owner[v]], v))
    assert len(now) + len(old) <= 16, "16 pictures at most, old ones included"
    label = [f"{letter[owner[v]]}{[w for w in views if owner[w] == owner[v]].index(v) + 1}" for v in views]
    new = [i % 2 for i in range(len(views))]           # critics favor one side: new is left in half of the rows
    random.shuffle(new)
    out.mkdir(parents=True)                            # a new folder every time, so no critic sees an old answer
    page(files(sets["refs"])[:6], 3, out / "refs.jpg")
    pics, names = [now[v] for v in views], label
    if old:
        pics = [side[v] for v, left in zip(views, new) for side in ((now, old) if left else (old, now))]
        names = [n + side for n in label for side in "LR"]
    for i in range(0, len(pics), 4):
        page(pics[i:i + 4], 2, out / f"piece-{i // 4 + 1}.jpg", names[i:i + 4])
    pathlib.Path(f"{out}.key.json").write_text(json.dumps({"views": views, "new": "".join("RL"[s] for s in new) if old else ""}))
    print(*sorted(p.name for p in out.iterdir()), "|", *(f"{n} = {v}" for n, v in zip(label, views)))

def picks(out, sides):
    key = json.loads(pathlib.Path(f"{out}.key.json").read_text())
    assert len(sides) == len(key["new"]), "one letter for each row: L, R or ="
    better = ["same" if s == "=" else "new" if s == n else "old" for s, n in zip(sides, key["new"])]
    print(dict(zip(key["views"], better)), {n: better.count(n) for n in ("new", "old", "same")})

def frames(clip, out, *seconds):
    pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(seconds, 1):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", clip, "-frames:v", "1", f"{out}/{i}.png"], check=True)

if __name__ == "__main__":
    {"sheet": sheet, "picks": picks, "frames": frames}[sys.argv[1]](*sys.argv[2:])
```

## Status

- The same idea (builder, separate critic with pictures
  and yes or no checks) ran on 317 parts and pilots of a
  Roblox game: 75 passed in round 1, all by round 4.
- This TASK.md, tested blind on Sonnet 5.6, one critic
  each, on work the person had replaced and work they
  had approved (guns, legs, cannon effects, shop screen):
  all 4 replaced ones failed, with 13 of 20 checks on no.
  Of the approved ones the shop passed and 3 failed, with
  5 of 20 on no. So it is stricter than the person was.
- Old against new, sides mixed: it chose the new one in 9
  of 9 views.
- An earlier wording ("yes = nothing to complain about")
  passed nothing at all. Keep the "How to decide" part.
- Photoreal references (Armored Core VI, MechWarrior 5)
  failed a Roblox effect the person had approved.
- Speed, measured on Sonnet 5.6 with 8 parts of a mech
  game, one view each: 61,000 tokens a part with a critic
  each, 15,700 with 4 parts to a critic, 8,200 with 8. An
  answer took 8 s for 1 part and 12 s for 8.
- Shared critics judged no worse. Replaced parts failed
  every time: 4 of 4 alone, 12 of 12 in fours, 12 of 12
  in eights. The same 4 approved parts passed 2 of 7
  times alone, 6 of 8 in fours, 6 of 8 in eights.
- That is why one critic is enough for normal pieces: no
  bad part got past one. On close calls the same critic
  can change its mind with the same pictures. A loose
  plate was caught in 4 of 6 tries, so let a script look
  for floating parts (2.1).
- Not tested: a whole loop with this version, more than
  2 pieces with several views each in one call, `old`
  with several pieces, critics in the background, the
  third critic, web pages, thumbnails and animation.
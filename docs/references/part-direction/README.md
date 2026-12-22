# Part direction guide

**One strong idea, built into the machine. Alive, but calm.**

Justin asked for this on 2026-12-22: "i want a way to articulate the direction and quality i want in these parts and future parts". The [page with moving clips](https://claude.ai/artifact/RDcDPvxpP7ZN2QYThzzzn6) also writes feedback and briefs to copy. It is private to Justin until he shares it, so everything you need is here too.

Quotes are Justin's words from 2026-12-22. The seven words, their scales, the check and the brief are Claude's reading of them.

## Seven words to steer with

Turned down on the left, loved on the right. Use the words in the tables in feedback and critiques, such as "core is dull".

### Idea

You can say it in one sentence, and you still see what the part is.

![The cannon with three bells, and the flak gun with a storm in a glass ball](idea.jpg)

Left: "3 bells is kind of eh". Right: "This is perfect".

| Weak | **Clear** | Hides the part |
| --- | --- | --- |
| Nothing to remember | One idea, and the part still reads | You can't tell what it is |

### Job

What it's made of could really do what the part does: fire, push, roll or block.

![The cannon with a barrel made of a marble column, and the thruster that burns a dying star](job.jpg)

Left: "Shooting projectiles out of a column is silly". Justin picked this cannon over the other take, but without the column. Right: "Looks good".

| Wrong object | **Makes sense** | Not for a mech |
| --- | --- | --- |
| It could never do that | You believe it works | Looks handheld, or like decoration |

The theme can still be wild. Put it in the light, the bands and the details, and keep the working piece real: a barrel, a nozzle, a wheel. Justin said the same about shotguns that "look like it needs to be held" and armor plates that "look more like decorations".

### One piece

The effect comes out of the model. Neither looks finished without the other.

![A mech covered in blue flames, and the meteor arm with white-hot knuckles](piece.jpg)

Left: "a little too much". Right: "This is perfect".

| Stuck on | **Grown in** | Covers it |
| --- | --- | --- |
| Just a glow on a model | The light has a source on the part | The effect hides the shape |

### Core

The heart of the part looks alive and shows what powers it.

![The first core of the dragon EMP, and the new one with light bending around it](core.jpg)

Left: "very dull looking". Right: "looks good".

| Dull | **Alive** | Blinding |
| --- | --- | --- |
| A flat ball or a lamp | You want to look into it | Only white is left |

### Movement

It breathes, floats or flickers in one quiet loop. A big moment only plays when it means something, like the mirror that breaks when its shield goes down.

![The first clockwork ram plate, and the calm one](move.jpg)

Left: "cutscene quality", because it winds up, slams and rewinds. Right: the gears tick once a second. "Looks good".

| Frozen | **Calm** | Cutscene |
| --- | --- | --- |
| Nothing lives | One slow loop | Build-up, burst, story |

### Grandeur

It looks worth its rarity from across the arena, not only up close.

![The first Event Horizon railgun, and the new one with a broken ring of armor](grand.jpg)

Left: "needs to be even grander". Right: "This is perfect".

| Plain | **Worth it** | Overloaded |
| --- | --- | --- |
| Looks a rarity too low | You see why it costs that | Everything shouts |

### Any spot

It makes sense on the side, on top and underneath a mech.

![The first Heaven's Gate shield, and the round one on four sides of a block](spot.jpg)

Left: "i want to avoid hat pieces". Right: "This is perfect".

| Hat piece | **Fits anywhere** | Shapeless |
| --- | --- | --- |
| Only works on top | It has no wrong side | It fits, but has no character |

## What each rarity adds

The steps are in [New parts from scratch](../../DESIGN.md#new-parts-from-scratch). Good examples of them: Blood Throne machine gun (7), Glacier leg (8), Hurricane thruster (9), Ashfall mortar (10), Heaven's Gate shield (11) and the volcano wheel (12). They are in [the parts so far](../new-parts/README.md) and [the Forbidden benchmarks](../forbidden-quality/README.md).

A good idea can outgrow its rarity. Justin moved the owl drone from 7 to 10 and the phoenix egg repair beam from 9 to 12.

## The check before Justin sees a part

Every answer has to be yes. If one is no, fix the part first.

1. Can you say its idea in one sentence?
2. As a black outline with no effects, can someone still name the part type?
3. Could the thing it is made of really do this job, mounted on a mech?
4. With the glow covered, is the idea still there? With the effect on, can you still see the whole shape?
5. Is the core alive, and does the effect show what the part does?
6. Watch it for ten seconds. Is it one calm loop, with no build-up and no burst?
7. Shown mounted on a mech, on every side where it can go: does it look right, with no obvious top?
8. Next to a loved part of the same rarity, does it hold up?
9. In plain grey next to other parts of its type, is it impossible to mix up?
10. Was it made from real references, not from our older parts?
11. Is the game version as good as the approved preview, from the same camera?

**Tested on older verdicts:** Claude held the check against seven earlier rejections that the guide wasn't built from and where Justin gave a reason: the gunpowder turret launcher, the shotguns that looked like cannons, the God launcher that looked like autocannons, the scattergun made to be held, the armor plates that looked like decorations, the first four-legged legs and the first two-legged legs. It caught six. It missed the two-legged legs, which looked like the four-legged ones made straight, so question 9 was added. Question 3 came later the same day, from the cannon with the column barrel, because no other question asks about it. It can't catch a part that Justin simply doesn't like.

## The brief for a new part

Three answers are enough: the part, its rarity and the idea. The rest is the same every time.

```text
New part: [type], rarity [number and name]
Idea: [one sentence]
Also: [anything it must have or avoid, or leave this line out]
This rarity: [what the step adds]
Effect: comes out of the model and shows what the part does. The core is alive. One calm loop, no build-up, no burst, unless a big moment means something.
Shape: reads as its part type first, is made of something that could really do that job, and looks right at every spot where it can go.
Make it from scratch with real references. Pass every point of the check in docs/references/part-direction, then show a video of it up close and on a mech.
```

An example for a part that doesn't exist: a hover pad at 10 Extinction. "A deep-sea vent: black rock around a glowing crack, and the mech rides on the hot shimmering water that comes out." The glowing crack is the core, the water is both the calm movement and the thing that lifts the mech, and the rock floating off the crack is what grade 10 adds.

**What to answer before you build** (the maker, not Justin): where the core is and what is inside it, what moves in the loop, what the black outline looks like, and which real references you use.

**Tips from the parts that landed** (Claude's reading): put something inside the core, such as a storm or a sleeping bird. Let the light come from inside and keep the surfaces dark, because washed-out color looks cheap. Build the outline from many real details, such as single feathers.

## Keeping it current

Change this guide only when the direction changes, not after every verdict. Verdicts on single parts go into [the list of parts](../new-parts/README.md). If a newer verdict disagrees with a picture here, the newer verdict wins, and the picture gets swapped.

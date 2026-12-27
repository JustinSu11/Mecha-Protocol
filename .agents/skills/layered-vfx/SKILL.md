---
name: "layered-vfx"
description: "Build or review a game visual effect (Roblox VFX, hits, explosions, beams, abilities) as 8 layers so it doesn't look flat. Use when making or critiquing any effect."
---

# Layered VFX

An effect made as one picture looks flat. Build it from 8 layers, each its own emitter, beam, mesh or light.

## The 8 layers
1. **Peak / core:** the brightest, smallest point. Where the eye lands.
2. **Form / body:** the main shape and color of the effect.
3. **Dark twin / backdrop:** a darker copy behind the body so it reads against bright backgrounds.
4. **Motion / direction:** streaks, trails or stretch that show where it is going.
5. **Contact with the world:** what it does where it touches something: ground ring, scorch, dust, sparks.
6. **Debris and small details:** bits, embers, shards.
7. **Tail / dissipate:** how it fades out: smoke, fading sparks. Never just vanish.
8. **Light:** a light that brightens nearby surfaces, timed to the core.

## How to use it
1. Write one line per layer before building: what it is, color, size, lifetime.
2. Build layers in order 1 to 8. Play the effect after each one.
3. Stagger timing: core first and shortest, tail last and longest.
4. Small effects may skip a layer. Write down which one and why.

## Review checklist
- All 8 layers present, or the missing one is on purpose.
- Readable on a bright and on a dark background (layer 3).
- You can tell its direction from a still frame (layer 4).
- It leaves a mark or reaction where it touches (layer 5).
- It fades, it doesn't pop off (layer 7).
- Nearby surfaces light up (layer 8).
- Particle count fits the platform budget (phones first on Roblox).

## Critic rounds, until it passes
The checklist is your own look. Then run `art-critic-loop` and show the effect only after it passes.
- **References:** 3 to 6 stills of finished effects of the same kind, at least half from the same platform or approved by the person.
- **Views:** start, peak, middle and fade, on a dark and on a bright background, at the real distance.
- **Checks to add:** `job`: a still shows what the effect does and how strong it is. `layers`: core, body, dark behind it, contact, debris and light are there, and it fades. `calm`: it doesn't hide the character or the target.

Skill not installed: a fresh subagent that sees only the pictures and references answers these checks with yes or no. Fix, repeat, and let a second one confirm the pass.
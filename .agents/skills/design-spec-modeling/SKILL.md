---
name: "design-spec-modeling"
description: "Turn a 3D asset idea into reference images, a precise written spec, then a one-prompt Blender build (Design Spec Method). Use for Roblox or other game 3D models."
---

# Design Spec Method

Goal: one-shot a good 3D model by giving the modeler numbers, not vibes.

This runs for every model, including quick concepts and side-by-side comparisons, and always together with `detail-pass-part-modeling`: this skill makes the pictures and the spec, and that one builds and details from them.

## Step 1: Generate references
Start from real stills: `reference-visual-development`
gives the shapes, colors and "must have" traits. For a
map, `map-generation-workflow` also gives the box size
and the style sheet. Don't choose a new style here.

Make 3 images of ONE asset:
- Hero image (finished look, 3/4 view)
- Turnaround (front, side, back)
- Exploded diagram (every part pulled apart and labeled)

No image generator? Block the asset out in code with each piece in a named group, then render the hero, the turnaround and the exploded diagram from that blockout (method in `detail-pass-part-modeling`, section 7). Say that the pictures came from a blockout.

## Step 2: Turn the pictures into a spec
Give the images to a vision model with this prompt:

> Here are reference images of ONE [thing] for my [game] (hero, turnaround, exploded diagram). Write a build spec a 3D modeler can follow, in markdown:
> 1. Overview: one paragraph.
> 2. Proportions: length, height, width; each part as a % of total length.
> 3. Parts: back to front, with shape, size, how it attaches, and exact counts.
> 4. Colours: hex code for every material and every glow.
> 5. Glow parts: what lights up and how bright.
> 6. Moving parts: what pivots, slides or animates.
> 7. Conflicts: where the images disagree; trust the hero.
> Plain, precise, no fluff.

Check the spec: every number present, nothing guessed.

**Depth map (helps with overlapping parts):** also give the
model a depth picture of the hero image, made with the
script in `reference-visual-development`. It shows which
part sits in front and which is set back. It gives order
only. Sizes come from the turnaround.

## Step 3: Build from the spec
Hand the spec to the modeling agent in one prompt. It edits the `.blend` file directly with a Python (`bpy`) script and never uses Blender MCP, even if that server is connected:

1. Write one build script that opens the `.blend` (or starts an empty one), makes the changes and saves the `.blend`.
2. Run it without a window: `blender --background model.blend --python build.py`. No Blender installed: `pip install bpy`, then run the script with Python, opening with `bpy.ops.wm.open_mainfile` and saving with `bpy.ops.wm.save_as_mainfile`.
3. Before changing an existing `.blend`, copy it. Don't save over a file that is open in a Blender window.
4. Keep the script next to the `.blend`, so every round is repeatable.

Add project limits:
- Size in studs and pivot location
- Triangle budget
- Separate meshes per material or paint channel
- Export format and transforms (e.g. .glb, scale 1)

## Step 4: Verify
Render front, side, 3/4 and wireframe from the saved `.blend`, with a script and not through Blender MCP. Compare to the hero image and the spec. Send back only targeted fixes, max 3 per round.

Then compare depth: render the build from the hero's
camera with `depth()` and put it beside the depth picture
of the hero. Parts that are gray in one and white in the
other sit too deep or too far out. A front that is all
one gray is too flat: it needs layers.

```python
import bpy
def depth(path, near, far):
    """Render the scene camera as a depth picture: near = white, far = black. Restores everything."""
    s, layer = bpy.context.scene, bpy.context.view_layer
    m = bpy.data.materials.new("depth")
    m.use_nodes = True
    n, link = m.node_tree.nodes, m.node_tree.links.new
    n.clear()
    cam, scale, glow, out = (n.new("ShaderNode" + t) for t in ("CameraData", "MapRange", "Emission", "OutputMaterial"))
    for name, v in {"From Min": near, "From Max": far, "To Min": 1, "To Max": 0}.items():
        scale.inputs[name].default_value = v
    link(cam.outputs["View Z Depth"], scale.inputs["Value"])
    link(scale.outputs["Result"], glow.inputs["Color"])
    link(glow.outputs["Emission"], out.inputs["Surface"])
    old = layer.material_override, s.view_settings.view_transform, s.render.filepath, s.world
    layer.material_override, s.view_settings.view_transform, s.render.filepath, s.world = m, "Raw", path, None
    bpy.ops.render.render(write_still=True)
    layer.material_override, s.view_settings.view_transform, s.render.filepath, s.world = old
```

`near` and `far` are distances from the camera, just
before and just behind the model.

## Step 5: Critic rounds, until it passes
Your own comparison doesn't count as a pass. Run
`art-critic-loop` once per model, together with
`detail-pass-part-modeling` (its section 6 has the views
and checks), and add one check: `spec`: shape,
proportions and part counts match the hero image and the
spec. Hand over only after it passes. A model for a map
is judged in the map by `map-generation-workflow`, so
skip this step there.

Hand over one spec sheet per model: labeled exploded diagram on top, turnaround below, spec beside it.
"""The wrecks' own picture sheet on their meshes, tinted with each mesh's paint, as SurfaceAppearance does in the game."""

import sys, bpy

import folders

import wrecks as W


def lin(code):
    c = [int(code[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)


_made = {}


def paint_material(name, finish=None, sector=None):
    """finish(nodes, links, color, rough, normal) may add haze. Without it: a plain Principled. The crowd wears the color of its
    `sector`."""
    key = name + (sector or "")
    if key in _made:
        return _made[key]
    m = bpy.data.materials.new("paint_" + name)
    m.use_nodes = True
    t = m.node_tree
    n, l = t.nodes, t.links
    n.clear()
    if name in ("crowd", "fans", "screen"):  # pictures of their own: the crowd repeats and is rough; the screen glows
        b = n.new("ShaderNodeBsdfPrincipled")
        b.inputs["Roughness"].default_value = 1
        b.inputs["Specular IOR Level"].default_value = 0
        if name != "screen":
            x = n.new("ShaderNodeTexImage")
            x.image = bpy.data.images.load(str(folders.OUT / "tex/crowd.png"), check_existing=True)
            x.image.alpha_mode = "CHANNEL_PACKED"
            x.extension = "REPEAT"
            # Most people wear the color of their sector, and its alpha says who.
            tint = n.new("ShaderNodeMix")
            tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
            tint.inputs[7].default_value = lin(sector or "#5D80B8")
            l.new(x.outputs[1], tint.inputs[0])
            l.new(x.outputs[0], tint.inputs[6])
            l.new(tint.outputs[2], b.inputs["Base Color"])
        else:  # a stand-in for the live picture: bright patches over the glass's own 0 to 1
            uv = n.new("ShaderNodeTexCoord")
            x = n.new("ShaderNodeTexNoise")
            x.inputs["Scale"].default_value = 3.5
            l.new(uv.outputs["UV"], x.inputs["Vector"])
            r = n.new("ShaderNodeValToRGB")
            e = r.color_ramp.elements
            e[0].position, e[0].color = 0.4, (0.02, 0.18, 0.35, 1)
            e[1].position, e[1].color = 0.6, (1, 0.45, 0.05, 1)
            r.color_ramp.elements.new(0.5).color = (0.1, 0.75, 0.8, 1)
            l.new(x.outputs[0], r.inputs[0])
            b.inputs["Base Color"].default_value = (0, 0, 0, 1)
            b.inputs["Emission Strength"].default_value = 1.1
            l.new(r.outputs[0], b.inputs["Emission Color"])
        o = n.new("ShaderNodeOutputMaterial")
        l.new(finish(t, b.outputs[0]) if finish else b.outputs[0], o.inputs[0])
        _made[key] = m
        return m

    def tex(f, data=False):
        x = n.new("ShaderNodeTexImage")
        x.image = bpy.data.images.load(str(folders.OUT / f"tex/wreck_{f}.png"), check_existing=True)
        x.image.alpha_mode = "CHANNEL_PACKED"
        if data:
            x.image.colorspace_settings.name = "Non-Color"
        return x

    if name.startswith("auto_"):  # the crushed cars have a sheet of their own, without pictures for rough and metal
        return cars_material(name, m, finish)
    c = tex("color")
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    l.new(c.outputs[1], mix.inputs[0])
    l.new(c.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = lin(W.PAINT[name])
    r, k = tex("rough", True), tex("normal", True)
    nm = n.new("ShaderNodeNormalMap")
    l.new(k.outputs[0], nm.inputs["Color"])
    met = tex("metal", True)
    b = n.new("ShaderNodeBsdfPrincipled")
    l.new(mix.outputs[2], b.inputs["Base Color"])
    l.new(r.outputs[0], b.inputs["Roughness"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    s = n.new("ShaderNodeMath")
    s.operation = "MULTIPLY"
    s.inputs[1].default_value = 0.5
    l.new(met.outputs[0], s.inputs[0])
    l.new(s.outputs[0], b.inputs["Metallic"])
    o = n.new("ShaderNodeOutputMaterial")
    l.new(finish(t, b.outputs[0]) if finish else b.outputs[0], o.inputs[0])
    _made[key] = m
    return m


def cars_material(name, m, finish):
    """The same for a crushed car, which shows cars_color.png and cars_normal.png."""
    n, l = m.node_tree.nodes, m.node_tree.links
    color, normal, mix = n.new("ShaderNodeTexImage"), n.new("ShaderNodeTexImage"), n.new("ShaderNodeMix")
    for node, file in ((color, "color"), (normal, "normal")):
        node.image = bpy.data.images.load(str(folders.OUT / f"tex/cars_{file}.png"), check_existing=True)
    color.image.alpha_mode = "CHANNEL_PACKED"
    normal.image.colorspace_settings.name = "Non-Color"
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[7].default_value = lin(W.PAINT[name])
    l.new(color.outputs[1], mix.inputs[0])
    l.new(color.outputs[0], mix.inputs[6])
    bumps, b, o = n.new("ShaderNodeNormalMap"), n.new("ShaderNodeBsdfPrincipled"), n.new("ShaderNodeOutputMaterial")
    l.new(normal.outputs[0], bumps.inputs["Color"])
    l.new(mix.outputs[2], b.inputs["Base Color"])
    l.new(bumps.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.8
    l.new(finish(m.node_tree, b.outputs[0]) if finish else b.outputs[0], o.inputs[0])
    _made[name] = m
    return m


def place(wreck, frame, finish=None, own=None):
    """own(paint) may give another material for some paints, such as the map's rock."""
    for paint, things in wreck.objects().items():
        for t in things:
            t.data.materials.append((own and own(paint)) or paint_material(paint, finish))
            t.matrix_world = frame @ t.matrix_world

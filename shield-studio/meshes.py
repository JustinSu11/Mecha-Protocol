"""Everything the test place needs to show the meshes before they are uploaded: python -I shield-studio/meshes.py
Writes shield-studio/files/*.mesh for a folder of Studio, and shield-studio/meshes.rbxmx with a MeshPart for each."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "models", "fx"))
import shield as S
A = "rbxasset://textures/mecha-shield-test/"; OUT = os.path.join(HERE, "files"); os.makedirs(OUT, exist_ok=True)
meshes = dict(ShieldBall=S.ball(), ShieldTile=S.tile())
items = ""
for i, (name, m) in enumerate(meshes.items()):
    p = np.array(m.points); size = p.max(0) - p.min(0); S.write_mesh(os.path.join(OUT, name + ".mesh"), m); print(name, len(m.faces), size.round(3))
    v = lambda k: f'<Vector3 name="{k}">' + "".join(f"<{a}>{x}</{a}>" for a, x in zip("XYZ", size)) + "</Vector3>"
    items += f'<Item class="MeshPart" referent="M{i}"><Properties><string name="Name">{name}</string><bool name="Anchored">false</bool><bool name="CanCollide">false</bool><bool name="CanTouch">false</bool><bool name="CanQuery">false</bool><bool name="CastShadow">false</bool><bool name="Massless">true</bool><Content name="MeshId"><url>{A}{name}.mesh</url></Content>{v("InitialSize")}{v("size")}<token name="CollisionFidelity">2</token><token name="RenderFidelity">1</token></Properties></Item>'
open(os.path.join(HERE, "meshes.rbxmx"), "w").write(f'<roblox version="4">{items}</roblox>')

"""Writes balls.rbxlx: each try of a glowing honeycomb ball around a stand-in mech, in the light of the game's Clear sky."""
import json, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(HERE + "/sizes.json")); A = "rbxasset://textures/mecha-ball-test/"
n = [0]; FF, NEON, SMOOTH, GLASS, SAND, ROCK, CONCRETE = 1584, 288, 272, 1568, 1280, 896, 816
def ref(): n[0] += 1; return f"R{n[0]}"
def v3(k, v): return f'<Vector3 name="{k}"><X>{v[0]}</X><Y>{v[1]}</Y><Z>{v[2]}</Z></Vector3>'
def cf(p, yaw=0, tilt=0):
    a, b = math.radians(yaw), math.radians(tilt); c, s, d, e = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    m = [c, s * e, s * d, 0, d, -e, -s, c * e, c * d]; return '<CoordinateFrame name="CFrame">' + "".join(f"<{k}>{x}</{k}>" for k, x in zip("X Y Z R00 R01 R02 R10 R11 R12 R20 R21 R22".split(), [*p, *m])) + "</CoordinateFrame>"
def part(name, p, size, color, mat=SMOOTH, clear=0., mesh=None, tex=None, yaw=0, tilt=0, kids="", shadow=True, two=False):
    c = 0xFF000000 | color[0] << 16 | color[1] << 8 | color[2]; own = "" if not mesh else f'<Content name="MeshId"><url>{A}{mesh}.mesh</url></Content>' + (f'<Content name="TextureID"><url>{A}{tex}.png</url></Content>' if tex else "") + v3("InitialSize", S[mesh]) + f'<token name="CollisionFidelity">2</token><token name="RenderFidelity">1</token><bool name="DoubleSided">{"true" if two else "false"}</bool>'
    return f'<Item class="{"MeshPart" if mesh else "Part"}" referent="{ref()}"><Properties><string name="Name">{name}</string><bool name="Anchored">true</bool><bool name="CanCollide">false</bool><bool name="CastShadow">{"true" if shadow else "false"}</bool><Color3uint8 name="Color3uint8">{c}</Color3uint8><token name="Material">{mat}</token><float name="Transparency">{clear}</float>{cf(p, yaw, tilt)}{v3("size", size)}{own}</Properties>{kids}</Item>'
def skin(color=None, glow=None, strong=1., mode=1, tint=(255, 255, 255)):
    q = f'<Content name="ColorMapContent"><uri>{A}{color}.png</uri></Content>' if color else ""; q += f'<Content name="EmissiveMaskContent"><uri>{A}{glow}.png</uri></Content>' if glow else ""
    t = "".join(f"<{k}>{x / 255}</{k}>" for k, x in zip("RGB", tint)); return f'<Item class="SurfaceAppearance" referent="{ref()}"><Properties><string name="Name">Skin</string><token name="AlphaMode">{mode}</token>{q}<float name="EmissiveStrength">{strong}</float><Color3 name="EmissiveTint">{t}</Color3><Color3 name="Color">{t}</Color3></Properties></Item>'
BLUE, CYAN, DEEP = (50, 120, 255), (90, 215, 255), (30, 90, 255); R = 66
def ball(x, mesh="ball", r=R, **k): return part(k.pop("name", mesh), (x, 50, 0), [s * r for s in S[mesh]], k.pop("color", CYAN), mesh=mesh, shadow=False, **k)
TRIES = [
 ("ForceField ball, no picture", lambda x: ball(x, mat=FF)),
 ("ForceField ball, lines", lambda x: ball(x, mat=FF, tex="lines")),
 ("ForceField ball, uneven tiles", lambda x: ball(x, mat=FF, tex="cells")),
 ("ForceField ball, lines, corner alpha 0", lambda x: ball(x, "ballZero", mat=FF, tex="lines")),
 ("ForceField cage, no picture", lambda x: ball(x, "cage", mat=FF)),
 ("Neon cage 0.4", lambda x: ball(x, "cage", mat=NEON, clear=.4)),
 ("Neon cage 0.6 + ForceField ball", lambda x: ball(x, "cage", mat=NEON, clear=.6) + ball(x, r=R * .99, mat=FF, color=BLUE)),
 ("Skin with clear parts + own light 4", lambda x: ball(x, mat=SMOOTH, two=True, kids=skin("linesA", "lines", 4., tint=CYAN))),
 ("Skin with uneven tiles + own light 2", lambda x: ball(x, mat=SMOOTH, two=True, kids=skin("cells", "cells", 2., tint=CYAN))),
 ("Glass ball 0.9 + ForceField cage", lambda x: ball(x, mat=GLASS, clear=.9) + ball(x, "cage", r=R * 1.002, mat=FF, tex="lines")),
]
def mech(x):
    b, y, k = (25, 90, 220), (245, 200, 30), (40, 42, 48); q = lambda p, s, c, m=SMOOTH: part("Block", (x + p[0], p[1], p[2]), s, c, m)
    return q((0, 62, 0), (46, 34, 30), b) + q((14, 58, 4), (34, 26, 34), b) + q((-10, 88, 0), (16, 18, 18), k) + q((-10, 90, 16), (8, 8, 34), y) + q((-14, 24, 0), (12, 42, 14), k) + q((14, 24, 0), (12, 42, 14), y) + q((-14, 3, 4), (18, 6, 26), b) + q((14, 3, 4), (18, 6, 26), k)
def tiles(x):
    out = ""; r = 11
    def at(i, r2=1.): return dict(p=(x - 91 + 26 * i, 42, 0), yaw=[0, 35, -50, 20][i % 4], tilt=[0, 15, 25, -20][i % 4], size=[s * r * r2 for s in S["plate"]], color=CYAN, mesh="plate", shadow=False)
    def ring(i, **k): d = at(i); d.update(mesh="ring", size=[s * r * 1.01 for s in S["ring"]], color=(200, 245, 255), two=True); d.update(k); return part("Ring", **d)
    L = [dict(mat=FF), dict(mat=FF, tex="tile"), dict(mat=GLASS, clear=.5), dict(mat=GLASS, clear=.35), dict(mat=NEON, clear=.55), dict(mat=NEON, clear=.6, tex="tile"), dict(mat=SMOOTH, kids=skin("tileA", "tile", 3., tint=CYAN)), dict(mat=SMOOTH, clear=.5)]
    for i, k in enumerate(L):
        d = at(i); d.update(k); out += part("Plate", **d)
        if i in (2, 3, 7): out += ring(i, mat=NEON, clear=0 if i != 3 else .3)
    return out
world = ""; W = 500
for i, (name, make) in enumerate(TRIES):
    x = i * W; world += f'<Item class="Model" referent="{ref()}"><Properties><string name="Name">Try{i + 1}</string></Properties>{make(x)}</Item>' + mech(x)
world += f'<Item class="Model" referent="{ref()}"><Properties><string name="Name">Tiles</string></Properties>{tiles(len(TRIES) * W)}</Item>'
for i in range(-1, len(TRIES) + 2):
    x = i * W; world += part("Ground", (x, -10, 0), (W, 20, 1600), (214, 160, 104), SAND) + part("Rock", (x - 120, 40, -330), (260, 170, 120), (150, 98, 66), ROCK, yaw=20) + part("Rock", (x + 190, 10, -260), (150, 90, 110), (164, 110, 74), ROCK, yaw=-30) + part("House", (x - 165, 30, -120), (70, 60, 60), (178, 174, 166), CONCRETE)
client = '''-- workspace.Look: 1 to %d for a ball, %d for the tiles. workspace.Near: true for a closer look. workspace.Shine: true for bloom.
local Lighting = game:GetService("Lighting")
local NAMES = {%s}
local camera = workspace.CurrentCamera
local bloom = Instance.new("BloomEffect")
bloom.Intensity, bloom.Size, bloom.Threshold, bloom.Enabled = 0.6, 28, 1.4, false
bloom.Parent = Lighting
local said
game:GetService("RunService").PreRender:Connect(function()
	local look, near = workspace:GetAttribute("Look") or 1, workspace:GetAttribute("Near") == true
	bloom.Enabled = workspace:GetAttribute("Shine") == true
	camera.CameraType, camera.FieldOfView = Enum.CameraType.Scriptable, 60
	local at = Vector3.new((look - 1) * 500, 50, 0)
	if look > #NAMES then
		camera.CFrame = CFrame.lookAt(at + Vector3.new(0, 4, 150), at + Vector3.new(0, -4, 0))
	elseif near then
		camera.CFrame = CFrame.lookAt(at + Vector3.new(40, 10, 112), at + Vector3.new(14, 6, 0))
	else
		camera.CFrame = CFrame.lookAt(at + Vector3.new(30, 12, 190), at)
	end
	local now = `BALLS {look} {NAMES[look] or "Tiles"} near={near} shine={bloom.Enabled}`
	if now ~= said then said = now print(now) end
end)
print("BALLS ready")''' % (len(TRIES), len(TRIES) + 1, ", ".join(f'"{t[0]}"' for t in TRIES))
col = lambda k, c: f'<Color3 name="{k}">' + "".join(f"<{a}>{x / 255}</{a}>" for a, x in zip("RGB", c)) + "</Color3>"
light = f'''<Item class="Lighting" referent="{ref()}"><Properties><string name="Name">Lighting</string><token name="Technology">4</token><string name="TimeOfDay">13:36:00</string><float name="Brightness">3.6</float><float name="ExposureCompensation">0.5</float><float name="EnvironmentDiffuseScale">0.6</float><float name="EnvironmentSpecularScale">0.4</float><bool name="GlobalShadows">true</bool>{col("Ambient", (200, 194, 188))}{col("OutdoorAmbient", (222, 216, 210))}</Properties>
<Item class="Sky" referent="{ref()}"><Properties><string name="Name">Sky</string></Properties></Item>
<Item class="Atmosphere" referent="{ref()}"><Properties><float name="Density">0.12</float><float name="Haze">0.5</float><float name="Glare">0</float>{col("Color", (242, 228, 210))}{col("Decay", (200, 184, 170))}</Properties></Item>
<Item class="ColorCorrectionEffect" referent="{ref()}"><Properties><float name="Contrast">-0.05</float><float name="Saturation">0.16</float>{col("TintColor", (255, 250, 248))}</Properties></Item></Item>'''
doc = f'''<roblox version="4"><Item class="Workspace" referent="{ref()}"><Properties><string name="Name">Workspace</string><bool name="StreamingEnabled">false</bool></Properties>{world}</Item>{light}
<Item class="Players" referent="{ref()}"><Properties><string name="Name">Players</string><bool name="CharacterAutoLoads">false</bool></Properties></Item>
<Item class="StarterPlayer" referent="{ref()}"><Properties><string name="Name">StarterPlayer</string></Properties><Item class="StarterPlayerScripts" referent="{ref()}"><Properties><string name="Name">StarterPlayerScripts</string></Properties><Item class="LocalScript" referent="{ref()}"><Properties><string name="Name">Balls</string><ProtectedString name="Source"><![CDATA[{client}]]></ProtectedString></Properties></Item></Item></Item></roblox>'''
open(HERE + "/balls.rbxlx", "w").write(doc); print(len(doc) // 1024, "KB", len(TRIES), "tries")

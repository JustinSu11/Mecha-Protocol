-- Plays the effects of the parts that were made together with them, with the real client code. What they should do comes from Justin on
-- 2026-12-22: "minimal movement/animation", no part with a "cutscene", and the nine looks they approved.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local CalmScenes = require("../src/shared/CalmScenes")
local Parts = require("../src/shared/Parts")
local ShowpieceScenes = require("../src/shared/ShowpieceScenes")
local ShowpieceStage = require("../.lune/showpieceStage")

local CFrame, Color3, Vector3 = roblox.CFrame, roblox.Color3, roblox.Vector3

-- What moves on each approved part, and the grade it was approved for.
local APPROVED = {
	GodShield = { grade = 11, moves = 2 },
	ColossusFlak = { grade = 8, moves = 1 },
	GodCannon = { grade = 11, moves = 2 },
	WarlordLauncher = { grade = 7, moves = 4 },
	WarlordReverseLeg2 = { grade = 7, moves = 2 },
	ColossusQuadLeg = { grade = 8, moves = 0 },
	CataclysmSkateLeg = { grade = 9, moves = 4 },
	GodArchSpiderLeg = { grade = 11, moves = 0 },
	ForbiddenSpiderLeg2 = { grade = 12, moves = 3 },
}

local uploaded = serde.decode("json", fs.readFile("models/assets.json"))

local function count(list: { [string]: any }): number
	local found = 0
	for _ in list do
		found += 1
	end
	return found
end
assert(#CalmScenes == count(APPROVED), "An approved part has no effect")
for _, scene in CalmScenes do
	local id = scene.ID
	local want = assert(APPROVED[id], `Justin hasn't approved an effect for {id}`)
	assert(
		ShowpieceScenes[id] == scene and Parts.list[id].grade == want.grade,
		`{id} has the wrong grade or doesn't play`
	)
	assert(count(scene.bones) == want.moves, `{id} moves {count(scene.bones)} things`)
	assert(count(scene.colors(nil)) > 0 and scene.colors(5) ~= scene.colors(nil), `{id} can't be recolored`)

	-- Slow, and nothing jumps when it starts over.
	local names = {}
	for name in scene.bones do
		table.insert(names, name)
	end
	for _, name in names do
		-- The spark of the flak gun is the only thing that is quick. It is small, and dark while it goes back.
		if name == "Climb" then
			continue
		end
		local first, last = { scene.move(name, 0, 0) }, { scene.move(name, scene.SECONDS, 0) }
		for i = 1, 6 do
			local off = last[i] - first[i]
			off = if i > 3 then off - 2 * math.pi * math.round(off / (2 * math.pi)) else off
			assert(math.abs(off) < 1e-6, `{id}: {name} jumps when it starts over`)
		end
		for step = 0, scene.SECONDS * 4 do
			local a, b = { scene.move(name, step / 4, 0) }, { scene.move(name, step / 4 + 0.25, 0) }
			for i = 1, 6 do
				local most = if i > 3 then 0.25 else 0.7
				assert(math.abs(b[i] - a[i]) / 0.25 < most, `{id}: {name} moves too fast`)
				assert(i > 3 or math.abs(b[i]) < 1, `{id}: {name} leaves its place`)
			end
		end
	end
	for step = 0, scene.SECONDS * 4 do
		local glow = scene.glow(step / 4, 0)
		assert(glow > 0.2 and glow <= 1.5, `{id} glows {glow}, and more than 1.5 turns white`)
	end

	-- Eight of them play at once, so each one has few soft pictures.
	local pictures = 0
	for _, air in scene.air do
		if not air.isOut then
			pictures += air.rate * (air.lasts[1] + air.lasts[2]) / 2
		end
	end
	assert(pictures <= 40, `{id} has {pictures} soft pictures in the air`)

	-- Every mesh it moves is one that was uploaded, and every model it moves is one that its Blender script builds.
	local script = fs.readFile(`models/parts/{id}.py`)
	for mesh, bone in scene.meshes or {} do
		local name = string.match(mesh, "^Body_(%a+%.%a+)$")
		assert(scene.bones[bone] and name and uploaded[`{id}.{name}`], `{id} has no {mesh}`)
	end
	for _, prop in scene.props or {} do
		assert(scene.bones[prop.on] and script:find(`"{prop.model}":`, 1, true), `{id} has no {prop.model}`)
	end
	-- What sits on the part sits inside its block, apart from soft light. The banners stream out behind it.
	local size = Parts.list[id].size
	for _, lamp in scene.lamps do
		for i = 1, 3 do
			assert(math.abs(lamp.at[i]) <= size[i] / 2 + 2, `{id} has a lamp far outside`)
		end
	end
end

-- The rock halves never touch: across the fault, the approved slide keeps them at least half a stud apart.
local fault = ShowpieceScenes.CataclysmSkateLeg
for step = 0, 480 do
	for _, pair in { { "Up1", "Up2", slant = 0.42 }, { "Low1", "Low2", slant = -0.46 } } do
		local long = math.sqrt(1 + pair.slant ^ 2)
		local function across(name: string): number
			local _, y, z = fault.move(name, step / 4, 0)
			return (pair.slant * y + z) / long
		end
		-- models/parts/CataclysmSkateLeg.py builds each one 0.39 studs from the middle of the fault.
		local built = 2 * 0.39 * (1 + 0.3 * pair.slant ^ 2) / long
		assert(built + across(pair[2]) - across(pair[1]) > 0.5, "The rock halves run into each other")
	end
end

-- The real client.
local stage = ShowpieceStage.new()
local function piece(name: string, parent: any, at: any)
	local mesh = stage.new("MeshPart")
	mesh.Name, mesh.Color, mesh.CFrame, mesh.Parent = name, Color3.fromRGB(100, 80, 40), at, parent
	return mesh
end
local prop = stage.new("Model")
prop.Name = "WarBanner"
prop.PrimaryPart = piece("Root", prop, CFrame.new())
piece("Cloth", prop, CFrame.new(0, 5, 0))
prop.Parent = stage.models
-- The world's ring has not fully reached this player yet, and its trail isn't there at all.
local half = stage.new("Model")
half.Name, half.Parent = "WorldRing", stage.models
for _, scene in CalmScenes do
	for _, name in { scene.ID, `{scene.ID}Full` } do
		local model = stage.new("Model")
		model.Name, model.Parent = name, stage.models
	end
end
stage.load("ShowpiecePlayer").start()

-- A part whose model came with these meshes, each held by a joint of its own as PartBlock makes them.
local function add(id: string, x: number)
	local made = stage.add(id, x, {})
	local folder = stage.new("Folder")
	folder.Name, folder.Parent = "Glow", made.skin
	made.joints = {}
	for mesh, bone in ShowpieceScenes[id].meshes or {} do
		local item = piece(mesh, folder, made.block.CFrame)
		local joint = stage.new("Weld")
		joint.Name, joint.C0, joint.Parent = "Hold", CFrame.new(0, 0, -3), item
		made.joints[bone] = joint
	end
	made.light = piece("Body_Glow", folder, made.block.CFrame)
	return made
end

-- Until the new model is in the place, the older one under the same ID plays no effect that was made for another shape.
local new = stage.models:FindFirstChild("GodCannonFull")
new.Parent = nil
local old = add("GodCannon", 50)
stage.run(0.5)
assert(not old.block:FindFirstChild("Showpiece"), "The older cannon shows the light of the new one")
old.mech.Parent, new.Parent = nil, stage.models

local cannon = add("GodCannon", 60)
stage.run(10)
local shown = assert(cannon.block:FindFirstChild("Showpiece"), "A cannon that is close shows its effect")
assert(
	shown:FindFirstChildWhichIsA("PointLight") and shown:FindFirstChildWhichIsA("ParticleEmitter"),
	"It has no light"
)
local function rolled(joint: any): number
	return (select(3, joint.C0:ToOrientation()))
end
assert(rolled(cannon.joints.LawA) > 0.1 and rolled(cannon.joints.LawB) < -0.1, "The law doesn't turn both ways")
assert(math.abs(cannon.joints.LawA.C0.Z + 3) < 1e-4, "The law slides along the barrel")
assert(cannon.skin.Parent == cannon.block and #cannon.block:GetChildren() == 2, "It got a second model")
-- When it goes far away it stops, and everything goes back.
cannon.block.Position = Vector3.new(5000, 0, 0)
stage.run(0.5)
assert(not cannon.block:FindFirstChild("Showpiece"), "The effect stays on a part far away")
assert(cannon.joints.LawA.C0 == CFrame.new(0, 0, -3), "The law stays turned")
assert(cannon.light.Color == Color3.fromRGB(100, 80, 40), "The glow stays dimmed")

-- The banners hang on the launcher, and a model that is missing or not whole yet breaks nothing.
local launcher = add("WarlordLauncher", 60)
local world = add("ForbiddenSpiderLeg2", 70)
stage.run(0.5)
local function props(made: any): number
	local found = 0
	for _, item in assert(made.block:FindFirstChild("Showpiece"), "No effect"):GetChildren() do
		found += if item.Name == "WarBanner" or item.Name == "WorldRing" then 1 else 0
	end
	return found
end
assert(props(launcher) == 4 and props(world) == 0, "The wrong models hang on the parts")
-- The cloth stays five studs from the middle of its model, wherever the launcher is.
for _, item in launcher.block:FindFirstChild("Showpiece"):GetChildren() do
	if item.Name == "WarBanner" then
		local cloth = item:FindFirstChild("Cloth")
		local far = (cloth.CFrame.Position - item:FindFirstChild("Root").CFrame.Position).Magnitude
		assert(math.abs(far - 5) < 1e-3, `The cloth is {far} studs from its pole`)
	end
end

-- The water runs down the shin, so it bends along with it.
local falls = add("ColossusQuadLeg", 80)
local shin = stage.new("Part")
shin.Name, shin.CFrame, shin.Parent = "Shin", falls.block.CFrame, falls.block
stage.run(0.5)
local weld = falls.block:FindFirstChild("Showpiece"):FindFirstChildWhichIsA("Weld")
assert(weld.Part0 == shin, "The water stays behind when the leg bends")

-- The light in the cannon ends before the mech, on whatever side it hangs. In Studio it left an orange spot there.
for _, lamp in ShowpieceScenes.GodCannon.lamps do
	assert(lamp.to or lamp.reach <= Parts.list.GodCannon.size[1] / 2, "The cannon lights up the mech behind it")
end

-- Only the closest eight play, and three on a phone.
local crowd = {}
for i = 1, 20 do
	crowd[i] = add("GodShield", 100 + i)
end
stage.run(0.5)
local function playing(): number
	local found = 0
	for _, mech in stage.mechs:GetChildren() do
		for _, block in mech:GetChildren() do
			found += if block:FindFirstChild("Showpiece") then 1 else 0
		end
	end
	return found
end
assert(playing() == 8, `{playing()} parts play at once`)
assert(next(stage.laid), "A part that is close doesn't show its finer meshes")
-- Finer meshes cost time to lay, so a part that comes only a little closer doesn't push out one that plays.
crowd[9].block.Position = Vector3.new(100, 0, 0)
stage.run(0.5)
assert(not crowd[9].block:FindFirstChild("Showpiece"), "Two parts at about the same distance take turns")
crowd[9].block.Position = Vector3.new(10, 0, 0)
stage.run(0.5)
assert(crowd[9].block:FindFirstChild("Showpiece"), "The closest part doesn't play")
stage.input = "Touch"
stage.run(0.5)
assert(not next(stage.laid), "A phone pays for the finer meshes")
assert(playing() == 3, `{playing()} parts play at once on a phone`)
stage.calm.ReducedMotionEnabled = true
stage.run(0.5)
assert(playing() == 0, "It plays for someone who asked for less motion")
print("ok: the effects of the nine parts made from scratch")

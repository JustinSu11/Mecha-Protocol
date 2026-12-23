-- Plays the effects of the parts that were remade from the parts guide, with the real client code. What they should do comes from
-- Justin on 2026-12-22: "minimal movement/animation", and the looks they approved that day.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local Parts = require("../src/shared/Parts")
local ShowpieceScenes = require("../src/shared/ShowpieceScenes")
local ShowpieceStage = require("../.lune/showpieceStage")

local CFrame, Color3, Vector3 = roblox.CFrame, roblox.Color3, roblox.Vector3

-- The scenes of all four groups. Which looks were approved is in part-remakes-from-scratch/review, so this test only holds the rules
-- that every one of them follows.
local remakes = {}
for _, file in fs.readDir("src/shared") do
	-- Every group and type has a file of its own.
	if not file:match("^Remake%a+%.luau$") then
		continue
	end
	for _, scene in require(`../src/shared/{file:gsub("%.luau$", "")}`) do
		assert(not remakes[scene.ID], `{scene.ID} has two effects`)
		remakes[scene.ID] = scene
	end
end
-- What Justin approved by name on 2026-12-22, and what moves on it.
local APPROVED = {
	JunkThruster = {},
	StreetHoverPad = {},
	MilitaryCannon = { "Slide" },
	WarlordRamPlate = {},
	CataclysmEmp = { "HaloA", "Loops" },
	GodWheel = { "HaloA" },
}
for id, moves in APPROVED do
	local scene = assert(remakes[id], `{id} was approved and has no effect`)
	for _, name in moves do
		assert(scene.bones[name], `{id} has no {name}`)
	end
end

local function count(list: { [any]: any }): number
	local found = 0
	for _ in list do
		found += 1
	end
	return found
end

for id, scene in remakes do
	assert(ShowpieceScenes[id] == scene, `The effect of {id} doesn't play`)
	assert(Parts.list[id], `There is no part {id}`)
	assert(count(scene.colors(nil)) > 0 and scene.colors(5) ~= scene.colors(nil), `{id} can't be recolored`)

	-- Slow, close to its place, and nothing jumps when it starts over.
	for name in scene.bones do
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
		pictures += air.rate * (air.lasts[1] + air.lasts[2]) / 2
	end
	assert(pictures <= 40, `{id} has {pictures} soft pictures in the air`)

	-- In Studio on 2026-12-22, thin lightning made of dots looked like strings of beads.
	if id:find("Emp$") or id:find("Blink$") or id:find("Shield$") or id:find("RamPlate$") then
		for _, band in scene.bands or {} do
			local isLightning = band.isOut and math.max(band.wide[1], band.wide[2]) <= 0.35
			assert(not isLightning or band.solid, `{id} has lightning made of dots`)
		end
	end

	-- Every mesh it moves is one that its Blender script builds.
	local script = fs.readFile(`models/parts/{id}.py`)
	for mesh, bone in scene.meshes or {} do
		local name = string.match(mesh, "^Body_(%a+%.%a+)$")
		assert(scene.bones[bone] and name and script:find(`"{name}": `, 1, true), `{id} has no {mesh}`)
	end
	local size = Parts.list[id].size
	for _, lamp in scene.lamps do
		for i = 1, 3 do
			assert(math.abs(lamp.at[i]) <= size[i] / 2 + 2, `{id} has a lamp far outside`)
		end
		-- From 2.5 on, lamps threw hard spots on the ground and the mech by day in Studio.
		assert(lamp.bright < 2, `{id} has a lamp of {lamp.bright}, too bright by day`)
	end
end

-- The game only spins a mesh with this mark, and the upload sets it.
assert(
	fs.readFile("models/kit/studio.luau"):find('part:SetAttribute("Fan", true)', 1, true),
	"The upload doesn't mark the fan"
)

-- The real client.
local stage = ShowpieceStage.new()
local function piece(name: string, parent: any, at: any)
	local mesh = stage.new("MeshPart")
	mesh.Name, mesh.Color, mesh.CFrame, mesh.Parent = name, Color3.fromRGB(100, 80, 40), at, parent
	return mesh
end
for _, scene in remakes do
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
	for mesh in ShowpieceScenes[id].meshes or {} do
		local joint = stage.new("Weld")
		joint.Name, joint.C0, joint.Parent = "Hold", CFrame.new(0, 0, -3), piece(mesh, folder, made.block.CFrame)
		made.joints[mesh] = joint
	end
	made.light = piece("Body_Glow", folder, made.block.CFrame)
	return made
end

local order = {}
for id in remakes do
	table.insert(order, id)
end
table.sort(order)
-- Only the closest 8 play at once, so they take turns.
for first = 1, #order, 8 do
	local all = {}
	for i = first, math.min(first + 7, #order) do
		all[order[i]] = add(order[i], 60)
	end
	-- A slow piece can be right at its rest pose for a moment, so look twice.
	local moved: { [any]: boolean } = {}
	for _, seconds in { 6.1, 1.3 } do
		stage.run(seconds)
		for _, made in all do
			for _, joint in made.joints do
				moved[joint] = moved[joint] or joint.C0 ~= CFrame.new(0, 0, -3)
			end
		end
	end
	for id, made in all do
		local shown = assert(made.block:FindFirstChild("Showpiece"), `{id} is close and shows no effect`)
		-- Light that shines one way comes from a spot of its own.
		local lamp = shown:FindFirstChildWhichIsA("PointLight") or shown:FindFirstChildWhichIsA("SpotLight", true)
		assert(lamp, `{id} has no light`)
		assert(shown:FindFirstChildWhichIsA("ParticleEmitter"), `{id} has nothing in the air`)
		for mesh, joint in made.joints do
			assert(moved[joint], `{id}: {mesh} doesn't move`)
		end
	end
	-- The barrel and its strings slide as one piece, backwards.
	local bow = all.MilitaryCannon and all.MilitaryCannon.joints
	if bow then
		assert(bow["Body_Primary.Slide"].C0 == bow["Body_Detail.Slide"].C0, "The strings leave the barrel")
		assert(bow["Body_Primary.Slide"].C0.Z > -3, "The barrel slides forward")
	end

	-- When they go far away they stop, and everything goes back.
	for _, made in all do
		made.block.Position = Vector3.new(5000, 0, 0)
	end
	stage.run(0.5)
	for id, made in all do
		assert(not made.block:FindFirstChild("Showpiece"), `The effect stays on {id} far away`)
		assert(made.light.Color == Color3.fromRGB(100, 80, 40), `The glow of {id} stays dimmed`)
		for mesh, joint in made.joints do
			assert(joint.C0 == CFrame.new(0, 0, -3), `{id}: {mesh} stays moved`)
		end
	end
end
-- In Studio on 2026-12-22 two lamps of brightness 3 painted the neighboring blocks pink and purple. A special weapon may only give
-- them a hint of its light, a third of that at most and not further than the next block and a half.
for _, scene in require("../src/shared/RemakeSpecials") do
	for _, lamp in scene.lamps do
		assert(lamp.bright <= 1.25 and lamp.reach <= 12, `The lamp of {scene.ID} paints the mech around it`)
	end
end
print("ok: the effects of the remade parts")

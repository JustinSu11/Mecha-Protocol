-- Every number of every effect in the game is a real number, and no size is below zero, over its whole running time. The
-- engine draws nothing where a number is broken, so a piece of the effect is just missing.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local ShowpieceStage = require("../.lune/showpieceStage")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3

local problems: { string } = {}
local found: { [string]: boolean } = {}
local function fail(where: string)
	if not found[where] then
		found[where] = true
		table.insert(problems, where)
	end
end

-- The names that mean a size, in the tables and on the things on the screen.
local SIZES = {}
for _, name in
	{ "size", "wide", "width", "radius", "reach", "lasts", "rate", "Size", "Width0", "Width1", "Range", "Rate" }
do
	SIZES[name] = true
end

local function check(value: any, where: string, isSize: boolean?, seen: { [any]: boolean }?)
	local kind = typeof(value)
	if type(value) == "number" then
		-- A not-a-number isn't equal to itself.
		if value ~= value or math.abs(value) == math.huge then
			fail(`{where} is {value}`)
		elseif isSize and value < 0 then
			fail(`{where} is a size of {value}`)
		end
	elseif kind == "Vector3" then
		for _, axis in { value.X, value.Y, value.Z } do
			check(axis, where, isSize)
		end
	elseif kind == "Vector2" then
		check(value.X, where)
		check(value.Y, where)
	elseif kind == "CFrame" then
		for _, part in { value:GetComponents() } do
			check(part, where)
		end
	elseif kind == "Color3" then
		check(value.R, where)
		check(value.G, where)
		check(value.B, where)
	elseif type(value) == "table" then
		local visited: { [any]: boolean } = seen or {}
		if visited[value] then
			return
		end
		visited[value] = true
		for key, item in value do
			local name = tostring(key)
			check(item, `{where}.{name}`, SIZES[name] or (isSize and type(key) == "number"), visited)
		end
		visited[value] = nil
	end
end

-- Every table that an effect is drawn from. A new file of showpieces is found by its name.
local Paint = require("../src/shared/Paint")
local Celebration = require("../src/shared/Celebration")
for _, name in { "Auras", "Vfx", "RailFx", "Looks", "Drawing", "Sets", "Emotes", "Crates", "Celebration" } do
	check(require(`../src/shared/{name}`) :: any, name)
end

local scenes: { [string]: any } = {}
local function collect(value: any)
	if type(value) ~= "table" then
		return
	elseif value.ID and value.move then
		scenes[value.ID] = value
	else
		for _, item in value do
			collect(item)
		end
	end
end
local files = { "ShowpieceScenes", "BlackHoleGun", "DyingStar", "IceWolf", "OtherMirror", "RamClock" }
for _, file in fs.readDir("src/shared") do
	local name = string.match(file, "^(Remake%a+)%.luau$") or string.match(file, "^(%a*Scenes)%.luau$")
	if name then
		table.insert(files, name)
	end
end
table.insert(files, "VolcanoWheel")
for _, file in fs.readDir("src/shared/Specials") do
	table.insert(files, `Specials/{string.gsub(file, "%.luau$", "")}`)
end
for _, file in files do
	collect(require(`../src/shared/{file}`) :: any)
end
local Dragon = require("../src/shared/LightningDragon") :: any
check(Dragon, "LightningDragon")
for paint = 0, #Paint.palette do
	check(Dragon.colors(if paint == 0 then nil else paint), "LightningDragon colors")
end
for step = 0, Dragon.SECONDS * 30 do
	local now = step / 30
	for name, bone in Dragon.bones do
		check({ Dragon.sway(bone, now) }, `LightningDragon sway {name}`)
	end
	check({ Dragon.charge(now), Dragon.burst(now), Dragon.bite(now) }, "LightningDragon charge")
end

for id, scene in scenes do
	check(scene, id)
	for paint = 0, #Paint.palette do
		check(scene.colors(if paint == 0 then nil else paint), `{id} colors`)
	end
	-- Each picture of its whole running time, whole, going down and down.
	for step = 0, math.ceil(scene.SECONDS * 30) do
		local now = math.min(step / 30, scene.SECONDS)
		for _, down in { 0, 0.5, 1 } do
			for bone in scene.bones do
				check({ scene.move(bone, now, down) }, `{id} move {bone}`)
			end
			check(scene.glow(now, down), `{id} glow`, true)
		end
		if scene.tint then
			check(scene.tint(now), `{id} tint`)
		end
		for _, look in scene.air do
			if look.isOut then
				look.isOut(now)
			end
		end
		for _, look in scene.bands or {} do
			if look.isOut then
				look.isOut(now)
			end
		end
	end
end

-- What the real player makes of each scene: where it puts things, how big, and how far the bands bend.
local pose = serde.decode("json", fs.readFile("models/parts/ForbiddenEmp2.json"))
local shown = {}
for id in require("../src/shared/ShowpieceScenes") do
	table.insert(shown, id)
end
table.insert(shown, require("../src/shared/LightningDragon").ID)
table.sort(shown)
local PROPERTIES = {
	"CFrame",
	"Size",
	"Position",
	"Transform",
	"C0",
	"C1",
	"CurveSize0",
	"CurveSize1",
	"Width0",
	"Width1",
	"Brightness",
	"Range",
	"Rate",
	"Speed",
	"Lifetime",
	"Transparency",
	"Color",
	"TextureLength",
}
local stage = ShowpieceStage.new()
for _, id in shown do
	for _, name in { id, `{id}Full` } do
		local model = stage.new("Model")
		model.Name, model.Parent = name, stage.models
	end
end
stage.load("ShowpiecePlayer").start()
stage.load("LightningDragon").start()
local made = 0
for _, id in shown do
	-- The full model has a bone for each one the effect moves. The dragon also turns as a whole.
	local bones = {}
	if id == Dragon.ID then
		bones = { "Orbit" }
		for name in pose.at do
			table.insert(bones, name)
		end
	else
		for name in require("../src/shared/ShowpieceScenes")[id].bones do
			table.insert(bones, name)
		end
	end
	local one = stage.add(id, 60, bones)
	local folder = stage.new("Folder")
	folder.Name, folder.Parent = "Glow", one.skin
	stage.run(1, function()
		for _, item in one.block:GetDescendants() do
			for _, property in PROPERTIES do
				local value = item[property]
				if value ~= nil then
					check(value, `{id}: {property} of a {item.ClassName}`, SIZES[property])
					made += 1
				end
			end
		end
	end)
	one.mech.Parent = nil
	stage.run(1)
end
assert(made > 10000, "the showpieces didn't play")

-- The shows of a crate and of the looks, played with the real code from start to end.
local world = Instance.new("Workspace")
local terrain = Instance.new("Terrain")
terrain.Parent = world
roblox.implementProperty("Workspace", "Terrain", function()
	return terrain
end)
roblox.implementMethod("Workspace", "BulkMoveTo", function(_, parts: { any }, poses: { any })
	for index, part in parts do
		part.CFrame = poses[index]
	end
end)
local function started(name: string, modules: { [string]: any }, more: { [string]: any }?): any
	local shared = {
		WaitForChild = function(_, module: string)
			return module
		end,
	}
	local environment: { [string]: any } = {
		game = {
			GetService = function(_, service: string)
				return if service == "ReplicatedStorage"
					then {
						WaitForChild = function()
							return shared
						end,
						FindFirstChild = function() end,
					}
					else { ReducedMotionEnabled = false }
			end,
		},
		script = { Parent = shared },
		require = function(module: string)
			return modules[module] or require(`../src/shared/{module}`) :: any
		end,
		workspace = world,
		Instance = Instance,
	}
	for _, kind in
		{
			"CFrame",
			"Vector3",
			"Vector2",
			"Color3",
			"ColorSequence",
			"Enum",
			"NumberRange",
			"NumberSequence",
			"NumberSequenceKeypoint",
			"UDim2",
		}
	do
		environment[kind] = (roblox :: any)[kind]
	end
	environment.Random = {
		new = function()
			return {
				NextNumber = function(_, from: number?, to: number?)
					return if from then from + (to :: number - from) * math.random() else math.random()
				end,
				NextUnitVector = function()
					return Vector3.new(math.random() - 0.5, math.random() - 0.5, 0.1).Unit
				end,
			}
		end,
	}
	for key, value in more or {} do
		environment[key] = value
	end
	return luau.load(fs.readFile(`src/client/{name}.luau`), {
		debugName = name,
		environment = setmetatable(environment, { __index = getfenv() }),
	})()
end

local function look(parts: { any }, where: string)
	for _, part in parts do
		check(part.CFrame, `{where}: CFrame of {part.Name}`)
		check(part.Size, `{where}: Size of {part.Name}`, true)
		check(part.Transparency, `{where}: Transparency of {part.Name}`)
	end
end
-- Moves a show through its whole running time.
local function play(where: string, seconds: number, run: (now: number) -> (), parts: () -> { any })
	for step = 0, math.ceil(seconds * 60) do
		run(math.min(step / 60, seconds))
		look(parts(), where)
	end
end

local Crate = started("CrateAura", {})
for id in require("../src/shared/Crates").list do
	local folder = Instance.new("Folder")
	local update = Crate.build(folder, id, false)
	if update then
		local now = 0
		play(`{id} aura`, 5, function(t)
			now = t
			update(CFrame.new(10, 0, 5), now, math.min(now, 1), math.clamp(now - 2, 0, 1))
		end, function()
			local parts = {}
			for _, item in folder:GetDescendants() do
				if item:IsA("BasePart") then
					table.insert(parts, item)
				end
			end
			return parts
		end)
	end
end

local quiet = {
	play = function()
		return true
	end,
	stop = function() end,
}
local around = {
	Bursts = { show = function() end },
	GameSounds = quiet,
	PlayerSettings = {
		hasFewerFlashes = function()
			return false
		end,
		flash = function(strength: number)
			return strength
		end,
	},
}
local Burst, Light = started("CrateBurst", around), started("CrateLight", around)
for grade = 1, 12 do
	local times, orange = Celebration.time(grade), roblox.Color3.new(1, 0.5, 0)
	local burst = Burst.build(CFrame.new(10, 0, 5), 6, grade, orange, 1, times)
	local light = Light.build(CFrame.new(10, 0, 5), Vector3.new(12, 9, 8), 6, 12, true, grade, orange, times)
	check(Celebration.burst(grade, { 255, 128, 0 }, 1), `crate burst {grade}`)
	check(Celebration.landing(grade), `crate landing {grade}`)
	check(Celebration.shine(grade, { 255, 128, 0 }), `crate shine {grade}`)
	check(Celebration.knock({ 255, 128, 0 }, 0.45), `crate knock {grade}`)
	play(`crate of grade {grade}`, times.ends, function(now)
		burst.update(now)
		light.update(now, 46 * Celebration.height(times, now))
		for _, name in { "rise", "blown" } do
			check({ (Celebration :: any)[name](now - times.burst) }, `crate {name} {grade}`)
		end
		for _, name in { "follow", "shape", "tone", "tint", "hop", "spin", "punch", "breath" } do
			check({ (Celebration :: any)[name](times, now) }, `crate {name} {grade}`)
		end
		local knocks = Celebration.look(grade).knocks
		check(Celebration.knocked(times, knocks, now), `crate knocked {grade}`)
		check({ Celebration.dip(times, knocks, now) }, `crate dip {grade}`)
	end, function()
		local parts = {}
		for _, item in world:GetDescendants() do
			if item:IsA("BasePart") then
				table.insert(parts, item)
			end
		end
		return parts
	end)
	burst.destroy()
	light.destroy()
end

-- The looks: a drawing that arrives and is scrapped, and the cage, flowers and tree of Overgrown.
local pieces = Instance.new("Model")
for _, name in
	{ "Line", "Thin", "Floor", "Strip", "StripEnd", "Stamp1", "Stamp2", "Roll", "Cage", "Tree", "Crown", "Bloom" }
do
	local piece = Instance.new("MeshPart")
	piece.Name, piece.Size, piece.Parent = name, Vector3.new(2, 2, 10), pieces
end
local MechLooks = { along = started("MechLooks", {}).along }
local Blueprint = started("BlueprintShow", { MechLooks = MechLooks })
local Overgrown =
	started("LookShows", { MechLooks = MechLooks, BlueprintShow = Blueprint, Bursts = {}, EachChild = {} })
local items = {}
for index, way in { Vector3.xAxis, Vector3.yAxis, Vector3.zAxis } do
	table.insert(items, {
		key = `{index}`,
		piece = "Line",
		cell = { x = index, y = 0, z = 0 },
		at = CFrame.lookAlong(
			Vector3.new(index, 5, 0),
			way,
			if way == Vector3.yAxis then Vector3.xAxis else Vector3.yAxis
		),
		scale = Vector3.one,
	})
end
local ground, stands = CFrame.new(10, 0, 5), CFrame.new(10, 40, 5)
for name, show in
	{
		arrival = { Blueprint.arrival(pieces, items, ground, stands, 100) },
		scrapped = { Blueprint.scrapped(pieces, items, ground, stands, 100) },
		flowers = { Overgrown.flowers(pieces, Vector3.new(10, 40, 5), 1, 20) },
		tree = { Overgrown.tree(pieces, ground, 1) },
	}
do
	local parts, lasts, run = table.unpack(show)
	assert(#parts > 0, `the {name} show has no parts`)
	play(name, lasts, run, function()
		return parts
	end)
end

table.sort(problems)
for _, problem in problems do
	print(problem)
end
assert(#problems == 0, `{#problems} broken numbers`)
print("ok: every number of every effect is real")

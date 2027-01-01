-- The builder's stage: an edit only makes the parts that look new, and what it shows is exactly what making the whole
-- mech again would show. It runs the real stage with stand-ins for the part models and auras.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BuildEdit = require("../src/shared/BuildEdit")
local BuildHistory = require("../src/shared/BuildHistory")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3

local made = 0
local PartBlock = {
	frame = function(spot: MechLayout.Spot)
		local p, r, u, b = spot.position, spot.right, spot.up, spot.back
		return CFrame.new(p.x, p.y, p.z, r.x, u.x, b.x, r.y, u.y, b.y, r.z, u.z, b.z)
	end,
	create = function(id: string, index: number, frame: any, coat: { number }?, finish: number?)
		made += 1
		local block = Instance.new("Part")
		block.Name, block.CFrame = id, frame
		block:SetAttribute("Index", index)
		block:SetAttribute("Coat", table.concat(coat or {}, " "))
		block:SetAttribute("Finish", finish or 0)
		return block
	end,
}
-- Cannons stand for the rare parts that burn.
local PartAuras = {
	dress = function(block: any): boolean
		if block.Name ~= "JunkCannon" then
			return false
		end
		local aura = Instance.new("Folder")
		aura.Name, aura.Parent = "Aura", block
		return true
	end,
}
local modules: { [string]: any } = {
	Auras = require("../src/shared/Auras"),
	BuildRules = BuildRules,
	BuilderLayout = require("../src/shared/BuilderLayout"),
	MechLayout = MechLayout,
	MechSize = require("../src/shared/MechSize"),
	Paint = require("../src/shared/Paint"),
	PartBlock = PartBlock,
	PartAuras = PartAuras,
	ShowpiecePlayer = {
		dress = function()
			return false
		end,
	},
	ShopUi = { colors = setmetatable({}, {
		__index = function()
			return roblox.Color3.new()
		end,
	}) },
}
local finder = {
	WaitForChild = function(_, name: string)
		return name
	end,
}
local services: { [string]: any } = {
	GuiService = { ReducedMotionEnabled = false },
	UserInputService = { TouchEnabled = false },
	ReplicatedStorage = {
		WaitForChild = function()
			return finder
		end,
	},
}
local world = Instance.new("Folder")
local chunk = luau.load(luau.compile(fs.readFile("src/client/BuilderStage.luau")), {
	debugName = "BuilderStage",
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return services[name]
			end,
		},
		script = { Parent = finder },
		require = function(name: string)
			return assert(modules[name], name)
		end,
		workspace = world,
		CFrame = CFrame,
		Instance = Instance,
		Vector3 = Vector3,
		Vector2 = roblox.Vector2,
		Color3 = roblox.Color3,
		UDim2 = roblox.UDim2,
		Enum = roblox.Enum,
		RaycastParams = {
			new = function()
				return {}
			end,
		},
	}, { __index = getfenv() }),
})
local BuilderStage = chunk() :: any
local camera: any = {
	ViewportSize = roblox.Vector2.new(1280, 720),
	CFrame = CFrame.identity,
	Focus = CFrame.identity,
}
-- What a camera with Roblox's own field of view, 70 degrees, shows on a screen of 1280 by 720.
local FOCAL = 360 / math.tan(math.rad(35))
function camera.WorldToScreenPoint(_, at: any)
	local seen = camera.CFrame:PointToObjectSpace(at)
	return Vector3.new(640 - FOCAL * seen.X / seen.Z, 360 + FOCAL * seen.Y / seen.Z, -seen.Z)
end

local function open()
	local stage = BuilderStage.new(camera, false)
	local children = world:GetChildren()
	return stage, children[#children]
end

-- Everything a player sees of each placed part.
local function picture(root: any): string
	local lines = {}
	for _, block in root:FindFirstChild("Parts"):GetChildren() do
		table.insert(
			lines,
			table.concat({
				tostring(block:GetAttribute("Index")),
				block.Name,
				tostring(block.CFrame),
				tostring(block.Color),
				tostring(block.Material),
				tostring(block.Transparency),
				block:GetAttribute("Coat"),
				tostring(block:GetAttribute("Finish")),
				tostring(block:FindFirstChild("Aura") ~= nil),
			}, "|")
		)
	end
	table.sort(lines)
	return table.concat(lines, "\n")
end

local plenty = { JunkCube = 1000, JunkFrame = 1000, JunkLeg = 1000, JunkCannon = 1000 }
local ids = { "JunkCube", "JunkCube", "JunkCube", "JunkFrame", "JunkLeg", "JunkCannon", "JunkCannon" }

local function show(stage: any, build: BuildRules.Build, owned: { [string]: number })
	local borrowed: { [number]: boolean }, used: { [string]: number } = {}, {}
	for index, placed in build do
		used[placed.id] = (used[placed.id] or 0) + 1
		if used[placed.id] > BuildRules.have(owned, placed.id) then
			borrowed[index] = true
		end
	end
	stage.show(build, MechLayout.place(build), borrowed, BuildEdit.loose(build))
end

-- A part on a side of another, or nothing if that spot was no good.
local function place(build: BuildRules.Build, id: string, mirror: boolean): BuildRules.Build
	local each = MechLayout.cells(build)
	for _ = 1, 50 do
		local cells = each[math.random(#build)]
		local from, face = cells[math.random(#cells)], math.random(6)
		local out = MechLayout.faceOut(face)
		local at = { cell = { x = from.x + out.x, y = from.y + out.y, z = from.z + out.z }, face = face }
		local steps = BuildEdit.plan(build, MechLayout.place(build), id, at, math.random(0, 3), mirror, plenty)
		if not steps[1].blocked then
			return BuildEdit.commit(build, id, steps)
		end
	end
	return build
end

math.randomseed(400)
local start: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
local history = BuildHistory.new(start)
local owned = table.clone(plenty)
local kept, keptRoot = open()
for edit = 1, 600 do
	local build = history.now
	local roll = math.random(100)
	if roll <= 45 then
		BuildHistory.push(history, place(build, ids[math.random(#ids)], math.random(4) == 1))
	elseif roll <= 62 then
		BuildHistory.push(history, BuildEdit.remove(build, math.random(#build)))
	elseif roll <= 72 then
		BuildHistory.push(history, BuildEdit.paint(build, math.random(#build), math.random(3), math.random(0, 5)))
	elseif roll <= 74 then
		BuildHistory.push(history, BuildEdit.finish(build, math.random(#build), math.random(0, 3)))
	elseif roll <= 76 then
		BuildHistory.push(history, BuildEdit.paintAll(build, 1, math.random(0, 5)))
	elseif roll <= 86 then
		BuildHistory.undo(history)
	elseif roll <= 92 then
		BuildHistory.redo(history)
	elseif roll <= 98 then
		-- The player now owns more or fewer of a part, so parts turn gray or stop being gray with no edit.
		owned[ids[math.random(#ids)]] = math.random(0, 30)
	else
		-- Another mech from the archive.
		local other = start
		for _ = 1, math.random(0, 25) do
			other = place(other, ids[math.random(#ids)], false)
		end
		BuildHistory.push(history, other)
	end
	show(kept, history.now, owned)
	local fresh, freshRoot = open()
	show(fresh, history.now, owned)
	assert(picture(keptRoot) == picture(freshRoot), `Edit {edit} doesn't look like the whole mech made again`)
	-- Outlining a part by its place in the build finds that part.
	local index = math.random(#history.now)
	kept.glow({ index }, roblox.Color3.new())
	local glow = keptRoot:FindFirstChild("Guides"):FindFirstChildOfClass("Highlight")
	assert(glow.Adornee:GetAttribute("Index") == index, `Edit {edit} outlines the wrong part`)
	fresh.destroy()
end
kept.destroy()

-- After BACK TO BUILD on 2026-12-24 the camera stayed at the dock behind the open builder: the view around the mech that
-- had just left the yard took the camera, held it and let it go again, all after the builder had opened. The builder
-- shows its mech again on the next frame, whoever had the camera.
local view = open()
show(view, { { id = "JunkCube", cell = { x = 0, y = 0, z = 0 }, face = 1 } }, plenty)
view.hold()
local before = camera.CFrame
assert(camera.CameraType == roblox.Enum.CameraType.Scriptable, "Roblox's own camera runs in the builder")
for _, taken in { "Scriptable", "Custom", "Track" } do
	camera.CameraType, camera.CFrame = (roblox.Enum.CameraType :: any)[taken], CFrame.new(5000, 40, 0)
	view.hold()
	assert(camera.CFrame:FuzzyEq(before, 0.01), "The builder is open and the camera stays at the dock")
	assert(camera.CameraType == roblox.Enum.CameraType.Scriptable, "Roblox's own camera runs in the builder")
end
view.destroy()
assert(
	string.find(fs.readFile("src/client/Builder.luau"), '"BuilderFly", [^\n]+\n\t\tstage%.hold%(%)'),
	"The builder doesn't look after its camera every frame"
)

-- Opening the builder with a copied build on 2027-01-01 showed only sky, until H. The player stands at their dock, far
-- from the stage, and the builder asks the stage to look through the crosshair before it has taken the camera. This is
-- the order in which it opens on a computer: the top strip arranges once, then the camera is held and everything is
-- arranged, and then the numbers come out for the copied build.
local BAY_MIDDLE = Vector3.new(0, 9000, 0)
local function inBay(): boolean
	local out = (camera.CFrame.Position - BAY_MIDDLE):Abs()
	return math.max(out.X, out.Y, out.Z) < 1024
end
local copy: BuildRules.Build = {
	{ id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 },
	{ id = "JunkCube", cell = { x = 0, y = 1, z = 0 }, face = 1 },
}
local whole = { x = 236, y = 66, w = 808, h = 560 }
local beside = { x = 236, y = 66, w = 800, h = 560 }
camera.CameraType, camera.CFrame = (roblox.Enum.CameraType :: any).Custom, CFrame.new(1500, 40, -900)
local copied = open()
copied.look(true)
copied.frame(whole)
copied.hold()
copied.look(true)
copied.frame(whole)
show(copied, copy, {})
copied.look(false)
copied.frame(beside)
assert(inBay(), "A copied build opens with the camera outside the builder, which shows only sky")
local from, to = MechLayout.bounds(copy, MechLayout.place(copy))
local middle = BAY_MIDDLE + Vector3.new(from.x + to.x, from.y + to.y, from.z + to.z) / 2
local on = camera:WorldToScreenPoint(middle)
assert(
	on.Z > 0 and on.X > 0 and on.X < 1280 and on.Y > 0 and on.Y < 720,
	"A copied build opens with its mech out of sight"
)
copied.destroy()

-- The same error from the same place: a player flies far out, looks away from the mech and opens the part list.
local away = open()
show(away, copy, plenty)
away.center()
away.look(true)
for _ = 1, 30 do
	away.fly(0, 0, 1, 1)
end
away.look(false)
away.frame(beside)
assert(inBay(), "Opening the part list far from the mech puts the camera outside the builder")
away.center()
assert(camera.CFrame.Position.Magnitude > 0 and inBay(), "H doesn't bring the mech back")
away.destroy()

-- On a mech of 400 parts, placing or removing one part costs at least 10 times less than making them all.
local big: BuildRules.Build = { { id = "JunkFrame", cell = { x = -1, y = -1, z = 0 }, face = 1 } }
for y = 1, 8 do
	for x = -4, 3 do
		for z = -4, 3 do
			if #big < 399 then
				table.insert(big, { id = "JunkCube", cell = { x = x, y = y - 1, z = z + 2 }, face = 1 })
			end
		end
	end
end
big = (MechLayout.tidy(big))
assert(#big > 390, `Only {#big} parts`)
local stage, stageRoot = open()
show(stage, big, plenty)
made = 0
local smaller = BuildEdit.remove(big, 40)
show(stage, smaller, plenty)
assert(made <= 40, `Removing one part made {made} parts again`)
made = 0
show(stage, big, plenty)
assert(made <= 40, `Placing one part made {made} parts again`)
assert(#stageRoot:FindFirstChild("Parts"):GetChildren() == #big)

-- A player on a phone circles the mech with a finger, also to look at it from below. In Studio on 2026-12-24 that turned
-- the screen black: the camera was under the floor and saw nothing else.
local floor = stageRoot:FindFirstChild("Guides"):FindFirstChild("Floor")
local function isUnder(): boolean
	return camera.CFrame.Position.Y < floor.CFrame.Position.Y
end
stage.center()
assert(not isUnder() and floor.Transparency == 0, "The mech doesn't stand on a floor")
stage.turn(0, -1000)
assert(isUnder(), "The camera can't look at the mech from below")
assert(floor.Transparency == 1, "From below, the floor hides the mech")
stage.look(true)
stage.fly(0, 1, 0, 1000)
assert(not isUnder() and floor.Transparency == 0, "The floor doesn't come back above it")
stage.look(false)
stage.turn(0, -1000)
stage.turn(0, 1000)
assert(not isUnder() and floor.Transparency == 0, "The floor doesn't come back when the view does")

print(`ok: 600 edits look like a full rebuild, and one part on a {#big}-part mech makes only what changed`)

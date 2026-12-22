-- The shop's page of a mech look: it shows the look on the player's own mech in the three moments, and never leaves the
-- window empty or a piece of the last moment behind.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Instance, Vector3 = roblox.CFrame, roblox.Instance, roblox.Vector3

local pieces = Instance.new("Model")
-- Each with its middle this far above where it is held, as models/looks/Overgrown.py makes them.
for name, up in { Cage = 45, Tree = 36, Crown = 63, Bloom = 1 } do
	local piece = Instance.new("MeshPart")
	piece.Name, piece.Size, piece.PivotOffset = name, Vector3.new(80, 2 * up, 80), CFrame.new(0, -up, 0)
	piece.Parent = pieces
end

-- For Blueprint: a drawing of two upright lines and a level one on top, in the pieces of models/looks/Blueprint.py.
local drawn = Instance.new("Model")
drawn.Name = "Blueprint"
for _, name in { "Line", "Thin", "Floor", "Strip", "StripEnd", "Roll", "Stamp1", "Stamp2" } do
	local piece = Instance.new("MeshPart")
	piece.Name, piece.Size, piece.Parent =
		name, if name == "Line" or name == "Thin" then Vector3.new(1, 1, 10) else Vector3.one, drawn
end
local worn = {}
local corner = { x = 0, y = 0, z = 0 }
for _, x in { -20, 20 } do
	table.insert(worn, {
		piece = "Line",
		cell = corner,
		at = CFrame.lookAlong(Vector3.new(x, 20, 0), Vector3.yAxis, Vector3.xAxis),
		scale = Vector3.new(1, 1, 4),
	})
end
table.insert(worn, {
	piece = "Line",
	cell = corner,
	at = CFrame.lookAlong(Vector3.new(0, 40, 0), Vector3.xAxis),
	scale = Vector3.new(1, 1, 4),
})
-- And two edges of a leg on its right side: the shin, and a toe that points back in under the mech.
for _, ends in { { Vector3.new(45, 45, 5), Vector3.new(48, 12, 5) }, { Vector3.new(48, 12, 5), Vector3.new(45, 0, 5) } } do
	local way = ends[2] - ends[1]
	table.insert(worn, {
		piece = "Thin",
		cell = { x = 2, y = 2, z = 0 },
		at = CFrame.lookAlong((ends[1] + ends[2]) / 2, way, Vector3.zAxis),
		scale = Vector3.new(1, 1, way.Magnitude / 10),
		on = drawn,
	})
end

local Looks = require("../src/shared/Looks")

local reduced = { ReducedMotionEnabled = false }
local model = Instance.new("Model")
local modules: { [string]: any } = {
	Detail = require("../src/shared/Detail"),
	BuildRules = require("../src/shared/BuildRules"),
	Looks = Looks,
	Drawing = require("../src/shared/Drawing"),
	Bursts = {},
	MechLooks = {
		pieces = function(id: string)
			return if id == "Blueprint" then drawn else pieces
		end,
		dress = function()
			return worn
		end,
		along = function(from, to)
			local way = to - from
			if way.Magnitude < 0.01 then
				return CFrame.new(from)
			end
			return CFrame.lookAlong(
				(from + to) / 2,
				way,
				if math.abs(way.Unit.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis
			)
		end,
	},
	PartPreview = {
		TURN = 0,
		aim = function() end,
		clear = function(view)
			local old = view:FindFirstChildOfClass("Model")
			if old then
				old:Destroy()
			end
		end,
		-- A mech of two blocks, 60 studs wide and 50 high, that stands on the height 0.
		build = function(view, _, build)
			model = Instance.new("Model")
			for at in build do
				local block = Instance.new("Part")
				block.Name, block.Size = "JunkCube", Vector3.new(30, 50, 40)
				block.CFrame = CFrame.new(if at == 1 then -15 else 15, 25, 0)
				block.Parent = model
			end
			model.Parent = view
		end,
	},
}
local waiter = {}
function waiter.WaitForChild(_, name: string)
	return if modules[name] then name else waiter
end
local services = {
	GuiService = reduced,
	UserInputService = {},
	ReplicatedStorage = waiter,
	RunService = {},
}
local environment: { [string]: any } = {
	script = { Parent = waiter },
	game = {
		GetService = function(_, name: string)
			return services[name]
		end,
	},
	require = function(name: string)
		return modules[name]
	end,
	Random = {
		new = function()
			return {
				NextNumber = function(_, low: number, high: number)
					return low + (high - low) * math.random()
				end,
			}
		end,
	},
}
for _, name in { "CFrame", "Vector2", "Vector3", "Enum", "Instance" } do
	environment[name] = roblox[name]
end
local function read(name: string): any
	-- Lune has no bounding box of its own, so the two blocks of the mech are measured here.
	local source = string.gsub(
		fs.readFile(`src/client/{name}.luau`),
		"model:GetBoundingBox%(%)",
		"CFrame.new(0, 25, 0), Vector3.new(60, 50, 40)"
	)
	source = string.gsub(source, "%(room %* scale%):Max%(size%)", "room * scale")
	return luau.load(source, {
		debugName = name,
		environment = setmetatable(environment, { __index = getfenv() }),
	})()
end
modules.BlueprintShow = read("BlueprintShow")
modules.LookShows = read("LookShows")
local LookStage = read("LookStage")

local view = Instance.new("ViewportFrame")
local stage = LookStage.create(view)
local own = { { id = "JunkCube", paint = { 5, 0, 0, 0 } }, { id = "JunkCube", paint = { 5, 0, 0, 0 } } }
stage.show(own, Looks.list[1])
local function hasMech(): boolean
	local mech = view:FindFirstChild("Mech")
	return mech ~= nil and #mech:GetChildren() == 2
end
local function count(name: string): number
	local scene = view:FindFirstChild("Scene")
	local found = 0
	for _, part in if scene then scene:GetChildren() else {} do
		if part.Name == name and part.Transparency < 1 and part.Size.Y > 0.5 then
			found += 1
		end
	end
	return found
end
assert(hasMech(), "the page doesn't show the player's mech")
assert(own[1].paint[1] == 5, "the page changed the player's own colors")

-- Destroyed: first the mech stands there, then it is gone, and flowers and a tree take its place. Then it starts over.
stage.play("Destroyed")
local sawMech, sawBoth, mostFlowers, sawTree = 0, false, 0, false
for _ = 1, 20 * 12 do
	stage.step(1 / 20)
	local flowers, tree = count("Bloom"), count("Tree")
	assert(hasMech() or flowers + tree > 0 or view:FindFirstChild("Scene"), "the window is empty")
	sawMech += if hasMech() then 1 else 0
	sawBoth = sawBoth or (hasMech() and tree > 0)
	mostFlowers = math.max(mostFlowers, flowers)
	sawTree = sawTree or tree > 0
end
assert(sawMech > 20 and sawTree and mostFlowers >= 10 and not sawBoth, "the mech isn't destroyed as in a match")

-- Arrival: the cage is up before the mech is there, and gone while it still stands there.
stage.play("Arrival")
assert(count("Tree") + count("Bloom") == 0, "the last moment is still there")
local cageFirst, mechAlone = false, false
for _ = 1, 20 * 6 do
	stage.step(1 / 20)
	cageFirst = cageFirst or (count("Cage") == 1 and not hasMech())
	mechAlone = mechAlone or (count("Cage") == 0 and hasMech())
end
assert(cageFirst and mechAlone, "the arrival doesn't open around the mech")

-- Back to a fight: only the mech. And with less motion, one still picture of each moment.
stage.play("Fight")
stage.step(1)
assert(hasMech() and count("Cage") == 0, "the cage stays in a fight")
reduced.ReducedMotionEnabled = true
stage.play("Destroyed")
assert(not hasMech() and count("Tree") == 1, "no picture of the end without motion")

-- Switching to another look: nothing of the last one stays while the next one loads, whatever moment they pick meanwhile.
stage.clear()
assert(not hasMech() and count("Tree") + count("Bloom") == 0, "the last look stays under the name of the next one")
stage.play("Destroyed")
stage.step(1)
assert(not hasMech() and count("Tree") + count("Bloom") == 0, "the last look comes back while the next one loads")
stage.play("Fight")

-- Blueprint arriving: the sheet and the lines are there before the mech, the mech is built into them, and then it stands
-- alone.
reduced.ReducedMotionEnabled = false
stage.show(own, Looks.byId.Blueprint)
stage.play("Arrival")
local function seen(name: string): { any }
	local scene, found = view:FindFirstChild("Scene"), {}
	for _, part in if scene then scene:GetChildren() else {} do
		if part.Name == name and part.Transparency < 1 then
			table.insert(found, part)
		end
	end
	return found
end
local drawnFirst, builtIn, standsAlone = false, false, false
for _ = 1, 20 * 5.8 do
	stage.step(1 / 20)
	local mech = view:FindFirstChild("Mech")
	local built = if mech then #mech:GetChildren() else 0
	drawnFirst = drawnFirst or (#seen("Line") == 3 and built == 0)
	builtIn = builtIn or (#seen("Line") == 3 and built == 2)
	standsAlone = standsAlone or (#seen("Line") == 0 and built == 2)
end
assert(drawnFirst and builtIn and standsAlone, "the mech isn't drawn first and then built")

-- Destroyed: only the lines are left, they end up flat on the paper, the paper gets a stamp, and all of it is rolled up.
stage.play("Destroyed")
-- The leg lies stretched out, with its toe as the farthest point. A toe that lands inside the shin looks like a leg that
-- turned over.
local function reach(line: any): number
	local far = 0
	for _, side in { -0.5, 0.5 } do
		local spot = line.CFrame.Position + line.CFrame.LookVector * line.Size.Z * side
		far = math.max(far, math.sqrt(spot.X ^ 2 + spot.Z ^ 2))
	end
	return far
end
local flat, stamped, rolledUp = false, false, false
for _ = 1, 20 * 4.5 do
	stage.step(1 / 20)
	local lines, paper = seen("Line"), #seen("Strip") + #seen("StripEnd")
	assert(#lines == 0 or not hasMech(), "the lines and the mech are there at once")
	local isFlat = #lines == 3
	for _, line in lines do
		isFlat = isFlat and line.CFrame.Y < 1.1 and math.abs(line.CFrame.LookVector.Y) < 0.01
	end
	if isFlat and paper >= 15 then
		flat = true
		local leg = seen("Thin")
		assert(#leg == 2 and reach(leg[2]) > reach(leg[1]) + 1, "the toe turns over when the drawing folds")
	end
	stamped = stamped or (isFlat and #seen("Stamp1") == 1)
	rolledUp = rolledUp or (#seen("Roll") == 1 and #lines == 0 and #seen("Stamp1") + #seen("Stamp2") == 0 and paper < 4)
end
assert(flat and stamped and rolledUp, `flat {flat}, stamped {stamped}, rolled up {rolledUp}`)
stage.play("Fight")
assert(hasMech(), "the mech isn't back after the end")
print("ok: the shop shows a look on the player's mech, in a fight, arriving and destroyed")

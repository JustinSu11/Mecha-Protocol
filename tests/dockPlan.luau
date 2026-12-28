-- The lift of a mech dock takes a pilot up to the head of any mech, small or big, and never touches one. Justin asked for a
-- lift like MechWarrior 5's in place of the walkways on 2026-12-24. The numbers are on docs/maps/giant-bay.md.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local DockPlan = require("../src/shared/DockPlan")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- The biggest mech and the way out of the bay, in studs.
local MECH, WAY_OUT = 330, 360
-- The tower is 44 studs wide, and turned towards the middle of the dock.
local TOWER = 44
local PILOT = 5

local tower = CFrame.lookAt(Vector3.new(DockPlan.LIFT_X, 0, DockPlan.LIFT_Z), Vector3.new(0, 0, 0))
for _, x in { -TOWER / 2, TOWER / 2 } do
	for _, z in { -TOWER / 2, TOWER / 2 } do
		assert((tower * Vector3.new(x, 0, z)).X > WAY_OUT / 2, "The tower stands in the way out")
	end
end

-- Plugged in, the feet of any avatar stand on the base of the rig, which is 3 studs under its marker. On 2026-12-24 one whose
-- middle is 3.158 up had its toes in the base. A body is as high as its hips and half of its root part, from the soles to the middle.
for _, avatar in { { 2, 2 }, { 2.108, 2.1 }, { 1.4, 1.5 }, { 2.8, 2.3 } } do
	local hips, root = avatar[1], avatar[2]
	local soles = 12 + DockPlan.pilotRise(hips, root) - root / 2 - hips
	assert(
		math.abs(soles - (12 - 3)) < 1e-4,
		`The soles of a pilot with hips at {hips} are {soles - 9} studs off the base`
	)
end
local docksCode = fs.readFile("src/server/Docks.luau")
local home = assert(string.match(docksCode, "function Docks%.bringHome.-\nend"))
assert(
	string.find(home, "pilotRise(humanoid.HipHeight, body.Size.Y)", 1, true),
	"Players don't stand by their own height"
)

local function block(x: number, y: number, z: number, width: number, height: number, depth: number)
	return { at = Vector3.new(x, y, z), half = Vector3.new(width, height, depth) / 2 }
end
-- A mech that is one box, standing in the middle of its dock.
local function box(width: number, tall: number, depth: number)
	return { block(0, tall / 2, 0, width, tall, depth) }
end
-- How far a box around the lift's own axes is from the closest part of a mech, or 0 if it touches one.
local function room(
	blocks,
	height: number,
	reach: number,
	low: number,
	high: number,
	from: number,
	to: number,
	half: number
)
	local closest = math.huge
	for _, part in blocks do
		if part.at.Y + part.half.Y <= height + low or part.at.Y - part.half.Y >= height + high then
			continue
		end
		for x = -half, half, half / 3 do
			for z = from, to, 3 do
				local at = tower * Vector3.new(x, 0, z - reach)
				local besideX = math.max(math.abs(at.X - part.at.X) - part.half.X, 0)
				local besideZ = math.max(math.abs(at.Z - part.at.Z) - part.half.Z, 0)
				closest = math.min(closest, math.sqrt(besideX ^ 2 + besideZ ^ 2))
			end
		end
	end
	return closest
end
-- The platform with its railings and pilots, and the truss that it hangs from.
local function platformRoom(blocks, height: number, reach: number): number
	local half = DockPlan.LIFT_HALF
	return room(blocks, height, reach, 0, 11, -half, half, half)
end
local function armRoom(blocks, height: number, reach: number): number
	return room(blocks, height, reach, 14, 21, -DockPlan.LIFT_HALF, 100, 5)
end

for name, blocks in
	{
		["a tiny one"] = box(20, 30, 20),
		["58 x 110 x 80"] = box(58, 110, 80),
		["80 x 110 x 58"] = box(80, 110, 58),
		["120 in every direction"] = box(120, 120, 120),
		["a flat one"] = box(330, 50, 330),
		["a wide one"] = box(330, 200, 60),
		["a long one"] = box(60, 200, 330),
		["a giant"] = box(304, 330, 80),
		["the biggest"] = box(330, 330, 330),
		-- As in the Studio test of 2026-12-24, where the lift stopped next to its own tower, far from the gun.
		["a table with a gun on a mast"] = { block(0, 90, 0, 328, 30, 320), block(20, 150, 0, 20, 104, 20) },
		["a mast beside the lift"] = { block(0, 60, 0, 80, 120, 80), block(130, 100, -90, 20, 200, 20) },
		["wide shoulders and a small head"] = { block(0, 140, 0, 300, 280, 80), block(0, 305, 0, 40, 50, 40) },
	}
do
	local tall = 0
	for _, part in blocks do
		tall = math.max(tall, part.at.Y + part.half.Y)
	end
	local height, reach = DockPlan.liftStop(blocks)
	local floor = height + DockPlan.LIFT_FLOOR
	-- The pilot stands at the top of the mech, not over it or far below.
	local eyes = floor + PILOT
	assert(eyes <= tall + 6 and eyes > tall - 25, `The lift stops at {floor} for {name}`)
	local close = platformRoom(blocks, height, reach)
	assert(close > 8, `The platform is {close} studs from {name}`)
	assert(close < 50, `The pilot is {close} studs away from the top of {name}`)

	local time = DockPlan.liftTime(height, reach)
	assert(time > 1 and time < 8, `The lift takes {time} seconds for {name}`)
	local y, out = DockPlan.liftAt(height, reach, true, 0)
	assert(y == 0 and out == 0, "It starts on the ground")
	y, out = DockPlan.liftAt(height, reach, true, time * 3)
	assert(math.abs(y - height) < 1e-6 and math.abs(out - reach) < 1e-6, "It arrives and stays there")
	y, out = DockPlan.liftAt(height, reach, false, time * 3)
	assert(y == 0 and out == 0, "It comes back to the ground")
	for step = 0, 60 do
		y, out = DockPlan.liftAt(height, reach, true, time * step / 60)
		assert(y >= 0 and y <= height + 1e-6 and out >= 0 and out <= reach + 1e-6, "It goes past its stop")
		local free = math.min(platformRoom(blocks, y, out), armRoom(blocks, y, out))
		assert(free > 5, `The lift gets within {free} studs of {name} on its way, {y} up and {out} out`)
		local downY, downOut = DockPlan.liftAt(height, reach, false, time * (1 - step / 60))
		assert(math.abs(downY - y) < 1e-6 and math.abs(downOut - out) < 1e-6, "It takes another way down than up")
	end
end

-- It waits on the ground until a mech has driven out: its back is 165 studs behind its middle.
assert(DockPlan.isNear(Vector3.new(0, 100, 0), MECH) and DockPlan.isNear(Vector3.new(30, 100, -MECH / 2 - 100), MECH))
assert(not DockPlan.isNear(Vector3.new(0, 100, -595), MECH), "The lift waits for a mech in the airlock")
assert(not DockPlan.isNear(Vector3.new(820, 100, 0), MECH), "The lift looks at the mech of the next bay")
-- The lane past the docks starts 180 studs in front of their middle.
assert(not DockPlan.isNear(Vector3.new(0, 60, -270), 120), "A mech that walks past in the lane brings the lift down")

-- Justin's mech got stuck on a catwalk of its dock on 2026-12-24. A mech turns around its CPU, so a lopsided one swings
-- out of the middle, and in Studio the posts hooked one that turned before it drove out. So mechs go through every piece
-- of a dock, by the sizes on its design page. The shelves beside it stay solid. tests/giantBay.luau looks at the bay itself.
local function piece(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): (CFrame, Vector3)
	return CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, y1 - y0, z1 - z0)
end
for name, size in
	{
		tower = { 193, 0, -172, 237, 352, -128 },
		["the lift's post"] = { 193, 0, -172, 198, 352, -167 },
		platform = { 50, 90, -50, 68, 99, -32 },
		spine = { 30, 0, 187, 50, 384, 209 },
		rig = { 196, 0, -218, 210, 12, -204 },
		desk = { 208, 0, -206, 225, 6, -189 },
	}
do
	local frame, extents = piece(table.unpack(size))
	for _, turn in { 0, math.pi } do
		assert(DockPlan.isInTheWay(CFrame.Angles(0, turn, 0) * frame, extents), `A mech gets stuck on the {name}`)
	end
end
assert(not DockPlan.isInTheWay(piece(255, 0, 215, 395, 126, 285)), "A mech walks through the shelves beside its dock")
-- The hangar's elevator stands beside the way out of Dock 01. A mech there stepped up it from ledge to ledge and jumped
-- 31 studs, onto its roof. So the server lets mechs through all of it, like a dock. Pilots still stand on it.
local function solid(name: string): any
	return {
		Name = name,
		CollisionGroup = "Default",
		IsA = function(_, class: string)
			return class == "BasePart"
		end,
	}
end
local elevatorParts = { solid("LeftDoor"), solid("Hoist") }
-- The plinths of the walls in the bay for mechs of 33 cubes, which would trip a mech that drives along a wall.
local plinth, wall = solid("WallFoot"), solid("Wall")
local function holds(children: { [string]: any }, all: { any }?): any
	return {
		FindFirstChild = function(_, name: string)
			return children[name]
		end,
		GetChildren = function()
			return {}
		end,
		GetDescendants = function()
			return all or {}
		end,
	}
end
local yard = holds({
	HangarRing = holds({ Docks = holds({}) }, { plinth, wall }),
	Elevator = holds({}, elevatorParts),
})
local event = { Connect = function() end }
local modules: { [string]: any } = {
	DockPlan = DockPlan,
	MechAssembly = { DOCKS = "Docks" },
}
local reach = setmetatable({}, {
	__index = function(_, name: string)
		return name
	end,
})
local Docks = luau.load(fs.readFile("src/server/Docks.luau"), {
	environment = {
		game = {
			GetService = function(_, name: string): any
				if name == "ReplicatedStorage" then
					return { Shared = reach }
				end
				return {
					PlayerAdded = event,
					PlayerRemoving = event,
					GetPlayers = function()
						return {}
					end,
				}
			end,
		},
		script = { Parent = reach },
		require = function(name: string): any
			return modules[name] or {}
		end,
		Instance = {
			new = function()
				return {}
			end,
		},
		workspace = {},
		CFrame = CFrame,
		Vector3 = Vector3,
	},
})()
Docks.start(yard)
for _, part in elevatorParts do
	assert(part.CollisionGroup == "Docks", `A mech can still climb the elevator's {part.Name}`)
end
assert(plinth.CollisionGroup == "Docks", "A mech gets stuck on the plinth of a wall")
assert(wall.CollisionGroup == "Default", "A mech drives through the hangar's walls")

print("ok: the lift takes a pilot to the head of any mech, and no mech gets stuck in a dock")

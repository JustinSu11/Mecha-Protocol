-- The bridge, the walkways and the lift of a mech dock leave a mech its room, and take players where they lead. The numbers
-- come from docs/maps/dock-design.md: a mech is at most 120 studs wide, its way out is 128, and the walkways are 44 and
-- 80 studs up.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local DockPlan = require("../src/shared/DockPlan")
local MechLayout = require("../src/shared/MechLayout")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local MECH, WAY_OUT = 120, 128
local LOW, HIGH = 44, 80

assert(DockPlan.LOW == LOW and DockPlan.HIGH == HIGH, "The walkways are at hip and shoulder height")
assert(DockPlan.IN * 2 == WAY_OUT, "The walkways leave the way out free")
assert(DockPlan.IN == DockPlan.BRIDGE, "The two halves of the closed bridge meet, with no gap to step over")
assert(math.abs(DockPlan.FRONT) - 18 >= MECH / 2, "The closed bridge stays out of the mech's own space")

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

-- Where a point of a bridge half ends up on the ground. Closed, a half reaches from the walkway to the middle.
local function turned(side: number, x: number, z: number, open: number): (number, number)
	local angle = DockPlan.bridgeTurn(side, open)
	local hx, hz = side * DockPlan.HINGE_X, DockPlan.HINGE_Z
	local dx, dz = x - hx, z - hz
	-- The same turn as CFrame.Angles(0, angle, 0).
	return hx + dx * math.cos(angle) + dz * math.sin(angle), hz - dx * math.sin(angle) + dz * math.cos(angle)
end
for _, side in { -1, 1 } do
	for _, x in { DockPlan.IN, DockPlan.IN - DockPlan.BRIDGE } do
		for _, z in { DockPlan.FRONT, DockPlan.FRONT + 18 } do
			local sx, sz = turned(side, side * x, z, 0)
			assert(math.abs(sx - side * x) < 1e-6 and math.abs(sz - z) < 1e-6, "A closed bridge stands as it was built")
			local ox, oz = turned(side, side * x, z, 1)
			assert(side * ox >= WAY_OUT / 2 - 1e-6, `An open bridge stands in the way out, at {ox}`)
			assert(oz <= DockPlan.FRONT + 1e-6, "An open bridge points to the airlock")
			-- On its way it never sweeps through a docked mech.
			for step = 0, 20 do
				local mx, mz = turned(side, side * x, z, step / 20)
				assert(math.abs(mx) > MECH / 2 or math.abs(mz) > MECH / 2, "The bridge sweeps through the mech")
			end
		end
	end
end

-- The bridge closes for people up there, and for nobody else.
local function up(x: number, y: number, z: number): boolean
	return DockPlan.isUp(Vector3.new(x, y, z))
end
assert(up(73, HIGH + 3, 0), "Beside the mech on the upper walkway")
assert(up(0, HIGH + 3, 73), "Behind the mech")
assert(up(0, HIGH + 3, -73), "On the bridge")
assert(up(-119, HIGH + 3, 40), "At the top of the stairs")
assert(up(100, HIGH + 3, 34), "Coming out of the lift")
assert(not up(73, LOW + 3, 0), "The lower walkway doesn't need the bridge")
assert(not up(95, 3, -91), "Neither does the pilot at the rig")
assert(not up(73, HIGH + 3, -300), "Nor someone in the air over the walkway of the hangar")

-- The lift stops level with the floors it serves: 1.4 studs is the car's own floor.
local FLOORS = { 1.4, LOW, HIGH }
for stop, floor in FLOORS do
	assert(math.abs(DockPlan.liftHeight(stop, stop, 0) + 1.4 - floor) < 0.05, `The lift misses floor {stop}`)
end
for from = 1, 3 do
	for to = 1, 3 do
		if from ~= to then
			local time = DockPlan.liftTime(from, to)
			assert(time > 1 and time < 6, `From {from} to {to} takes {time} seconds`)
			assert(DockPlan.liftHeight(from, to, 0) == DockPlan.STOPS[from], "It starts at its stop")
			assert(math.abs(DockPlan.liftHeight(from, to, time) - DockPlan.STOPS[to]) < 1e-9, "It arrives in time")
			assert(math.abs(DockPlan.liftHeight(from, to, time * 5) - DockPlan.STOPS[to]) < 1e-9, "And it stays there")
		end
	end
end

-- Justin's mech got stuck on a catwalk of its dock on 2026-12-24. A mech turns around its CPU, so a lopsided one swings
-- out of the middle, and in Studio the posts hooked one that turned before it drove out. So nothing solid stands between
-- the wall behind a dock and its airlock, in a lane wide enough for the biggest mech the rules allow to turn in.
local LANE = 150
assert(LANE >= math.sqrt(2) * MechLayout.MAX_SIZE / 2, "The biggest mech can't turn around between the shelves")
-- Where the wall behind a dock and its pillars start, and where the airlock starts.
local WALL, AIRLOCK = 80, -290
local function box(frame: CFrame, size: Vector3): (Vector3, Vector3)
	local half = Vector3.new(0, 0, 0)
	for axis, way in { X = frame.RightVector, Y = frame.UpVector, Z = frame.LookVector } do
		local long = (size :: any)[axis] / 2
		half += Vector3.new(math.abs(way.X) * long, math.abs(way.Y) * long, math.abs(way.Z) * long)
	end
	return frame.Position - half, frame.Position + half
end
type Piece = { path: string, canCollide: boolean, size: { number }, cf: { number } }
local function solidsOf(parts: { Piece }): { { path: string, frame: CFrame, size: Vector3 } }
	local solids = {}
	for _, part in parts do
		if part.canCollide then
			local size = Vector3.new(part.size[1], part.size[2], part.size[3])
			table.insert(solids, { path = part.path, frame = CFrame.new(table.unpack(part.cf)), size = size })
		end
	end
	return solids
end

-- The old docks, which 31 of the 32 still are: every solid piece of one and of its bay, as they stand in the game.
local map = serde.decode("json", fs.readFile("docs/maps/dock01.json"))
local dock = solidsOf(map.dock.parts)
assert(#dock > 50, `Only {#dock} solid pieces in the old dock`)
for _, piece in dock do
	assert(DockPlan.isInTheWay(piece.frame, piece.size), `A mech gets stuck on {piece.path}`)
end
for _, piece in solidsOf(map.bay.parts) do
	local low, high = box(piece.frame, piece.size)
	-- The ground is lower than 1 stud, and the roof is higher than any mech.
	local isLevel = high.Y < 1 or low.Y > MechLayout.MAX_SIZE + 5
	local isBeside = low.X >= LANE or high.X <= -LANE or low.Z >= WALL or high.Z <= AIRLOCK
	-- The game lets mechs through the sign post of each bay by its name (src/server/Docks.luau). The braces of the wall's
	-- pillars lean out over the dock, and are higher than a mech where they do.
	local isPassed = string.find(piece.path, "Signpost$") or string.find(piece.path, "Kicker$")
	assert(isLevel or isBeside or isPassed, `A mech gets stuck on {piece.path}`)
end

-- The new dock, by the sizes on its design page: walkways at both heights around three sides, their railings, the bridge
-- with its gates, the posts, the stairs, the lift, the rig and the desk. The shelves beside it stay solid.
local function piece(x0: number, y0: number, z0: number, x1: number, y1: number, z1: number): (CFrame, Vector3)
	return CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), Vector3.new(x1 - x0, y1 - y0, z1 - z0)
end
for name, size in
	{
		["lower walkway"] = { 64, 43, -44, 82, 44, 82 },
		["upper walkway"] = { 64, 79, -82, 82, 80, 82 },
		["walkway behind it"] = { -64, 79, 64, 64, 80, 82 },
		railing = { 81, 80, -44, 82, 85, 44 },
		gate = { 64, 80, -82, 65, 89, -64 },
		bridge = { 0, 79, -82, 64, 80, -64 },
		post = { 85.5, 0, -57, 98.5, 150, -43 },
		spine = { 30, 0, 82, 50, 190, 104 },
		stairs = { 114, 0, 0, 124, 23, 34 },
		lift = { 102, 0, 22, 126, 110, 23 },
		rig = { 88, 0, -98, 102, 12, -84 },
		desk = { 81, 0, -68, 89, 10, -64 },
	}
do
	local frame, extents = piece(table.unpack(size))
	for _, turn in { 0, math.pi } do
		assert(DockPlan.isInTheWay(CFrame.Angles(0, turn, 0) * frame, extents), `A mech gets stuck on the {name}`)
	end
end
assert(not DockPlan.isInTheWay(piece(166, 0, 24, 306, 126, 94)), "A mech walks through the shelves beside its dock")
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
	HangarRing = holds({ Docks = holds({}) }),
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

print("ok: the bridge clears the way out, the lift meets both walkways, and no mech gets stuck in a dock")

--!strict
-- MEASUREMENT BRANCH ONLY, never merged. Mechs from the new body blocks, shapes and rods.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Chassis = require("./Chassis")
local Parts = require("./Parts")
local StarterKit = require("./StarterKit")

local BodyBench = {}

local LOW, HIGH = { x = -6, y = -1, z = -6 }, { x = 5, y = 5, z = 5 }
local GRADES = {
	"Junk",
	"Salvage",
	"Street",
	"Riot",
	"Military",
	"Siege",
	"Warlord",
	"Colossus",
	"Cataclysm",
	"Extinction",
	"God",
	"Forbidden",
}
BodyBench.SHAPES = {
	"JunkSlope",
	"JunkCorner",
	"JunkInnerCorner",
	"JunkPyramid",
	"JunkPoint",
	"JunkCutCorner",
	"JunkRoundSlope",
	"JunkRoundCorner",
	"JunkRoundInner",
	"JunkHollowSlope",
	"JunkHollowCorner",
	"JunkHollowInner",
	"JunkCone",
}
BodyBench.RODS = { "JunkShortRod", "JunkRod", "JunkLongRod", "JunkRodElbow", "JunkRodHub" }

local function inside(c: MechLayout.Cell): boolean
	return c.x >= LOW.x and c.x <= HIGH.x and c.y >= LOW.y and c.y <= HIGH.y and c.z >= LOW.z and c.z <= HIGH.z
end

-- Adds parts on free sides of what is there. `pick` names the next part, or nothing when the mech is done.
local function grow(
	build: BuildRules.Build,
	faces: { number },
	pick: (number) -> string?,
	allow: ((MechLayout.Cell) -> boolean)?
)
	local each, owner = MechLayout.cells(build)
	local queue: { MechLayout.Cell } = {}
	for index, placed in build do
		if MechLayout.holds(placed.id) then
			table.move(each[index], 1, #each[index], #queue + 1, queue)
		end
	end
	local at = 1
	while queue[at] do
		local c = queue[at]
		for _, face in faces do
			local id = pick(#build)
			if not id then
				return
			end
			local out = MechLayout.faceOut(face)
			local cell = { x = c.x + out.x, y = c.y + out.y, z = c.z + out.z }
			local _, cells = MechLayout.gridSpot(id, cell, face)
			local fits = true
			for _, one in cells do
				fits = fits and inside(one) and (not allow or allow(one)) and not owner[MechLayout.cellKey(one)]
			end
			if fits then
				table.insert(build, { id = id, cell = cell, face = face })
				for _, one in cells do
					owner[MechLayout.cellKey(one)] = #build
					if id == "JunkCube" or string.find(id, "Frame$") then
						table.insert(queue, one)
					end
				end
			end
		end
		at += 1
	end
end

function BodyBench.build(kind: string, most: number): BuildRules.Build
	local build = table.clone(StarterKit.build)
	if kind == "armed" then
		-- Twelve guns of several grades go on first, so there is room for them.
		local guns = { "MilitaryScattergun", "WarlordRailgun", "GodScattergun", "JunkCannon" }
		local start = #build
		grow(build, { 1, 2, 3, 5, 6 }, function(count: number): string?
			return if count < start + 12 then guns[count % #guns + 1] else nil
		end)
		kind = "shapes"
	end
	local cubes = if kind == "shapes" then most * 2 // 3 elseif kind == "mostly shapes" then most * 2 // 5 else most
	grow(
		build,
		{ 1, 2, 3, 4, 5, 6 },
		function(count: number): string?
			if count >= cubes then
				return nil
			end
			return if kind == "frames" then `{GRADES[count % 12 + 1]}Frame` else "JunkCube"
		end,
		if kind == "mostly shapes"
			-- One floor with posts on it, so most cells are next to a cube and free for a shape.
			then function(c: MechLayout.Cell): boolean
				return c.y == 0 or (c.x % 2 == 0 and c.z % 2 == 0)
			end
			else nil
	)
	if kind == "shapes" or kind == "mostly shapes" then
		grow(build, { 1, 2, 3, 4, 5, 6 }, function(count: number): string?
			return if count < most then BodyBench.SHAPES[count % #BodyBench.SHAPES + 1] else nil
		end)
	end
	return (MechLayout.tidy(build))
end

-- The starter mech with its frames in five grades, all nine shapes on top and rods at its sides.
function BodyBench.show(): BuildRules.Build
	local build = table.clone(StarterKit.build)
	for at, grade in { "Military", "Siege", "Warlord", "God", "Forbidden" } do
		local placed = table.clone(build[at + 1])
		placed.id = `{grade}Frame`
		build[at + 1] = placed
	end
	local shapes = #build
	grow(build, { 1 }, function(count: number): string?
		return BodyBench.SHAPES[count - shapes + 1]
	end)
	local rods = #build
	grow(build, { 5, 6, 3, 4 }, function(count: number): string?
		return BodyBench.RODS[count - rods + 1]
	end)
	return (MechLayout.tidy(build))
end

-- The same mech with its blocks in all four kinds: cubes by floor, so they still join, and the rest in turn.
function BodyBench.mixed(build: BuildRules.Build): BuildRules.Build
	local mixed = table.clone(build)
	for index, placed in build do
		local cell = placed.cell
		local turn = if placed.id == "JunkCube" and cell then cell.y else index
		local id = Parts.inKind(placed.id, Chassis.KINDS[turn % #Chassis.KINDS + 1].name)
		if id then
			local copy = table.clone(placed)
			copy.id = id
			mixed[index] = copy
		end
	end
	return mixed
end

-- A small body in one kind, with its top floor painted, to compare with docs/screens/robocraft/block-kinds.jpg.
function BodyBench.kind(name: string): BuildRules.Build
	local build = BodyBench.build("shapes", 90)
	for index, placed in build do
		local id = Parts.inKind(placed.id, name)
		if id then
			local copy = table.clone(placed)
			copy.id = id
			if copy.cell and copy.cell.y >= 1 then
				copy.paint = { 4, 4, 4 }
			end
			build[index] = copy
		end
	end
	return build
end

return BodyBench

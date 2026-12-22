-- No dock hides or blocks the way into a practice arena, in the ring as it stands in the shared place.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local serde = require("@lune/serde")

local Entrances = luau.load(fs.readFile("models/map/entrances.luau"))()
local WALKWAY = 3490

-- Made-up bays first, so a broken rule can't pass.
local door = { name = "the door", left = 138, right = 338, out = 3755 }
local function dock(at: number)
	return { name = "a dock", left = at - 125, right = at + 125, near = 3596, far = 3735, tall = 100 }
end
assert(#Entrances.problems(door, {}, WALKWAY) == 0, "An empty bay is fine")
assert(#Entrances.problems(door, { dock(238) }, WALKWAY) == 3, "A dock in the doorway blocks it and hides it both ways")
assert(
	#Entrances.problems(door, { dock(0) }, WALKWAY) == 2,
	"A dock 13 studs beside the door is too close and hides it"
)
assert(#Entrances.problems(door, { dock(-210) }, WALKWAY) == 0, "A dock at the far side of the bay is fine")

local layout = serde.decode("json", fs.readFile("docs/maps/hangar-layout.json"))

-- Turns a box in the world into one along the wall of a bay. `out` and `along` are the directions of that bay.
local function boxIn(name: string, cf: { number }, size: { number }, out: { number }, along: { number })
	local x = cf[1] * along[1] + cf[3] * along[2]
	local z = cf[1] * out[1] + cf[3] * out[2]
	local wide, deep, tall = 0, 0, 0
	for axis = 1, 3 do
		local ax, ay, az = cf[3 + axis], cf[6 + axis], cf[9 + axis]
		wide += math.abs(ax * along[1] + az * along[2]) * size[axis]
		deep += math.abs(ax * out[1] + az * out[2]) * size[axis]
		tall += math.abs(ay) * size[axis]
	end
	return {
		name = name,
		left = x - wide / 2,
		right = x + wide / 2,
		near = z - deep / 2,
		far = z + deep / 2,
		tall = cf[2] + tall / 2,
	}
end

local problems: { string } = {}
local doors = 0
local function look(name: string, header: any)
	local dx, dz = header.cf[1], header.cf[3]
	-- The direction of the nearest of the 32 bays.
	local turn = math.pi / 16
	local angle = math.round(math.atan2(dx, dz) / turn) * turn
	local out, along = { math.sin(angle), math.cos(angle) }, { math.cos(angle), -math.sin(angle) }
	local frame = boxIn(name, header.cf, header.s, out, along)
	local boxes = {}
	for _, place in layout.docks do
		local spot = place.MechSpot
		local at = boxIn(place.name, spot.cf, { spot.s[1], 120, spot.s[3] }, out, along)
		if at.near > 0 and math.abs(at.left) < 1500 then
			at.tall = 120
			table.insert(boxes, at)
			for _, thing in place.standing do
				table.insert(boxes, boxIn(place.name, thing.cf, thing.s, out, along))
			end
		end
	end
	doors += 1
	-- The frame of the door is as deep as its wall, so the doorway starts at its near side.
	local way = { name = name, left = frame.left, right = frame.right, out = frame.near }
	table.move(Entrances.problems(way, boxes, WALKWAY), 1, 9, #problems + 1, problems)
end

for _, arena in layout.practice do
	for _, part in arena.parts do
		if part.n == "Header" then
			look(arena.name, part)
		end
	end
end
assert(doors == 8, `Found {doors} practice doorways instead of 8`)
if layout.testTrack then
	-- The gate behind Dock01, between the two walls beside it.
	look("the test track", { cf = { 0, 180, 3784, 1, 0, 0, 0, 1, 0, 0, 0, 1 }, s = { 160, 12, 16 } })
end
assert(#problems == 0, `Docks are in the way:\n{table.concat(problems, "\n")}`)
print("ok: every practice doorway is clear and can be seen from the walkway, both ways")

--!strict
-- Justin asked on 2026-12-23 that the crate films make sense with our map. The crate lands in the yard in front of the
-- player's own gate: docs/maps/giant-bay.md has 32 bays around the yard, with their gates 3,202 studs from its middle and
-- their docks 4,170 studs. In the film he approved, a mast with floodlights stands to the left of the gate. In the yard every
-- second gate has one there (giant_yard.luau builds them after bays 2, 4, 6...), so for the others it is the gate beside it.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Vector3 = roblox.Vector3
local FilmPlace = luau.load(fs.readFile("src/shared/FilmPlace.luau"), {
	environment = setmetatable({ CFrame = roblox.CFrame, Vector3 = Vector3 }, { __index = getfenv() }),
})()

local middle = Vector3.new(1000, 12, -500)
for bay = 1, 32 do
	local function wayTo(number: number): (any, any)
		local angle = math.rad((number - 1) * 11.25)
		return Vector3.new(math.sin(angle), 0, math.cos(angle)), Vector3.new(math.cos(angle), 0, -math.sin(angle))
	end
	local dock, beside = wayTo(bay)
	-- A mech never stands exactly in the middle of its dock, and its own middle is far above the floor.
	local mech = middle + dock * 4170 + beside * 40 + Vector3.new(0, 160, 0)
	local place = FilmPlace.landing(middle, mech)
	local spot = place.Position - middle
	assert(math.abs(spot.Y) < 0.01, `bay {bay}: the crate doesn't land on the yard's floor`)
	-- The gate it lands at: the own one if it has the mast on its left, else a neighbor.
	local near = 0
	for _, gate in { bay, bay - 1, bay + 1 } do
		local _, along = wayTo(gate)
		if math.abs(spot:Dot(along)) < 1 then
			near = gate
		end
	end
	assert(near ~= 0, `bay {bay}: the crate lands between two gates, or far from the player's own`)
	assert(near % 2 == 0, `bay {bay}: the crate lands at a gate with a guard tower on its left`)
	assert(
		near == bay or bay % 2 == 1,
		`bay {bay}: the crate doesn't land at the player's own gate, which has the mast`
	)
	local out = wayTo(near)
	local forward = spot:Dot(out)
	assert(
		forward > 2300 and forward < 3202 - 200,
		`bay {bay}: the crate lands {forward} studs out, not before the gate`
	)
	assert(place.LookVector:Dot(out) < -0.999, `bay {bay}: the film looks the wrong way`)
	-- The number that the film shows over the gate, where the black hole bends it.
	assert(
		FilmPlace.number(place) == near,
		`bay {bay}: the film shows the number {FilmPlace.number(place)}, not {near}`
	)
end
print("ok: a crate's film plays in front of the player's own gate")

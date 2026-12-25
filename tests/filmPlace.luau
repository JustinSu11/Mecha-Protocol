--!strict
-- Justin asked on 2026-12-23 that the crate films make sense with our map. The crate lands in the yard in front of the
-- player's own gate: docs/maps/giant-bay.md has 32 bays around the yard, with their gates 3,202 studs from its middle and
-- their docks 4,170 studs.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Vector3 = roblox.Vector3
local FilmPlace = luau.load(fs.readFile("src/shared/FilmPlace.luau"), {
	environment = setmetatable({ CFrame = roblox.CFrame, Vector3 = Vector3 }, { __index = getfenv() }),
})()

local middle = Vector3.new(1000, 12, -500)
for bay = 1, 32 do
	local angle = math.rad((bay - 1) * 11.25)
	local out = Vector3.new(math.sin(angle), 0, math.cos(angle))
	local along = Vector3.new(math.cos(angle), 0, -math.sin(angle))
	-- A mech never stands exactly in the middle of its dock, and its own middle is far above the floor.
	local mech = middle + out * 4170 + along * 40 + Vector3.new(0, 160, 0)
	local place = FilmPlace.landing(middle, mech)
	local spot = place.Position - middle
	assert(math.abs(spot.Y) < 0.01, `bay {bay}: the crate doesn't land on the yard's floor`)
	local forward = spot:Dot(out)
	assert(math.abs(spot:Dot(along)) < 1, `bay {bay}: the crate lands beside the gate, not in front of it`)
	assert(
		forward > 2300 and forward < 3202 - 200,
		`bay {bay}: the crate lands {forward} studs out, not before the gate`
	)
	assert(place.LookVector:Dot(out) < -0.999, `bay {bay}: the film looks the wrong way`)
end
print("ok: a crate's film plays in front of the player's own gate")

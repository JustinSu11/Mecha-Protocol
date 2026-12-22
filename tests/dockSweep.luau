--!strict
-- The dock's clamp lights sweep evenly on both sides of the way out. In a playtest the pairs were offset: 0 with -30
-- degrees, then +30 with -60. Danny's agent asked for 0 alone, then five mirrored pairs, then 180 alone.
local DockSweep = require("../src/shared/DockSweep")

local function expect(degrees: { number }, wanted: string, label: string)
	local angles = {}
	for _, each in degrees do
		table.insert(angles, math.rad(each))
	end
	local found = {}
	for _, step in DockSweep.steps(angles) do
		local names = {}
		for _, index in step do
			table.insert(names, degrees[index])
		end
		table.sort(names)
		table.insert(found, table.concat(names, " "))
	end
	assert(table.concat(found, ", ") == wanted, `{label}: {table.concat(found, ", ")}`)
end

-- A clamp behind the mech can read as 180 or -180, and none is placed to the last digit.
local even = "0, -30 30, -60 60, -90 90, -120 120, -150 150, "
expect({ 0, 30, 60, 90, 120, 150, 180, -150, -120, -90, -60, -30 }, `{even}180`, "today's docks")
expect({ -30, -60, -90, -120, -150, -180, 150, 120, 90, 60, 30, 0 }, `{even}-180`, "the other way round")
expect({ 0.01, 29.99, -30.01, -179.99 }, "0.01, -30.01 29.99, -179.99", "clamps a little off")
-- The new dock has a clamp on each side of the way out and none on it.
expect(
	{ 15, 45, 75, 105, 135, 165, -165, -135, -105, -75, -45, -15 },
	"-15 15, -45 45, -75 75, -105 105, -135 135, -165 165",
	"the new dock"
)
-- With streaming on, some clamps arrive later than others.
expect({ 30, -60, 60 }, "30, -60 60", "a dock that is still arriving")
print("ok: the dock's clamp lights pair up across the way out")

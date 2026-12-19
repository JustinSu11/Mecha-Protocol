-- Follows a lobbed shell with the real curve.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local Vector3 = roblox.Vector3
local Lob = luau.load(fs.readFile("src/shared/Lob.luau"), { environment = { Vector3 = Vector3 } })()

local from = Vector3.new(10, 60, -20)
for _, to in { Vector3.new(60, 0, 0), Vector3.new(900, 30, 400), Vector3.new(-2400, 120, 500), from } do
	assert((Lob.at(from, to, 0) - from).Magnitude < 1e-2 and (Lob.at(from, to, 1) - to).Magnitude < 1e-2)
	local top = -math.huge
	for step = 1, 99 do
		local at = Lob.at(from, to, step / 100)
		assert(at.Y > (from:Lerp(to, step / 100)).Y, "The shell dips under a straight line")
		top = math.max(top, at.Y)
	end
	-- It clears a 100-stud mech next to the gun, and stays under the dome.
	assert(top > 150 and top < 900, `The shell flies {top} studs high`)
	-- It comes down from above, so the mark is below it at the end.
	local last = to - Lob.at(from, to, 0.97)
	assert(-last.Y > 5 * Vector3.new(last.X, 0, last.Z).Magnitude, `It lands at a slant: {last}`)
end
print("ok: a lobbed shell leaves its tube, flies over and comes down on its spot from above")

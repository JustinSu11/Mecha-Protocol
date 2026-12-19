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

-- Shells share a mark only if it tells a pilot the same about both.
local function warning(friendly: boolean, radius: number, x: number, landsAt: number)
	return { friendly = friendly, radius = radius, to = Vector3.new(x, 0, 0), landsAt = landsAt }
end
local first = warning(true, 50, 0, 2)
assert(Lob.isSame(first, warning(true, 50, 0.01, 2.001)), "One salvo shows one mark")
assert(not Lob.isSame(first, warning(false, 75, 0, 2.25)), "A friendly shell hides a hostile one that lands later")
assert(not Lob.isSame(first, warning(false, 50, 0, 2)), "A friendly shell hides a hostile one")
assert(not Lob.isSame(first, warning(true, 75, 0, 2)), "A small burst hides a wide one")
assert(not Lob.isSame(first, warning(true, 50, 5, 2)) and not Lob.isSame(first, warning(true, 50, 0, 2.25)))
print("ok: a lobbed shell leaves its tube, flies over and comes down on its spot from above")

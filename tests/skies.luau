-- Every sky is bright daylight, as "Skies" in docs/DESIGN.md says: the sun stands at least 30 degrees high, and the shade
-- gets at least half as much light as Roblox allows.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local environment = setmetatable({ Color3 = roblox.Color3, Vector3 = roblox.Vector3 }, { __index = getfenv() })
local Skies = luau.load(fs.readFile("src/shared/Skies.luau"), { environment = environment })()

local names = Skies.names()
assert(#names >= 2, "The sky changes every match, so there have to be at least two")
for _, name in names do
	local sky = Skies.list[name]
	-- Roblox's sun rises at 6, stands highest at 12 and sets at 18.
	local height = 90 - math.abs(sky.clock - 12) * 15
	assert(height >= 30, `{name}: the sun stands {height} degrees high, so heaps shade the ground like at sunset`)
	-- Measured in Studio: up to here a mech keeps at least 70% of its contrast across the hangar's yard, 6,400 studs away.
	assert(sky.air.density <= 0.12, `{name}: the haze hides a mech on the other side of the yard`)
	for _, light in { sky.ambient, sky.outdoors } do
		local mean = (light.R + light.G + light.B) / 3
		assert(mean >= 0.5, `{name}: the shade gets {mean} of the light, so dark mechs lose their shape in it`)
	end
end
for _, dark in { "FloodlitNight", "ToxicPall", "RustSunset" } do
	assert(not Skies.list[dark], `{dark} is one of the dark skies Justin wants out`)
end
print(`ok: {#names} skies, all of them bright daylight`)

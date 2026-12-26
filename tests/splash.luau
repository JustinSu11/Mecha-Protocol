--!strict
local Parts = require("../src/shared/Parts")
local MechLayout = require("../src/shared/MechLayout")
local Splash = require("../src/shared/Splash")

assert(Splash.share(0, 30) == 1 and Splash.share(30, 30) == 0.25 and Splash.share(30.1, 30) == 0)
assert(math.abs(Splash.share(15, 30) - 0.625) < 1e-9)

-- A launcher hits less hard than a cannon and more often.
local launcher, mortar, cannon = Parts.list.JunkLauncher.gun, Parts.list.JunkMortar.gun, Parts.list.JunkCannon.gun
assert(launcher and mortar and cannon and launcher.splash == 44 and not launcher.lob)
assert(launcher.damage < cannon.damage and launcher.cooldown < cannon.cooldown)
-- A mortar is the only weapon that falls from above. It takes long enough to land that every mech can get out of it: the
-- slowest one covers more than its burst in that time, one on skating legs by skating.
assert(mortar.lob == 2 and mortar.splash == 80 and mortar.range > cannon.range)
local slowest = math.huge
for _, part in Parts.list do
	if part.kind == "Movement" and part.speed then
		slowest = math.min(slowest, if part.skate then part.skate.speed else part.speed)
	end
end
assert(slowest * mortar.lob > mortar.splash, `The slowest mech moves {slowest * mortar.lob} studs before a shell lands`)
for id, part in Parts.list do
	local gun = part.gun
	assert(not gun or not gun.lob or gun.splash, `{id} falls from above without a burst`)
end
local wide, quick = Parts.list.StreetLauncher.gun, Parts.list.StreetMortar.gun
assert(wide and wide.splash == 66 and quick and quick.lob == 1.2 and quick.splash == 80)
print("ok: bursts get weaker toward the edge, and a mortar can be dodged")
-- It starts above the tallest mech, or it would come out of the middle of one.
assert(Splash.DROP > MechLayout.MAX_SIZE)

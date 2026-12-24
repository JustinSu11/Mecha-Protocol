--!strict
local Parts = require("../src/shared/Parts")
local Splash = require("../src/shared/Splash")

assert(Splash.share(0, 30) == 1 and Splash.share(30, 30) == 0.25 and Splash.share(30.1, 30) == 0)
assert(math.abs(Splash.share(15, 30) - 0.625) < 1e-9)

-- A launcher hits one part less hard than a cannon, and makes up for it on the parts around it.
local launcher, mortar, cannon = Parts.list.JunkLauncher.gun, Parts.list.JunkMortar.gun, Parts.list.JunkCannon.gun
assert(launcher and mortar and cannon and launcher.splash == 30 and not launcher.lob)
assert(launcher.damage / launcher.cooldown < cannon.damage / cannon.cooldown and launcher.range < cannon.range)
-- A mortar is the only weapon that falls from above. It takes long enough to land that a mech can walk out of it:
-- the slowest legs cover more than its burst in that time.
assert(mortar.lob == 2 and mortar.splash == 50 and mortar.range > cannon.range)
local slowest = math.huge
for _, part in Parts.list do
	if part.kind == "Movement" and part.speed then
		slowest = math.min(slowest, part.speed)
	end
end
assert(slowest * mortar.lob > mortar.splash, `The slowest mech moves {slowest * mortar.lob} studs before a shell lands`)
for id, part in Parts.list do
	local gun = part.gun
	assert(not gun or not gun.lob or gun.splash, `{id} falls from above without a burst`)
end
local wide, quick = Parts.list.StreetLauncher.gun, Parts.list.StreetMortar.gun
assert(wide and wide.splash == 45 and quick and quick.lob == 1.2 and quick.splash == 50)
-- One mortar needs more than a minute for a mech with every cube it can have, which it used to destroy in 10 seconds. The
-- starter mech still falls to three shells. That is the choice Justin was shown on 2026-12-24.
local Damage = require("../src/shared/Damage")
local function shells(build: any): number
	local whole = Damage.wholeHealth(Damage.new(build))
	return math.ceil(whole * (1 - Damage.EXPLODES_AT) / (Splash.MOST * mortar.damage))
end
local huge, small = shells(require("../src/shared/LoadTestBuild")()), shells(require("../src/shared/StarterKit").build)
assert((huge - 1) * mortar.cooldown >= 60, `One mortar destroys a huge mech in {(huge - 1) * mortar.cooldown} seconds`)
assert(small == 3, `The starter mech takes {small} shells`)
print("ok: bursts get weaker toward the edge, and a mortar can be dodged")

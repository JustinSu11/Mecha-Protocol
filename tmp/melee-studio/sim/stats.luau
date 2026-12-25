--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local MechStats = require("../../../src/shared/MechStats")
local find = require("../../../src/shared/ReadyBuilds").find
local enemies = serde.decode("json", fs.readFile("/tmp/enemies.json"))
for n, b in { buzz = find("ready-buzzsaw").build, gorilla = find("ready-gorilla").build, gunCarBig = enemies.gunCarBig, gunWalkerBig = enemies.gunWalkerBig, gunCar = enemies.gunCar, gunWalker = enemies.gunWalker } do
	local s = MechStats.of(b)
	local l = n
	for _, k in { "speed", "turnRate", "weight", "heft", "hold", "steer", "balance", "stance", "height" } do l ..= ` {k}={s[k]}` end
	print(l, `push {s.push.x} {s.push.y} {s.push.z}`)
end

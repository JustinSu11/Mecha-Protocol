--!nocheck
-- Both ready-made mechs with other numbers, on open ground and on the Studio floor.
-- usage: lune run tune <runs> <buzzsaw|gorilla> <name=value,...> ...
local fs, serde = require("@lune/fs"), require("@lune/serde")
local A = require("@lune/process").args
local Parts = require("../../../src/shared/Parts")
local Saw = require("../../../src/shared/Saw")
local Duel = require("./duel")
local BotBrain = require("../../../src/server/BotBrain")
local find = require("../../../src/shared/ReadyBuilds").find
local enemies = serde.decode("json", fs.readFile("/tmp/enemies.json"))
local runs, who = tonumber(A[1]), A[2]
local small = string.sub(who, 1, 5) == "small"
if small then who = string.sub(who, 6) end
local old = require("../../../src/server/BotBuilds").strong[1]
local mech, others = if who == "old" then old.build or old else find("ready-" .. who).build, if who == "buzzsaw" then { "gunCarBig", "gunWalkerBig" } else { "gunCar", "gunWalker" }
if small then
	others = {}
	for i, build in require("../../../src/server/BotBuilds").list do
		others[i] = `bot{i}`
		enemies[others[i]] = build
	end
end
for k = 3, #A do
	local n = { reach = Saw.REACH, energy = 0.92, delay = 2, tau = 0.35, cut = Parts.list.JunkBlade.cut, fist = Parts.list.JunkFist.gun.damage, arm = 590, chase = 1 }
	for _, pair in string.split(A[k], ",") do
		local name, value = table.unpack(string.split(pair, "="))
		n[name] = tonumber(value)
	end
	if n.late then BotBrain.LATE = n.late end
	Saw.REACH, Saw.ENERGY = n.reach, n.energy
	Parts.list.JunkFist.health = n.arm
	local line, all = "", 0
	for _, room in if n.floor then { { "open" }, { "floor", { 375, 1225 } } } else { { "open" } } do
		for _, level in { "best", "medium" } do
			for _, e in others do
				for _, how in { { 1500, true }, { 350 }, { 700 }, { 1500 }, { 3000 } } do
					local won, lost = 0, 0
					for r = 1, runs do
						local good = level == "best"
						local d = Duel.run(mech, enemies[e], { sinks = true, room = room[2], cut = n.cut * (n.more or 1), lands = n.lands, late = n.late2, react = if good then n.react else n.reactm, fist = n.fist, miss = if good then 2 else 5, reaction = if good then 0.4 else 0.95, holds = if good then 1e9 else 2.15, delay = n.delay, tau = n.tau, chase = n.chase == 1, smart = n.chase == 1, arc = n.arc, meet = n.meet, line = n.line, stands = n.stands, fade = n.fade, near = n.near, touch = n.touch, base = n.base, comp = n.comp, from = n.from, lead = n.lead, turned = n.turned, match = n.match, push = n.push, stop = n.stop, windup = n.windup, reach = n.punch, ahead = n.ahead, apart = how[1], cloak = how[2] }, r)
						won += if d.won then 1 else 0; lost += if d.lost then 1 else 0
					end
					line ..= string.format(" %3.0f", won / runs * 100); all += won / runs / (if n.floor then 40 else 20) * 2 / #others
				end
				line ..= " |"
			end
		end
		line ..= "|"
	end
	print(string.format("%-28s all %3.0f  %s", A[k], all * 100, line))
end

--!nocheck
-- What happens inside the duels, to compare with the lines of the Studio test. usage: lune run inner <runs> <name=value,...>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local A = require("@lune/process").args
local Parts = require("../../../src/shared/Parts")
local Saw = require("../../../src/shared/Saw")
local BotBrain = require("../../../src/server/BotBrain")
local Duel = require("./duel")
local find = require("../../../src/shared/ReadyBuilds").find
local enemies = serde.decode("json", fs.readFile("/tmp/enemies.json"))
for k = 2, #A do
	local n = { reach = Saw.REACH, delay = 2, tau = 0.35, cut = Parts.list.JunkBlade.cut }
	for _, pair in string.split(A[k], ",") do local a, v = table.unpack(string.split(pair, "=")); n[a] = tonumber(v) end
	Saw.REACH = n.reach
	BotBrain.LATE = 0.45 + (n.comp or 0)
	for _, e in { "gunCarBig", "gunWalkerBig" } do
		local s, c = {}, {}
		local function add(key, v) if v then s[key] = (s[key] or 0) + v; c[key] = (c[key] or 0) + 1 end end
		for _, how in { { 1500, true }, { 350 }, { 700 }, { 1500 }, { 3000 } } do
			for r = 1, tonumber(A[1]) do
				local d = Duel.run(find("ready-buzzsaw").build, enemies[e], { sinks = true, cut = n.cut * (n.more or 1), miss = if n.medium then 5 else 2, reaction = if n.medium then 0.95 else 0.4, holds = if n.medium then 2.15 else 1e9, delay = n.delay, late = n.late, see = n.see, react = n.react, seePos = n.pos == 1, tau = n.tau, meet = if n.meet == 0 then nil else 1, apart = how[1], cloak = how[2], bloom = n.bloom ~= 0, lands = n.lands, runs = n.runs == 1 }, r)
				add("won", if d.won then 1 else 0); add("lostAt", d.lost and d.t); add("wonAt", d.won and d.t); add("nobody", if d.won or d.lost then 0 else 1); add("first", d.first); add("dealt", d.dealt); add("on", d.contact); add("end", d.first and d.t - d.first)
				add("firstOff", d.firstOff and d.firstOff + d.first); add("lastOff", d.lastOff and d.lastOff + d.first); add("left", d.left * 100); add("touching", d.touching); add("hits", d.shotsHit / math.max(d.shots, 1)); add("taken", d.taken); add("shotsAsec", d.shots / d.t)
			end
		end
		local line = A[k] .. " " .. e
		for _, key in { "won", "nobody", "lostAt", "wonAt", "first", "dealt", "on", "end", "firstOff", "lastOff", "left", "touching", "hits", "taken", "shotsAsec" } do line ..= string.format(" %s %.2f", key, (s[key] or 0) / (c[key] or 1)) end
		print(line)
	end
end

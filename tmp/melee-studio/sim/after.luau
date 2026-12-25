--!nocheck
-- What happens after the first hit, to put next to the Studio duels. usage: lune run after <runs>
local fs, serde = require("@lune/fs"), require("@lune/serde")
local A = require("@lune/process").args
local runs, lands, sinks, nearest = tonumber(A[1]), tonumber(A[2]), A[3] == "sinks", A[4]
local Duel = require("./duel")
local find = require("../../../src/shared/ReadyBuilds").find
local enemies = serde.decode("json", fs.readFile("/tmp/enemies.json"))
for _, m in { { "buzzsaw", find("ready-buzzsaw").build, { "gunCarBig", "gunWalkerBig" } }, { "gorilla", find("ready-gorilla").build, { "gunCar", "gunWalker" } } } do
	for _, e in m[3] do
		for _, how in { { 1500 }, { 350 }, { 700 }, { 1500, true } } do
			local S, N = {}, {}
			local function add(k, v) if v then S[k] = (S[k] or 0) + v; N[k] = (N[k] or 0) + 1 end end
			for r = 1, runs do
				local d = Duel.run(m[2], enemies[e], { room = { 375, 1225 }, lands = lands, sinks = sinks, miss = 2, reaction = 0.4, holds = 1e9, chase = true, smart = true, apart = how[1], cloak = how[2] }, r)
				add("won", if d.won then 1 else 0)
				add("hitrate", if d.shots > 0 then d.shotsHit / d.shots else nil)
				if d.first then
					local T = d.t - d.first
					add("first", d.first); add("self", d.whole); add("T", T); add("dealt", d.dealt / T); add("share", d.contact / T); add("firstoff", d.firstOff); add("lastoff", d.lastOff); add("loss", (d.whole - d.left) * 100 / T)
				end
			end
			local line = ""
			for _, k in { "won", "first", "self", "T", "dealt", "share", "firstoff", "lastoff", "loss", "hitrate" } do line ..= string.format("%s %.2f  ", k, (S[k] or 0) / math.max(N[k] or 0, 1)) end
			print(string.format("%-8s %-13s %-8s %s", m[1], e, if how[2] then "cloaked" else tostring(how[1]), line))
		end
	end
end

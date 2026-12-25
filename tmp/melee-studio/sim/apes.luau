--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local Duel = require("./duel")
local runs = 60
for _, enemy in { "gunWalker", "gunCar" } do
for name, x in { plain = {}, near = { nearest = true }, smart = { smart = true } } do
	for _, fist in { 107, 128, 149 } do
	local line = string.format("%-10s %-14s %d ", enemy, name, fist)
	for _, how in { { 1514 }, { 700 }, { 1514, true } } do
		local o = table.clone(x); o.miss, o.reaction, o.holds, o.chase, o.apart, o.cloak, o.fist = 2, 0.4, 1e9, true, how[1], how[2], fist
		local w, th, la, t, dealt = 0, 0, 0, 0, 0
		for s = 1, runs do local r = Duel.run(builds.gorilla, builds[enemy], o, s); w += if r.won then 1 else 0; th += r.thrown / runs; la += r.landed / runs; t += (r.t - (r.first or r.t)) / runs; dealt += r.dealt / runs end
		line ..= string.format("| won %3.0f%% threw %4.1f landed %4.1f in %4.1f s dealt %4.0f ", w / runs * 100, th, la, t, dealt)
	end
	print(line)
	end
end
end

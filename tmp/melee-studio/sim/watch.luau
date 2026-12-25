--!nocheck
-- One duel with its path, in the format of the Studio traces. usage: watch <buzzsaw|gorilla> <enemy> <apart> <seed> [cloak]
local fs, serde = require("@lune/fs"), require("@lune/serde")
local A = require("@lune/process").args
local Duel = require("./duel")
local find = require("../../../src/shared/ReadyBuilds").find
local enemies = serde.decode("json", fs.readFile("/tmp/enemies.json"))
local o = { sinks = true, miss = 2, reaction = 0.4, holds = 1e9, chase = true, smart = true, apart = tonumber(A[3]), cloak = A[5] == "cloak", path = true, delay = 2, tau = 0.35 }
for k = 5, #A do
	local name, value = table.unpack(string.split(A[k], "="))
	o[name] = tonumber(value)
end
local r = Duel.run(find("ready-" .. A[1]).build, enemies[A[2]], o, tonumber(A[4]))
print("won", r.won, "lost", r.lost, "t", r.t, "first", r.first, "contact", r.contact, "dealt", r.dealt)

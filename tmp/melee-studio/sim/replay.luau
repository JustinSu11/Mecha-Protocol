--!nocheck
-- Drives Buzzsaw of the simulation after the path that an enemy really took in Studio, and prints both ways side by side.
local fs, serde = require("@lune/fs"), require("@lune/serde")
local Duel = require("./duel")
local find = require("../../../src/shared/ReadyBuilds").find
local enemies = serde.decode("json", fs.readFile("/tmp/enemies.json"))
local paths = serde.decode("json", fs.readFile("/tmp/r11/paths.json"))
local A = require("@lune/process").args
local which, errors = tonumber(A[1]), {}
local path = paths[which]
local fast = 0
for i = 4, 15 do fast += path.rows[i][9] / 12 end
print(path.name, "enemy", if fast > 235 then "car" else "walker")
local r = Duel.run(find("ready-buzzsaw").build, enemies[if fast > 235 then "gunCarBig" else "gunWalkerBig"], { sinks = true, miss = 2, reaction = 999, holds = 1e9, chase = true, smart = true, apart = 2 * path.rows[1][3], follow = path.rows, delay = tonumber(A[2]), tau = tonumber(A[3]), quiet = A[4] ~= nil, errors = errors }, 1)
print("dealt", r.dealt)

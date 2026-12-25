--!nocheck
local L = require("./sawlib")
local Duel = require("./duel")
require("../../../src/shared/Parts").list.JunkFist.gun.damage = 128
for _, e in { L.builds.gunWalker, L.builds.gunCar } do
local d = Duel.run(L.builds.gorilla, e, { miss = 2, reaction = 0.4, holds = 1e9, chase = true, smart = true, apart = 350, trace = true }, 4)
print("thrown", d.thrown, "hits", d.hits)
end

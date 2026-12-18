--!strict
local WatchList = require("../src/server/WatchList")

local names = { "30", "10", "20" }
assert(WatchList.pick({}, "", 0) == nil and WatchList.pick({}, "10", 1) == nil, "Nobody is fighting")
assert(WatchList.pick(names, "", 0) == "10", "Starts with the first")
assert(WatchList.pick(names, "20", 0) == "20", "Stays on the same mech")
assert(WatchList.pick(names, "20", 1) == "30" and WatchList.pick(names, "20", -1) == "10")
assert(WatchList.pick(names, "30", 1) == "10" and WatchList.pick(names, "10", -1) == "30", "Wraps around")
assert(WatchList.pick({ "10", "30" }, "20", 0) == "30", "Moves on when the watched mech is destroyed")
assert(WatchList.pick({ "10", "20" }, "30", 0) == "10")
assert(names[1] == "30", "The list it was given stays as it was")
print("ok: first pick, switching both ways, wrapping around and destroyed mechs")

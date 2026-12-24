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
-- Someone who starts watching sees a living squadmate first, then a friend, then anyone. "10" comes first by name.
local mate, friend = 1, 2
assert(WatchList.pick(names, "", 0, { ["30"] = mate, ["20"] = friend }) == "30", "A squadmate comes first")
assert(WatchList.pick(names, "", 0, { ["20"] = friend }) == "20", "Then a friend")
assert(WatchList.pick(names, "", 0, {}) == "10", "Then anyone")
-- A squadmate who was destroyed isn't among the mechs still fighting.
assert(WatchList.pick({ "10", "20" }, "", 0, { ["30"] = mate, ["20"] = friend }) == "20", "No dead squadmate")
assert(WatchList.pick(names, "10", 0, { ["30"] = mate }) == "10", "Nobody is pulled away from the mech they watch")
assert(WatchList.pick(names, "10", 1, { ["30"] = mate }) == "20", "Switching goes through them all as before")
print("ok: first pick, switching both ways, wrapping around and destroyed mechs")

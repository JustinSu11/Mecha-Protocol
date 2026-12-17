local remoteBoundary = require("../.lune/remoteBoundary")

local BAD = "remote.OnServerEvent:Connect(handler)"

assert(#remoteBoundary.findViolations("src/server/Shop.luau", BAD) == 1, "must reject a handler outside Remotes")
assert(#remoteBoundary.findViolations("src/server/Remotes/Shop.luau", BAD) == 0, "must allow a handler in Remotes")
assert(#remoteBoundary.findViolations("src/server/Shop.luau", "-- " .. BAD) == 0, "must ignore comments")

print("ok")

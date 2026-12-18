--!strict
local ReadyCheck = require("../src/server/ReadyCheck")

local function at(airlock: string, squad: string): { airlock: string, squad: string }
	return { airlock = airlock, squad = squad }
end

local claims: { [string]: string } = {}
claims = ReadyCheck.update(claims, { at("A", "red") })
assert(claims.A == "red", "The first squad in claims the airlock")

claims = ReadyCheck.update(claims, { at("A", "blue"), at("A", "red") })
assert(claims.A == "red", "A second squad took a claimed airlock")

claims = ReadyCheck.update(claims, { at("A", "red"), at("B", "red"), at("B", "blue") })
assert(claims.A == "red" and claims.B == "blue", "A squad can hold only one airlock")

claims = ReadyCheck.update(claims, { at("A", "red"), at("A", "red") })
assert(claims.A == "red" and claims.B == nil, "Leaving an airlock gives it up")

claims = ReadyCheck.update(claims, { at("A", "blue") })
assert(claims.A == "blue", "A squad that stayed inside gets the airlock once it is free")

assert(next(ReadyCheck.update(claims, {})) == nil, "Nobody aboard means nobody is ready")
print("ok: airlock claims")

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

-- One that is stuck behind another stands well outside the 136-stud door.
assert(ReadyCheck.isAtDoor(0, 100, 136, 0), "A mech stuck outside a taken airlock has to learn why")
assert(ReadyCheck.isAtDoor(-60, 5, 136, 0), "Off center in the doorway is still at the door")
assert(not ReadyCheck.isAtDoor(0, 240, 136, 0), "A mech in its dock isn't at an airlock")
assert(not ReadyCheck.isAtDoor(300, 50, 136, 0), "Neither is one next to the door")
assert(not ReadyCheck.isAtDoor(0, -100, 136, 0), "Or on the platform")
-- The biggest mech, 330 studs, stops with its front at the door like a 120-stud one, so its middle is 105 studs farther out.
assert(ReadyCheck.isAtDoor(0, 205, 360, 105), "The biggest mech, stuck outside a taken airlock, has to learn why too")
assert(not ReadyCheck.isAtDoor(0, 345, 360, 105), "The biggest mech in its dock isn't at an airlock")
print("ok: airlock claims")

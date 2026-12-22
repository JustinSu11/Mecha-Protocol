--!strict
local Fusing = require("../src/shared/Fusing")
local StarterKit = require("../src/shared/StarterKit")

-- Parts in any saved build stay. Two builds can share the same copies.
local builds = { StarterKit.build, StarterKit.build }
local owned = { JunkCannon = 1, JunkLeg = 12, JunkWheel = 4, SalvageLeg = 10, GodCannon = 10 }
assert(Fusing.spare("JunkLeg", owned, builds) == 10 and Fusing.spare("JunkCannon", owned, builds) == 0)
assert(Fusing.spare("JunkFrame", owned, builds) == 0 and Fusing.spare("JunkWheel", owned, {}) == 4)

local function allowed(target: string, used: { [string]: number }): boolean
	return Fusing.problem(target, used, owned, builds) == nil
end
-- Any ten spare parts of one grade make any part of the next, up to the top.
assert(allowed("SalvageCannon", { JunkLeg = 10 }) and allowed("SalvageShield", { JunkLeg = 6, JunkWheel = 4 }))
assert(allowed("StreetShield", { SalvageLeg = 10 }) and allowed("ForbiddenBlade", { GodCannon = 10 }))

-- The wrong number, the wrong grade or parts that aren't spare.
assert(not allowed("SalvageCannon", { JunkLeg = 9 }) and not allowed("SalvageCannon", { JunkLeg = 10, JunkWheel = 1 }))
assert(not allowed("SalvageCannon", {}) and not allowed("JunkCannon", { JunkLeg = 10 }))
assert(not allowed("StreetShield", { JunkLeg = 10 }) and not allowed("NoSuchPart", { JunkLeg = 10 }))
assert(not allowed("SalvageCannon", { JunkLeg = 5, SalvageLeg = 5 }), "Grades can't be mixed")
assert(not allowed("SalvageCannon", { JunkLeg = 9, JunkCannon = 1 }), "A build would lose its cannon")

-- Numbers a cheater might send.
assert(not allowed("SalvageCannon", { JunkLeg = 11, JunkWheel = -1 }))
assert(not allowed("SalvageCannon", { JunkLeg = 9.5, JunkWheel = 0.5 }))
assert(not allowed("SalvageCannon", { JunkLeg = 0 / 0 }) and not allowed("SalvageCannon", { JunkLeg = math.huge }))
print("ok: spare parts, ten of one grade make one of the next, and bad requests are refused")

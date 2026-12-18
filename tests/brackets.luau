--!strict
local Brackets = require("../src/shared/Brackets")
local BuildRules = require("../src/shared/BuildRules")
local StarterKit = require("../src/shared/StarterKit")

-- Both sides of every limit in docs/DESIGN.md.
assert(Brackets.of(0) == "Rookie" and Brackets.of(2500) == "Rookie" and Brackets.of(2501) == "Contender")
assert(Brackets.of(7500) == "Contender" and Brackets.of(7501) == "Heavyweight")
assert(Brackets.of(20000) == "Heavyweight" and Brackets.of(20001) == "Mega" and Brackets.of(1e9) == "Mega")
assert(Brackets.of(BuildRules.power(StarterKit.build)) == "Rookie", "New players start in Rookie")
assert(Brackets.limit("Rookie") == 2500 and Brackets.limit("Mega") == math.huge and Brackets.limit("rookie") == nil)
print("ok: every bracket limit, and the starter mech is a Rookie")

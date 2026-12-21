--!strict
-- Weapon switching, from "Weapon switching" in docs/DESIGN.md.
local WeaponPick = require("../src/shared/WeaponPick")

local build = { "JunkCpu", "JunkFrame", "JunkMachineGun", "JunkLeg", "JunkCannon", "JunkMachineGun", "JunkFlak" }
local kinds = WeaponPick.kinds(build)
assert(#kinds == 3, "Three kinds of weapon: machine guns, cannons and flak")
assert(kinds[1] == "MachineGun" and kinds[2] == "Cannon" and kinds[3] == "Flak", "In the order they were built")

assert(WeaponPick.firing(kinds, nil) == "MachineGun", "A mech that hasn't picked fires its first kind")
assert(WeaponPick.firing(kinds, "Cannon") == "Cannon", "The picked kind fires")
assert(WeaponPick.firing(kinds, "Railgun") == "MachineGun", "A kind the mech lost falls back to the first")
assert(WeaponPick.firing({}, "Cannon") == nil, "No weapon left, nothing fires")

assert(WeaponPick.step(kinds, "Flak", 1) == "MachineGun", "The D-pad goes round to the first")
assert(WeaponPick.step(kinds, "MachineGun", -1) == "Flak", "and back to the last")
assert(WeaponPick.step(kinds, "MachineGun", 1) == "Cannon", "one step at a time")

-- Bots pick a kind that reaches: a cannon reaches 2,000 studs, a machine gun 1,200 and flak 2,500.
assert(WeaponPick.reaching(build, 500) == "MachineGun", "Close up, the first kind reaches")
assert(WeaponPick.reaching(build, 1500) == "Cannon", "At 1,500 studs, the cannon")
assert(WeaponPick.reaching(build, 2400) == "Flak", "At 2,400, only flak")
assert(WeaponPick.reaching(build, 9000) == "MachineGun", "Out of every reach, the first kind")

assert(WeaponPick.label("MachineGun") == "Machine gun", "Names read as words")
assert(WeaponPick.label("Cannon") == "Cannon")
assert(WeaponPick.kindOf("JunkFrame") == nil, "A frame is no weapon")
print("ok: weapon switching")

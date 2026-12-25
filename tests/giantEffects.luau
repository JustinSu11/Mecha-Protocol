-- The biggest mech's pilot looks at it from far off, up to 990 studs. Its parts still show their effects, as on a mech
-- of 100 studs seen from a pilot's usual view, because it looks no smaller.
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local ShowpieceStage = require("../.lune/showpieceStage")

local stage = ShowpieceStage.new()
stage.load("LightningDragon").start()
local Motion = require("../src/shared/LightningDragon")

-- `tests/lightningDragon.luau` tests the dragon itself.
local bones = { "Orbit" }
for name in serde.decode("json", fs.readFile("models/parts/ForbiddenEmp2.json")).at do
	table.insert(bones, name)
end
local dragon = stage.add(Motion.ID, 990, bones)
dragon.mech.attributes.Size = 330
stage.run(1)
assert(dragon.block:FindFirstChild("LightningDragon"), "A giant mech loses its effects in its own pilot's view")
print("ok: a giant mech keeps its effects in its pilot's view")

-- Plays the round mirror with the real client code. What it should do comes from Justin on 2026-12-22: the mirror breaks apart
-- "when the shield breaks or goes down", and the shards only float, without "swirling".
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local Designs = require("../src/shared/Designs")
local Motion = require("../src/shared/OtherMirror")
local Parts = require("../src/shared/Parts")
local ShowpieceStage = require("../.lune/showpieceStage")

local part = assert(Parts.list[Motion.ID], "The mirror is on a part that doesn't exist")
assert(Parts.jobs[Motion.ID] == "Shield" and part.grade == 12, "It is the second Forbidden shield")
assert(Designs.list.ForbiddenShield[1].set == "Nightmare", "Its set is the one Justin saw it with")

-- The model and the movement have the same shards in the same places.
local shards = serde.decode("json", fs.readFile("models/parts/ForbiddenShield2.json")).shards
local bones = {}
for name in Motion.bones do
	table.insert(bones, name)
end
assert(#bones == #shards + 6, `{#bones} bones for {#shards} shards and 6 pieces of the wreath`)
for i, outline in shards do
	local x, y = 0, 0
	for _, point in outline do
		x, y = x + point[1] / #outline, y + point[2] / #outline
	end
	local at = Motion.bones[`Shard{i}`].at
	assert(math.abs(at[1] + x) < 0.01 and math.abs(at[3] - y) < 0.01, `Shard {i} is somewhere else in the model`)
end

local function near(a: { number }, b: { number }): number
	return math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2 + (a[3] - b[3]) ^ 2)
end
for _, down in { 0, 1 } do
	for _, name in bones do
		local first = { Motion.move(name, 0, down) }
		local last, farthest = first, 0
		for i = 1, Motion.SECONDS * 30 do
			local now = { Motion.move(name, i / 30, down) }
			farthest = math.max(farthest, near(first, now))
			assert(near(last, now) < 0.03, `{name} jumps`)
			last = now
		end
		assert(farthest > 0.01 and farthest < 0.7, `{name} moves {farthest} studs, and it should only float in place`)
		assert(near(first, last) < 1e-3, `{name} jumps when it starts over`)
	end
end
-- Whole, the shards hold together. Broken, each of them hangs well in front of its place, inside the block of the part.
for i in shards do
	local name = `Shard{i}`
	local at = Motion.bones[name].at
	local x, y, z = Motion.move(name, 0, 1)
	assert(y > 0.5, `Shard {i} doesn't come out`)
	assert(math.max(math.abs(at[1] + x), math.abs(at[2] + y), math.abs(at[3] + z)) < 7, `Shard {i} leaves its block`)
	assert(near({ 0, 0, 0 }, { Motion.move(name, 0, 0) }) < 0.15, `Shard {i} is loose in a whole mirror`)
end

-- The real client plays it.
local stage = ShowpieceStage.new()
stage.load("ShowpiecePlayer").start()
local shield = stage.add(Motion.ID, 60, bones)
local function out(): number
	return shield.block:FindFirstChild("FullSkin"):FindFirstChild("Shard1").Transform.Position.Magnitude
end
shield.mech.attributes.Shield = 0
stage.run(2)
assert(out() < 0.3, "The mirror is broken in the hangar, where nobody fights")
shield.mech.attributes.Armed, shield.mech.attributes.Shield = true, 500
stage.run(2)
assert(out() < 0.3, "The mirror breaks while the shield still holds")
shield.mech.attributes.Shield = 0
stage.run(0.1)
local soon = out()
stage.run(2)
assert(soon < out() and out() > 0.8, "The mirror doesn't break apart with the shield")
shield.mech.attributes.Cloaked = true
stage.run(0.5)
shield.mech.attributes.Cloaked = nil
stage.run(0.3)
assert(out() > 0.8, "It breaks a second time after a cloak")
shield.mech.attributes.Shield = 500
stage.run(4)
assert(out() < 0.3, "It isn't whole again with the shield")
print("ok: the mirror floats, breaks with the shield, and is whole again with it")

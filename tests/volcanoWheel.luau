-- Plays the volcano wheel with the real client code. What it should do comes from Justin on 2026-12-22: the design they called
-- "gold", with "minimal movement/animation". So a crust that breathes and lava that turns, and no eruption.
local fs = require("@lune/fs")
local CFrame = require("@lune/roblox").CFrame
local Designs = require("../src/shared/Designs")
local Motion = require("../src/shared/VolcanoWheel")
local Parts = require("../src/shared/Parts")
local ShowpieceStage = require("../.lune/showpieceStage")

local part = assert(Parts.list[Motion.ID], "The volcano is on a part that doesn't exist")
assert(Parts.jobs[Motion.ID] == "Wheel" and part.grade == 12, "It is the second Forbidden wheel")
assert(Designs.list.ForbiddenWheel[1].set == "World's End", "Its set is the one Justin saw it with")

-- The model and the movement come from the same bones.
local script = fs.readFile("models/parts/ForbiddenWheel2.py")
assert(script:find(`SECTORS = {Motion.SECTORS}\n`, 1, true), "The model has another number of pieces")
local bones = {}
for name in Motion.bones do
	table.insert(bones, name)
	assert(script:find(`"{name}"`, 1, true) or script:find("Crust{i + 1}", 1, true), `The model has no {name}`)
end
assert(#bones == Motion.SECTORS + 1)

-- The crust only breathes: straight away from the axle, and too little to leave the block, whose radius is 12.
local widest = 0
for i = 0, 160 do
	local now = i / 20
	local all = 0
	for n = 1, Motion.SECTORS do
		local x, y, z, a, b, c = Motion.move(`Crust{n}`, now)
		local at = Motion.bones[`Crust{n}`].at
		assert(x == 0 and a == 0 and b == 0 and c == 0, "The crust slides sideways or tips")
		assert(math.abs(y * at[3] - z * at[2]) < 1e-6, "The crust slides around the wheel")
		local out = (y * at[2] + z * at[3]) / 10
		widest = math.max(widest, math.abs(out))
		all += out
	end
	assert(math.abs(all) < 0.01, "The whole wheel pumps at once")
end
assert(widest > 0.05 and widest < 0.3, `The crust moves {widest} studs`)

-- Nothing jumps when it starts over, and the glow never flares.
for _, name in bones do
	local from, to = { Motion.move(name, 0) }, { Motion.move(name, Motion.SECONDS) }
	for i = 1, 3 do
		assert(math.abs(from[i] - to[i]) < 1e-6, `{name} jumps when it starts over`)
	end
	local turns = (to[4] - from[4]) / (2 * math.pi)
	assert(math.abs(turns - math.round(turns)) < 1e-6, `{name} jumps when it starts over`)
end
for i = 0, 80 do
	local glow = Motion.glow(i / 10)
	assert(glow > 0.7 and glow < 1.1, "The lava flares up")
end

-- The real client plays it. Embers rise into the sky, however far the wheel has rolled.
local stage = ShowpieceStage.new()
stage.load("ShowpiecePlayer").start()
local near = stage.add(Motion.ID, 60, bones)
near.skin.PrimaryPart.CFrame = near.block.CFrame * CFrame.Angles(2, 0, 0)
stage.run(1.1)
local effect = assert(near.block:FindFirstChild("Showpiece"), "A wheel that is close shows its effect")
assert(effect.CFrame.UpVector.Y > 0.999, "The effect rolls with the wheel")
local weld = assert(effect:FindFirstChildWhichIsA("Weld"), "The effect hangs on nothing")
assert(weld.Part0 == near.block, "The effect hangs on what rolls")
local full = near.block:FindFirstChild("FullSkin")
assert(full:FindFirstChild("Whirl").Transform.UpVector.Y < 0.99, "The lava doesn't turn")
print("ok: the volcano's crust, lava, glow and embers")

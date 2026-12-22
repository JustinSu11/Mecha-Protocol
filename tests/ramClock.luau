-- Plays the clockwork ram plate with the real client code. What it should do comes from Justin on 2026-12-22: the design they called
-- "gold", with "minimal movement/animation". So a clock that runs, and nothing that slams.
local fs = require("@lune/fs")
local Designs = require("../src/shared/Designs")
local Motion = require("../src/shared/RamClock")
local Parts = require("../src/shared/Parts")
local ShowpieceStage = require("../.lune/showpieceStage")

local part = assert(Parts.list[Motion.ID], "The clockwork is on a part that doesn't exist")
assert(Parts.jobs[Motion.ID] == "RamPlate" and part.grade == 12, "It is the second Forbidden ram plate")
assert(Designs.list.ForbiddenRamPlate[1].set == "Zero Hour", "Its set is the one Justin saw it with")

-- The model and the movement come from the same bones.
local script = fs.readFile("models/parts/ForbiddenRamPlate2.py")
local bones = {}
for name in Motion.bones do
	table.insert(bones, name)
	assert(script:find(`"{name}"`, 1, true), `The model has no {name}`)
end

local function turned(name: string, now: number): number
	return select(6, Motion.move(name, now))
end

-- Gears whose teeth touch turn opposite ways, and the same number of teeth pass on both.
for name, teeth in Motion.TEETH do
	if name ~= "Main" then
		local passed = turned("Main", 10) * Motion.TEETH.Main
		assert(math.abs(passed + turned(name, 10) * teeth) < 1e-6, `The teeth of {name} slip`)
		local from, to = Motion.bones.Main.at, Motion.bones[name].at
		local apart = math.sqrt((to[1] - from[1]) ^ 2 + (to[2] - from[2]) ^ 2)
		assert(apart > 4, `{name} sits inside the big gear`)
	end
end

-- It ticks once a second, and rests in between.
for second = 0, 4 do
	local before, after = turned("Main", second + 0.999), turned("Main", second + 1.5)
	assert(after - before > math.pi / 30 * 1.5, "The big gear doesn't move on by a tooth each second")
	assert(math.abs(turned("Main", second + 1.95) - after) < 0.002, "It doesn't rest between two ticks")
end
-- The hands keep time: 60 ticks for one turn of the long one, which moves the short one by an hour.
assert(math.abs(turned("Minute", 60.9) - turned("Minute", 0.9) - 2 * math.pi) < 0.01, "The long hand is off")
assert(math.abs(turned("Hour", 60.9) - turned("Hour", 0.9) - math.pi / 6) < 0.01, "The short hand is off")

-- Nothing jumps when it starts over, not even a small gear.
for _, name in bones do
	local a = turned(name, Motion.SECONDS) - turned(name, 0)
	local rest = a / (2 * math.pi)
	assert(math.abs(rest - math.round(rest)) < 1e-6, `{name} jumps when the clock starts over`)
end

-- The jaw only breathes, and never leaves the block at the front.
for i = 0, 400 do
	local z = select(3, Motion.move("Jaw", i / 50))
	assert(z >= -1e-6 and z < 0.5, "The jaw slams")
end

-- The real client plays it.
local stage = ShowpieceStage.new()
stage.load("ShowpiecePlayer").start()
local near = stage.add(Motion.ID, 60, bones)
stage.run(0.5)
local effect = assert(near.block:FindFirstChild("Showpiece"), "A plate that is close shows its effect")
local struck, seconds, wasOn = 0, 5, false
stage.run(seconds, function()
	local isOn = false
	for _, item in effect:GetDescendants() do
		isOn = isOn or (item.Name == "Sparks" and item.Enabled)
	end
	struck += if isOn and not wasOn then 1 else 0
	wasOn = isOn
end)
assert(struck == seconds, `{struck} times sparks in {seconds} ticks`)
assert(
	near.block:FindFirstChild("FullSkin"):FindFirstChild("Main").Transform.RightVector.X < 0.9999,
	"The gear in the model doesn't turn"
)
print("ok: the clockwork's gears, ticks, hands, jaw and sparks")

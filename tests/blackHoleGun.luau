-- Plays the black hole railgun with the real client code. What it should do comes from Justin on 2026-12-22: "minimal
-- movement/animation", and the preview Justin approved, where all light runs into the hole and the broken ring turns slowly.
local fs = require("@lune/fs")
local Motion = require("../src/shared/BlackHoleGun")
local Parts = require("../src/shared/Parts")
local Sets = require("../src/shared/Sets")
local ShowpieceStage = require("../.lune/showpieceStage")

local part = assert(Parts.list[Motion.ID], "The black hole is in a part that doesn't exist")
assert(Parts.jobs[Motion.ID] == "Railgun" and part.grade == 12, "It is the Forbidden railgun")
assert(Sets.of[Motion.ID].name == "Event Horizon", "Its set is the one Justin saw it with")

-- The model and the movement agree on the numbers they share.
local script = fs.readFile("models/parts/ForbiddenRailgun.py")
assert(
	script:find(`HOLE, RADIUS = {-Motion.HOLE[3]}, {Motion.RADIUS}.0\n`, 1, true),
	"The hole is somewhere else in the model"
)
assert(script:find(`\nRING = {Motion.RING}\n`, 1, true), "The model has another number of ring pieces")
assert(script:find(`\nTAILS = {Motion.TAILS}\n`, 1, true), "The model has another number of plates on the tail")
for i, where in { "4.3", "10.6", "16.0", "20.8" } do
	assert(script:find(`({where}, `, 1, true), "A plate over the barrel is somewhere else in the model")
	assert(
		math.abs(Motion.bones[`Plate{i}`].at[3] + tonumber(where) :: number) < 1e-6,
		`Plate {i} turns around the wrong spot`
	)
end
local bones = {}
for name in Motion.bones do
	table.insert(bones, name)
end
assert(#bones == 4 + Motion.RING + Motion.PLATES + Motion.TAILS, "A piece has no bone")

-- Calm: nothing floats further than a quarter of a stud, and the ring needs more than a minute for a turn.
for i = 0, 240 do
	local now = i / 2
	for _, name in bones do
		local x, y, z = Motion.move(name, now)
		assert(math.sqrt(x * x + y * y + z * z) < 0.25, `{name} flies away`)
	end
	local glow = Motion.glow(now)
	assert(glow > 0.85 and glow <= 1.01, "The hole flares up")
end
assert(select(4, Motion.move("Ring", 60)) < 2 * math.pi, "The ring spins")

-- The light in the barrel winds like a screw from the muzzle to the hole, so it has to turn against its thread to run in.
local winds = assert(script:match("a = q %* TAU / 3 %+ u %* ([%d%.]+)"), "The light in the barrel doesn't wind")
assert(tonumber(winds) > 0 and select(6, Motion.move("Flow", 1)) < 0, "The light runs out of the hole")
local barrel = Motion.lines[3]
assert(barrel.from[3] < barrel.to[3] and barrel.speed > 0, "The soft light in the barrel runs out of the hole")

-- Nothing jumps when it starts over.
for _, name in bones do
	local from, to = { Motion.move(name, 0) }, { Motion.move(name, Motion.SECONDS) }
	for i = 1, 6 do
		local gap = to[i] - from[i]
		local turns = if i > 3 then gap / (2 * math.pi) else gap
		assert(
			math.abs(turns - math.round(turns)) < 1e-4 and (i > 3 or math.abs(gap) < 1e-4),
			`{name} jumps when it starts over`
		)
	end
end

-- The real client plays it. A mech further away keeps the soft light with fewer rings, and it all goes with the part when it gets removed.
local stage = ShowpieceStage.new()
stage.load("ShowpiecePlayer").start()
local near = stage.add(Motion.ID, 60, bones)
stage.run(1.1)
local effect = assert(near.block:FindFirstChild("Showpiece"), "A railgun that is close shows its effect")
local rings, lines = 0, 0
for _, item in effect:GetChildren() do
	rings += if item.Name == "Ring" then 1 else 0
	lines += if item.Name == "Line" then 1 else 0
end
assert(rings == 2 * #Motion.rings and lines == #Motion.lines, "Its light is missing")
near.skin.PrimaryPart.LocalTransparencyModifier = 0.8
stage.run(0.1)
for _, item in effect:GetChildren() do
	assert(item.ClassName ~= "Beam" or item.LocalTransparencyModifier == 0.8, "Its light stays in the way of the aim")
end
near.block.Parent = nil
stage.run(0.1)
assert(not near.block:FindFirstChild("Showpiece"), "The effect stays after the part is gone")
print("ok: the black hole railgun, its ring, plates and light")

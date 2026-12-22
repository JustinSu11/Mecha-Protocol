-- Plays the dying star with the real client code. What it should do comes from Justin on 2026-12-22: energy "being siphoned from the
-- star to power the thruster, like a dyson sphere", and "minimal movement/animation". So a slow star, streams that run from it to
-- the nozzle, a cage that barely moves, and no collapse.
local fs = require("@lune/fs")
local Designs = require("../src/shared/Designs")
local Motion = require("../src/shared/DyingStar")
local Parts = require("../src/shared/Parts")
local ShowpieceStage = require("../.lune/showpieceStage")

local part = assert(Parts.list[Motion.ID], "The star is in a part that doesn't exist")
assert(Parts.jobs[Motion.ID] == "Thruster" and part.grade == 12, "It is the second Forbidden thruster")
assert(Designs.list.ForbiddenThruster[1].set == "Event Horizon", "Its set is the one Justin saw it with")

-- The model and the movement agree on the numbers they share.
local script = fs.readFile("models/parts/ForbiddenThruster2.py")
assert(script:find(`GROUPS = {Motion.GROUPS}\n`, 1, true), "The model has another number of plates")
assert(script:find(`STEP, LIGHTS = 6.3, {Motion.STEP}, `, 1, true), "The lights on the spars jump")
local bones = {}
for name in Motion.bones do
	table.insert(bones, name)
	assert(script:find(`"{name}"`, 1, true) or script:find("Plates{i + 1}", 1, true), `The model has no {name}`)
end

-- A stream winds around the axis like a screw. The front is -Z, so what is drawn off has to go to +Z.
local function angle(name: string, now: number): number
	return select(6, Motion.move(name, now))
end
local winds = assert(script:match("math%.tau %* q / 3 %+ v %* ([%d%.]+)"), "The streams don't wind")
assert(tonumber(winds) > 0 and angle("Flow", 1) < angle("Flow", 0), "The streams run back into the star")
assert(select(3, Motion.move("Lights", 1)) > 0, "The lights run away from the nozzle")

-- The energy is light that runs from the star to the nozzle without a gap, along the threads in the model. The star is at -2.9, and
-- the nozzle starts at 2.9.
assert(script:find("turn + v * 2.6,", 1, true) and tonumber(winds) == 3.4, "The light leaves the threads of the model")
local function far(a: { number }, b: { number }): number
	return math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2 + (a[3] - b[3]) ^ 2)
end
local starts, arrives, reach = 0, 0, 0
for i, band in Motion.bands do
	assert(band.runs >= 0 and band.to[3] > band.from[3], `{band.name} runs back`)
	assert(far(band.out, { 0, 0, 0 }) > 0.1 and far(band.into, { 0, 0, 0 }) > 0.1, `{band.name} has no direction`)
	if band.on == "Flow" then
		assert(band.runs > 0, "The energy stands still")
		local last = Motion.bands[i - 1]
		if band.from[3] < -1 and far(band.from, { 0, 0, -2.9 }) < 3 then
			starts += 1
		else
			assert(last and far(last.to, band.from) < 1e-6 and last.runs == band.runs, "A stream has a gap")
		end
		arrives += if math.abs(band.to[3] - 2.9) < 0.01 then 1 else 0
	elseif band.name == "Skirt" then
		reach = math.max(reach, band.to[3])
	end
end
assert(starts > 10 and starts == arrives, "A stream doesn't get from the star to the nozzle")
-- The flame is long enough to see from the side. The bell ends 10 studs behind the middle.
assert(reach > 15, "The flame hides in the bell")

-- Calm: the star needs more than ten seconds for a turn, and the cage never moves far.
assert(math.abs(angle("Star", 10)) < 2 * math.pi, "The star spins")
for i = 0, 180 do
	local now = i / 10
	for n = 1, Motion.GROUPS do
		local x, y, z, a, b, c = Motion.move(`Plates{n}`, now)
		assert(math.sqrt(x * x + y * y + z * z) < 0.2 and a == 0 and b == 0 and c == 0, "The cage opens")
	end
	local glow = Motion.glow(now)
	assert(glow > 0.7 and glow < 1.1, "The star flares up")
end

-- Nothing jumps when it starts over.
for _, name in bones do
	local from, to = { Motion.move(name, 0) }, { Motion.move(name, Motion.SECONDS) }
	for i = 1, 3 do
		assert(math.abs(from[i] - to[i]) < 1e-6, `{name} jumps when it starts over`)
	end
	local turns = (to[6] - from[6]) / (2 * math.pi)
	assert(math.abs(turns - math.round(turns)) < 1e-6, `{name} jumps when it starts over`)
end

-- The real client plays it, and the flame leaves through the nozzle.
local stage = ShowpieceStage.new()
stage.load("ShowpiecePlayer").start()
local near = stage.add(Motion.ID, 60, bones)
stage.run(1.1)
local effect = assert(near.block:FindFirstChild("Showpiece"), "A thruster that is close shows its effect")
local flame
for _, item in effect:GetDescendants() do
	if item.Name == "Flame" then
		flame = item
	end
end
assert(flame and flame.EmissionDirection == "NormalId.Back", "The flame doesn't come out of the back")
-- The bands follow the turning streams, and go when the part turns see-through in front of the aim.
local band
for _, item in effect:GetDescendants() do
	if item.Name == "Stream" then
		band = item
	end
end
assert(band and band.TextureSpeed > 0, "The energy doesn't move")
local before = band.Attachment0.CFrame.Position
stage.run(1)
assert((band.Attachment0.CFrame.Position - before).Magnitude > 0.5, "The light stays behind when the streams turn")
near.skin.PrimaryPart.LocalTransparencyModifier = 1
stage.run(0.1)
assert(band.LocalTransparencyModifier == 1, "The light is in the way of the aim")
local full = near.block:FindFirstChild("FullSkin")
assert(full:FindFirstChild("Star").Transform.RightVector.X < 0.999, "The star doesn't turn")
print("ok: the dying star, its streams, cage, lights and flame")

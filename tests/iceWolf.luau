-- Plays the ice wolf with the real client code. What it should do comes from Justin on 2026-12-22 (docs/references/ice-wolf):
-- a wolf that comes out of the part on any side of a mech, with "minimal movement/animation" like the lightning dragon's breathing.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local Designs = require("../src/shared/Designs")
local LightningDragon = require("../src/shared/LightningDragon")
local Motion = require("../src/shared/IceWolf")
local Paint = require("../src/shared/Paint")
local Parts = require("../src/shared/Parts")
local ShowpieceStage = require("../.lune/showpieceStage")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local part = assert(Parts.list[Motion.ID], "The wolf is on a part that doesn't exist")
assert(Parts.jobs[Motion.ID] == "Blink" and part.grade == 12, "It is the second Forbidden blink")
assert(Designs.list.ForbiddenBlink[1].set == "Zero Hour", "Its set is the one Justin saw it with")

-- The model and the movement come from the same bones.
local bones, places = {}, {}
for name, x, y, z in
	fs.readFile("models/parts/ForbiddenBlink2.py"):gmatch('"(%a+)": %(([%d.-]+), ([%d.-]+), ([%d.-]+)%)')
do
	table.insert(bones, name)
	places[name] = { tonumber(x), tonumber(y), tonumber(z) }
	local mine = assert(Motion.bones[name], `{name} is in the model, but nothing moves it`)
	for i = 1, 3 do
		assert(mine.at[i] == places[name][i], `{name} is somewhere else in the model`)
	end
end
for name, bone in Motion.bones do
	assert(places[name], `The model has no {name}`)
	assert(not bone.on or Motion.bones[bone.on], `{name} hangs on a bone that doesn't exist`)
end

local stage = ShowpieceStage.new()
stage.load("ShowpiecePlayer").start()
stage.load("LightningDragon").start()
local mechs, run = stage.mechs, stage.run
local function effect(wolf)
	return wolf.block:FindFirstChild("Showpiece")
end
local function change(wolf, name: string)
	return wolf.block:FindFirstChild("FullSkin"):FindFirstChild(name).Transform
end
local function turned(a, b): number
	local by = a:Inverse() * b
	return math.acos(math.clamp((by.RightVector.X + by.UpVector.Y - by.LookVector.Z - 1) / 2, -1, 1))
end
-- Where a place on this bone is now, in the space of the part.
local function now(wolf, name: string, at)
	local rest = CFrame.new(table.unpack(Motion.bones[name].at))
	return rest * change(wolf, name) * rest:Inverse() * at
end

-- All of it moves, all the time, but never far or fast.
local near = stage.add(Motion.ID, 60, bones)
run(0.5)
assert(effect(near), "A wolf that is close shows its effect")
local farthest, last, breaths, wasOut = {}, {}, 0, true
local nose = Vector3.new(0, 5.6, 1.2)
local noseFrom, noseTo = Vector3.new(99, 99, 99), Vector3.new(-99, -99, -99)
local dimmest, brightest = 1, 0
local cracks = near.block:FindFirstChild("FullSkin"):FindFirstChild("Glow"):GetChildren()[1]
run(Motion.SECONDS, function()
	for _, name in bones do
		local at = change(near, name)
		farthest[name] = math.max(farthest[name] or 0, at.Position.Magnitude, turned(CFrame.new(), at))
		if last[name] then
			assert((at.Position - last[name].Position).Magnitude < 0.05, `{name} jumps`)
			assert(turned(last[name], at) < math.rad(1.5), `{name} turns too fast to be calm`)
		end
		last[name] = at
	end
	local tip = now(near, "Head", nose)
	noseFrom, noseTo = noseFrom:Min(tip), noseTo:Max(tip)
	dimmest, brightest = math.min(dimmest, cracks.Color.B), math.max(brightest, cracks.Color.B)
	local isOut = false
	for _, item in effect(near):GetDescendants() do
		isOut = isOut or (item.Name == "Breath" and item.Enabled)
	end
	breaths += if isOut and not wasOut then 1 else 0
	wasOut = isOut
end)
for _, name in bones do
	assert(farthest[name] > 0.01, `{name} never moves`)
	if name == "DriftA" or name == "DriftB" then
		-- "No swirling of the ice shards" (Justin, 2026-12-22): they stay in place and float a little.
		assert(farthest[name] < 0.25, `{name} doesn't stay in place`)
	elseif name ~= "Gate" then
		assert(farthest[name] < 0.6, `{name} moves too much for a calm wolf`)
	end
end
assert(noseTo.X - noseFrom.X > 0.8, "It doesn't look around")
assert(breaths == Motion.BREATHS, `{breaths} clouds of breath for {Motion.BREATHS} breaths`)
assert(brightest > dimmest * 1.1 and dimmest > 0.1, "The core doesn't glow with its breath")

-- What hangs on something else stays on it: each joint is in the same place, seen from both bones.
for name, bone in Motion.bones do
	if bone.on then
		local joint = Vector3.new(table.unpack(bone.at))
		assert((now(near, name, joint) - now(near, bone.on, joint)).Magnitude < 1e-3, `{name} comes off the {bone.on}`)
	end
end

-- The top of its head is toward +Z, so the jaw opens toward -Z. The breath leaves the way the wolf looks, away from the mech.
local chin = Vector3.new(0, 4.5, 0.4)
assert(now(near, "Jaw", chin).Z < now(near, "Head", chin).Z - 0.1, "The jaw opens into the head")
local breath = Motion.air[1]
assert(breath.name == "Breath" and breath.on == "Jaw" and breath.to == "Top", "It breathes somewhere else")
assert(breath.at[2] > Motion.bones.Head.at[2] + 2, "It breathes out of the back of its head")
-- Seen in Studio on 2026-12-22: cold air and snow from the middle of the ring stay hidden behind the wolf's ice. The wolf's body and
-- mane reach 4 studs out, and the ring with its housing about 6.
local seen = { Cold = 0, Snow = 0 }
for _, look in Motion.air do
	if seen[look.name] then
		seen[look.name] += 1
		local out = math.sqrt(look.at[1] ^ 2 + look.at[3] ^ 2)
		assert(out > (if look.name == "Cold" then 6 else 4), `{look.name} comes out behind the ice`)
	end
end
assert(seen.Cold > 0 and seen.Snow > 0, "No cold air or snow")
local weld = effect(near):FindFirstChildWhichIsA("Weld")
assert(weld.Part0 == near.skin.PrimaryPart, "Its breath and snow don't lean with the model")

-- It rests in its pose again when it stops, and leaves nothing behind.
local function isStill(wolf): boolean
	return effect(wolf) == nil and wolf.block:FindFirstChild("FullSkin") == nil
end
near.mech.attributes.Cloaked = true
run(1 / 60)
assert(isStill(near), "A cloaked mech still shows its wolf")
near.mech.attributes.Cloaked = nil
run(0.5)
assert(effect(near), "It comes back after a cloak")
stage.calm.ReducedMotionEnabled = true
run(0.5)
assert(isStill(near), "It moves for a player who asked for less motion")
stage.calm.ReducedMotionEnabled = false
run(0.5)

-- The color that the owner picks for the effects changes all of it.
local green = 0
for i, color in Paint.palette do
	if color.rgb[2] > color.rgb[1] + 60 and color.rgb[2] > color.rgb[3] + 60 then
		green = i
	end
end
assert(Motion.colors(nil) == Motion.COLORS and Motion.colors(0) == Motion.COLORS, "Unpainted effects changed color")
for name, color in Motion.colors(green) do
	assert(color[2] >= color[1] and color[2] >= color[3], `{name} didn't turn green`)
end
local usual = effect(near)
near.block.attributes.Effects = green
run(0.5)
assert(effect(near) and effect(near) ~= usual, "A new color doesn't show")

-- The ring's light only shines onto the wolf. One that shines on the mech mirrors there as a white spot.
local cones = 0
for _, item in near.block:GetDescendants() do
	if item:IsA("SpotLight") then
		cones += 1
		assert(tostring(item.Face):find("Top") and item.Angle < 180, "The light of the ring shines on the mech")
	end
end
assert(cones == 1, "The ring has no light that only shines onto the wolf")

-- The player's own part turns see-through when it is in the way of the aim, and everything it shows goes with it.
local function mostSeen(): (number, number)
	local least, lit = 1, 0
	for _, item in near.block:GetDescendants() do
		if item:IsA("ParticleEmitter") or (item.Parent.Name == "Glow" and item:IsA("BasePart")) then
			least = math.min(least, item.LocalTransparencyModifier)
		elseif (item:IsA("PointLight") or item:IsA("SpotLight")) and item.Enabled then
			lit += 1
		end
	end
	return least, lit
end
near.skin.PrimaryPart.LocalTransparencyModifier = 0.98
run(0.5)
local least, lit = mostSeen()
assert(least > 0.9 and lit == 0, "The effect blocks the aim after the part went see-through")
near.skin.PrimaryPart.LocalTransparencyModifier = 0
run(0.5)
least, lit = mostSeen()
assert(least == 0 and lit > 0, "The effect stays gone after the part came back")

-- Wolves and dragons share the same few places, so a crowd of both costs no more than a few.
local dragons = { "Spine1", "Jaw", "Orbit" }
for i = 1, 31 do
	local isDragon = i % 2 == 1
	stage.add(if isDragon then LightningDragon.ID else Motion.ID, 60 + i * 5, if isDragon then dragons else bones)
end
local function moving(): (number, number)
	local wolves, others = 0, 0
	for _, mech in mechs:GetChildren() do
		local block = mech:GetChildren()[1]
		wolves += if block and block:FindFirstChild("Showpiece") then 1 else 0
		others += if block and block:FindFirstChild("LightningDragon") then 1 else 0
	end
	return wolves, others
end
run(0.5)
local wolves, others = moving()
assert(wolves == 2 and others == 1, `{wolves} wolves and {others} dragons move, and only the 3 closest should`)
stage.input = "Touch"
run(0.5)
wolves, others = moving()
assert(wolves == 1 and others == 0 and effect(near), "On a phone only the closest one moves")
near.block.Parent = nil
run(1 / 60)
assert(isStill(near), "A part that broke off still shows its wolf")
print("ok: the ice wolf's calm loop, its joints and breath, cloaks, colors, and a crowd of wolves and dragons")

-- Runs the motions of the effects on templates like the real ones, with Roblox's types from Lune.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local WakeMotion = luau.load(fs.readFile("src/client/WakeMotion.luau"), {
	environment = {
		CFrame = CFrame,
		Vector3 = Vector3,
		NumberSequence = roblox.NumberSequence,
		NumberSequenceKeypoint = roblox.NumberSequenceKeypoint,
		-- Lune's own `typeof` knows Roblox's types, and these are plain numbers and texts.
		typeof = typeof,
	},
})()

type Ends = { from: any, to: any, attributes: { [string]: number }?, phases: { number }? }
local function template(motion: string, beams: { [string]: Ends })
	local wake = roblox.Instance.new("Attachment")
	wake:SetAttribute("Motion", motion)
	local made: { [string]: any } = {}
	for name, ends in beams do
		local beam = roblox.Instance.new("Beam")
		beam.Name = name
		local from, to = roblox.Instance.new("Attachment"), roblox.Instance.new("Attachment")
		from.CFrame, to.CFrame = CFrame.new(ends.from), CFrame.new(ends.to)
		beam.CurveSize0, beam.CurveSize1, beam.Width0, beam.Width1 = 2, -2, 1, 3
		for key, value in ends.attributes or {} do
			beam:SetAttribute(key, value)
		end
		if ends.phases then
			from:SetAttribute("Phase", ends.phases[1])
			to:SetAttribute("Phase", ends.phases[2])
		end
		from.Parent, to.Parent, beam.Parent = wake, wake, wake
		beam.Attachment0, beam.Attachment1 = from, to
		made[name] = beam
	end
	return wake, made
end
local function near(at: any, x: number, y: number, z: number, what: string)
	assert((at - Vector3.new(x, y, z)).Magnitude < 1e-3, `{what} is at {at}`)
end
local function all(): boolean
	return true
end
local FRONT = Vector3.new(50, 0, 0)

-- Oracle: a ring keeps its size and turns at its own speed, and the eye looks around without turning.
local wake, beams = template("Oracle", {
	Halo = { from = Vector3.new(0, -1.42, -0.28), to = Vector3.new(0, 1.42, -0.28) },
	Outer = {
		from = Vector3.new(7.91, 0, 0.02),
		to = Vector3.new(0, 7.91, 0.02),
		attributes = { AngularSpeed = 0.5 },
	},
})
local move = WakeMotion.of(wake, all)
move(math.pi, FRONT)
near(beams.Outer.Attachment0.CFrame.Position, 0, 7.91, 0.02, "The start of a ring after a quarter turn")
near(beams.Outer.Attachment1.CFrame.Position, -7.91, 0, 0.02, "The end of a ring after a quarter turn")
near(
	beams.Halo.Attachment0.CFrame.Position,
	0.74 * math.sin(0.82 * math.pi),
	0.52 * math.sin(1.37 * math.pi) - 1.42,
	-0.28,
	"The eye"
)
move(0, FRONT)
near(beams.Outer.Attachment0.CFrame.Position, 7.91, 0, 0.02, "A ring at the start")

-- The clock: Danny's agent measured these spots on the real template. The other side of the wheel mirrors them.
local clock, quarters = template("Clock", {
	Halo = {
		from = Vector3.zero,
		to = Vector3.zero,
		attributes = { FirstHour = 1 },
		phases = { 0.2617993877991494, 1.8325957145940461 },
	},
	Dusk = {
		from = Vector3.zero,
		to = Vector3.zero,
		attributes = { FirstHour = 10 },
		phases = { 4.974188368183839, 6.544984694978735 },
	},
})
local tick = WakeMotion.of(clock, all)
local function cover(beam: any): string
	local text = ""
	for hour = 0, 2 do
		local middle = (hour + 0.5) / 3
		local value = 0
		for _, key in beam.Transparency.Keypoints do
			if key.Time <= middle then
				value = key.Value
			end
		end
		text ..= if value == 0 then "x" else "-"
	end
	return text
end
tick(0, FRONT)
near(quarters.Halo.Attachment0.CFrame.Position, 4.986, 6.8387604, -1.8324432, "The first hour")
near(quarters.Halo.Attachment1.CFrame.Position, 4.986, -1.8324432, -6.8387604, "The third hour")
assert(cover(quarters.Halo) == "---" and cover(quarters.Dusk) == "---", "Every hour burns at the start")
tick(0.3, -FRONT)
near(quarters.Halo.Attachment0.CFrame.Position, -4.986, 6.8387604, 1.8324432, "The first hour from the other side")
assert(cover(quarters.Halo) == "x--" and cover(quarters.Dusk) == "---", "The first hour goes out first")
tick(2.55, FRONT)
assert(cover(quarters.Halo) == "xxx" and cover(quarters.Dusk) == "x--", "Ten hours are out")
tick(3.05, FRONT)
assert(cover(quarters.Dusk) == "xxx", "All twelve are out")
tick(3.3, FRONT)
assert(cover(quarters.Halo) == "---" and cover(quarters.Dusk) == "---", "They all light up again")

-- The ratchet closes in steps of the same size and starts over.
local hinge, jaws = template("Ratchet", { Halo = { from = Vector3.new(10, 0, 0), to = Vector3.new(0, 10, 0) } })
local close = WakeMotion.of(hinge, all)
for step = 0, 5 do
	close(step * 0.22 + 0.01, FRONT)
	local scale = 1 + 0.028 * (4 - math.min(step, 4))
	near(jaws.Halo.Attachment0.CFrame.Position, 10 * scale, 0, 0, `Step {step} of the ratchet`)
	assert(math.abs(jaws.Halo.CurveSize1 + 2 * scale) < 1e-3)
end

-- It changes nothing between two steps, and never a beam that is hidden.
local gate, bars = template("Ratchet", {
	Halo = { from = Vector3.new(10, 0, 0), to = Vector3.new(0, 10, 0) },
	Dusk = { from = Vector3.new(10, 0, 0), to = Vector3.new(0, 10, 0) },
})
local shut = WakeMotion.of(gate, function(beam: any): boolean
	return beam.Name == "Halo"
end)
shut(0.01, FRONT)
near(bars.Halo.Attachment0.CFrame.Position, 11.12, 0, 0, "The first step of the ratchet")
bars.Halo.CurveSize0 = 7
shut(0.2, FRONT)
assert(bars.Halo.CurveSize0 == 7, "The ratchet changes a beam between two steps")
shut(0.23, FRONT)
assert(bars.Halo.CurveSize0 ~= 7, "The ratchet misses a step")
near(bars.Dusk.Attachment0.CFrame.Position, 10, 0, 0, "A hidden beam of the ratchet")

-- The needle keeps its length, swings far at first and only trembles later.
local dial, needles = template("Compass", { Halo = { from = Vector3.new(5, 1, 0), to = Vector3.new(-5, 1, 0) } })
local swing = WakeMotion.of(dial, all)
local early, late = 0, 0
for frame = 0, 179 do
	swing(frame / 60, FRONT)
	local at = needles.Halo.Attachment0.CFrame.Position
	assert(math.abs(at.Magnitude - math.sqrt(26)) < 1e-3 and math.abs(at.Y - 1) < 1e-3, "The needle left its dial")
	local angle = math.abs(math.atan2(-at.Z, at.X))
	if frame < 60 then
		early = math.max(early, angle)
	elseif frame >= 150 then
		late = math.max(late, angle)
	end
end
assert(early > 1 and late < 0.15, `The needle swings {early} and then {late} radians`)

-- The fan opens rib by rib, and a rib that this device leaves out never shows.
local ribs: { [string]: Ends } = {}
for rib, name in { [0] = "Halo", "One", "Two", "Three", "Ribbon" } do
	ribs[name] = { from = Vector3.zero, to = Vector3.yAxis, attributes = { Rib = rib } }
end
local shield, fan = template("Fan", ribs)
local open = WakeMotion.of(shield, function(beam)
	return beam.Name ~= "Two"
end)
local function shown(): number
	local count = 0
	for _, beam in fan do
		count += if beam.Enabled then 1 else 0
	end
	return count
end
open(0, FRONT)
assert(shown() == 1 and fan.Halo.Enabled)
open(1.5, FRONT)
assert(shown() == 4 and not fan.Two.Enabled and math.abs(fan.Halo.Width1 - 3) < 1e-3)
open(2.99, FRONT)
assert(fan.Halo.Width0 < 0.08 and fan.Halo.Width0 > 0.06, "An open fan fades to thin lines")

-- A cycle: a light that pulses and drops, one that goes around, one that stays, and one this device leaves out.
local cyclone, lights = template("Cycle", {
	Halo = { from = Vector3.new(4, 0, 0), to = Vector3.new(0, 0, 4), attributes = { Pulse = 1, Drop = 2 } },
	Ribbon = { from = Vector3.new(4, 1, 0), to = Vector3.new(0, 1, 4), attributes = { Turns = 1 } },
	Still = { from = Vector3.new(4, 0, 0), to = Vector3.new(0, 0, 4) },
	Extra = { from = Vector3.new(4, 0, 0), to = Vector3.new(0, 0, 4), attributes = { Turns = 1 } },
})
local loop = WakeMotion.of(cyclone, function(beam)
	return beam.Name ~= "Extra"
end)
loop(0.75, FRONT)
near(lights.Ribbon.Attachment0.CFrame.Position, 0, 1, -4, "A light after a quarter of its way")
near(lights.Halo.Attachment0.CFrame.Position, 4, -1.5, 0, "A light halfway through its pulse")
loop(1.5, FRONT)
near(lights.Halo.Attachment1.CFrame.Position, 0, -2, 4, "A light at its lowest")
assert(math.abs(lights.Halo.Width1 - 3 * 0.18) < 1e-3, "A light is thin when it is out")
loop(3, FRONT)
near(lights.Halo.Attachment0.CFrame.Position, 4, 0, 0, "A light after one loop")
near(lights.Ribbon.Attachment0.CFrame.Position, 4, 1, 0, "A light that went all the way around")
assert(math.abs(lights.Halo.Width1 - 3) < 1e-3)
near(lights.Still.Attachment0.CFrame.Position, 4, 0, 0, "A light without attributes")
near(lights.Extra.Attachment0.CFrame.Position, 4, 0, 0, "A light this device leaves out")

assert(WakeMotion.of(template("Nonsense", {}), all) == nil, "An unknown motion leaves the effect alone")
print("ok: the eye and its rings, the clock on both sides, the ratchet, the compass, the fan and the cycle")

-- A broken attachment reference survives a source-only check but disappears on the player.
local packageRoot = roblox.deserializeModel(fs.readFile("models/effects/PartWakes.rbxm"))[1]
local seen: { [string]: boolean } = {}
for _, folder in packageRoot:GetChildren() do
	assert(not seen[folder.Name], folder.Name)
	seen[folder.Name] = true
	for _, reduced in { false, true } do
		local effect = folder.Wake:Clone()
		local function visible(item: any): boolean
			return not reduced or item.Name == "Ribbon" or item.Name == "Halo"
		end
		local tickEffect = assert(WakeMotion.of(effect, visible))
		local beams: { any } = {}
		for _, item in effect:GetChildren() do
			if item:IsA("Beam") then
				assert(item.Attachment0.Parent == effect and item.Attachment1.Parent == effect, folder.Name)
				assert(not item.Enabled, "The client enables only the beams it needs")
				if visible(item) then
					table.insert(beams, item)
				end
			end
		end
		assert(if reduced then #beams == 2 else #beams > 2, folder.Name)
		tickEffect(0, FRONT)
		local starts: { any } = {}
		for i, b in beams do
			starts[i] = { width = b.Width0, at = b.Attachment0.CFrame.Position, changed = false }
		end
		for frame = 1, 24 do
			tickEffect(frame / 8, FRONT)
			for i, b in beams do
				local start = starts[i]
				if math.abs(start.width - b.Width0) > 0.001 then
					start.changed = true
				end
			end
		end
		for i, b in beams do
			local start = starts[i]
			assert(start.changed and math.abs(start.width - b.Width0) < 0.001, folder.Name)
			assert((start.at - b.Attachment0.CFrame.Position).Magnitude < 0.001, folder.Name)
		end
	end
end
for _, kind in { "Plate", "RamPlate", "Shield", "Seeker", "RepairBeam" } do
	for _, grade in { "Warlord", "Colossus", "Cataclysm", "Extinction", "God", "Forbidden" } do
		if kind == "Seeker" or kind == "RepairBeam" or grade == "God" or grade == "Forbidden" then
			assert(seen[grade .. kind], grade .. kind)
		end
	end
end
print("ok: all eighteen part wakes cycle in full and reduced detail")

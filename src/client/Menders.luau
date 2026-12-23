--!strict
-- Draws repair beams. One that heals is thick and bright, and stays on one squadmate from pulse to pulse. One that
-- heals nobody is thin and pale.
-- The eight layers: a white-hot line inside (core), the green beam (body), a dark sheath around it (dark copy), a
-- swell that runs through it with every pulse (motion), and the `Mend` effect where it meets the plate (contact,
-- debris and light). It fades out when it stops (tail).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Barrel = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Barrel"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))

local Menders = {}

-- The beam starts at the muzzle of the gun's model, or at `from`, counted from the gun, if it has none. `to` is counted
-- from the part it heals, so that the beam follows both mechs. Without such a
-- part, `to` is a place in the world.
type Stream = { line: Part, core: Part, dark: Part, from: Vector3, on: BasePart?, to: Vector3, at: number }

-- Seconds that a beam stays after a pulse. Most beams pulse every 0.2 seconds, so they never go out in between.
local SHOWN_FOR = 0.35
-- Seconds after a pulse that the healer still reads about it. The slowest beam pulses once a second.
local KNOWN_FOR = 1.2
local HEALS, IDLE = Color3.fromRGB(116, 214, 124), Color3.fromRGB(200, 225, 205)
local CORE, DARK = Color3.fromRGB(225, 255, 225), Color3.fromRGB(28, 25, 23)
local HEALS_WIDTH, IDLE_WIDTH = 2, 0.5
-- How clear the beam is, from 0 to 1: one that heals, one that doesn't, and the sheath around either.
local HEALS_FADE, IDLE_FADE, DARK_FADE = 0.35, 0.6, 0.75
-- How wide the core and the sheath are next to the beam.
local CORE_SHARE, DARK_SHARE = 0.35, 1.8
-- Every pulse makes the beam this much wider for a moment, in seconds.
local SWELL, SWELL_TIME = 0.5, 0.15
-- How loud a beam that heals nobody is next to one that does.
local IDLE_SOUND = 0.5
-- Seconds a beam takes to fade out once it stops.
local FADES = 0.15

local streams: { [BasePart]: Stream } = {}

-- `clear` is 0 while the beam is on, and goes to 1 as it fades out.
local function place(gun: BasePart, stream: Stream, age: number, clear: number)
	local from = Barrel.live(gun) or gun.CFrame * stream.from
	local to = if stream.on then stream.on.CFrame * stream.to else stream.to
	local length = (to - from).Magnitude
	if length < 0.05 then
		return
	end
	local swell = 1 + SWELL * math.max(0, 1 - age / SWELL_TIME)
	local width = (if stream.on then HEALS_WIDTH else IDLE_WIDTH) * swell
	local at = CFrame.lookAt(from:Lerp(to, 0.5), to)
	local fade = if stream.on then HEALS_FADE else IDLE_FADE
	stream.line.Size = Vector3.new(width, width, length)
	stream.line.CFrame = at
	stream.line.Transparency = fade + (1 - fade) * clear
	stream.core.Size = Vector3.new(width * CORE_SHARE, width * CORE_SHARE, length)
	stream.core.CFrame = at
	-- Only a beam that heals is hot inside.
	stream.core.Transparency = if stream.on then clear else 1
	stream.dark.Size = Vector3.new(width * DARK_SHARE, width * DARK_SHARE, length)
	stream.dark.CFrame = at
	stream.dark.Transparency = DARK_FADE + (1 - DARK_FADE) * clear
end

local function newLine(name: string, material: Enum.Material, color: Color3): Part
	local line = Instance.new("Part")
	line.Name = name
	line.Anchored = true
	line.CanCollide = false
	line.CanTouch = false
	line.CanQuery = false
	line.CastShadow = false
	line.Material = material
	line.Color = color
	line.Parent = workspace
	return line
end

-- Shows one pulse of a repair beam.
function Menders.show(gun: BasePart, shot: Barrel.Shot)
	local old, on = streams[gun], shot.mends
	local stream: Stream = {
		line = if old then old.line else newLine("RepairBeam", Enum.Material.Neon, IDLE),
		core = if old then old.core else newLine("RepairBeamCore", Enum.Material.Neon, CORE),
		dark = if old then old.dark else newLine("RepairBeamDark", Enum.Material.SmoothPlastic, DARK),
		from = gun.CFrame:PointToObjectSpace(shot.from),
		on = on,
		to = if on then on.CFrame:PointToObjectSpace(shot.to) else shot.to,
		at = os.clock(),
	}
	streams[gun] = stream
	stream.line.Color = if on then HEALS else IDLE
	place(gun, stream, 0, 0)
	local back = shot.from - shot.to
	if on and back.Magnitude > 0.05 then
		-- Sparks fly back toward the healer.
		Bursts.play("Mend", CFrame.lookAlong(shot.to, back), 1)
	end
end

-- The mech that this one is healing right now.
function Menders.target(mech: Instance): Instance?
	for gun, stream in streams do
		if gun.Parent == mech and stream.on and os.clock() - stream.at < KNOWN_FOR then
			return stream.on.Parent
		end
	end
	return nil
end

function Menders.start()
	RunService.PreRender:Connect(function()
		local now = os.clock()
		for gun, stream in table.clone(streams) do
			local age = now - stream.at
			if age >= KNOWN_FOR or not gun.Parent then
				streams[gun] = nil
				stream.line:Destroy()
				stream.core:Destroy()
				stream.dark:Destroy()
			else
				place(gun, stream, age, math.clamp((age - SHOWN_FOR) / FADES, 0, 1))
				if age < SHOWN_FOR then
					GameSounds.keep("RepairBeam", gun, gun.Position, if stream.on then 1 else IDLE_SOUND)
				end
			end
		end
	end)
end

return Menders

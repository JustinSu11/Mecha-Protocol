--!strict
-- Draws repair beams. One that heals is thick and bright, and stays on one squadmate from pulse to pulse. One that
-- heals nobody is thin and pale.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Barrel = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Barrel"))

local Menders = {}

-- `from` is counted from the gun, and `to` from the part it heals, so that the beam follows both mechs. Without such a
-- part, `to` is a place in the world.
type Stream = { line: Part, from: Vector3, on: BasePart?, to: Vector3, at: number }

-- Seconds that a beam stays after a pulse. Most beams pulse every 0.2 seconds, so they never go out in between.
local SHOWN_FOR = 0.35
-- Seconds after a pulse that the healer still reads about it. The slowest beam pulses once a second.
local KNOWN_FOR = 1.2
local HEALS, IDLE = Color3.fromRGB(116, 214, 124), Color3.fromRGB(200, 225, 205)
local HEALS_WIDTH, IDLE_WIDTH, IDLE_FADE = 2, 0.5, 0.5

local streams: { [BasePart]: Stream } = {}

local function place(gun: BasePart, stream: Stream)
	local from = gun.CFrame * stream.from
	local to = if stream.on then stream.on.CFrame * stream.to else stream.to
	local length = (to - from).Magnitude
	if length < 0.05 then
		return
	end
	local width = if stream.on then HEALS_WIDTH else IDLE_WIDTH
	stream.line.Size = Vector3.new(width, width, length)
	stream.line.CFrame = CFrame.lookAt(from:Lerp(to, 0.5), to)
end

local function newLine(): Part
	local line = Instance.new("Part")
	line.Name = "RepairBeam"
	line.Anchored = true
	line.CanCollide = false
	line.CanTouch = false
	line.CanQuery = false
	line.CastShadow = false
	line.Material = Enum.Material.Neon
	line.Parent = workspace
	return line
end

-- Shows one pulse of a repair beam.
function Menders.show(gun: BasePart, shot: Barrel.Shot)
	local old, on = streams[gun], shot.mends
	local stream: Stream = {
		line = if old then old.line else newLine(),
		from = gun.CFrame:PointToObjectSpace(shot.from),
		on = on,
		to = if on then on.CFrame:PointToObjectSpace(shot.to) else shot.to,
		at = os.clock(),
	}
	streams[gun] = stream
	stream.line.Color = if on then HEALS else IDLE
	stream.line.Transparency = if on then 0 else IDLE_FADE
	place(gun, stream)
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
			elseif age >= SHOWN_FOR then
				stream.line.Transparency = 1
			else
				place(gun, stream)
			end
		end
	end)
end

return Menders

--!strict
-- Draws the short bright lines of shots. Each one stays for at least one picture, however slow the device is.
local Debris = game:GetService("Debris")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Barrel = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Barrel"))

local Tracers = {}

-- Seconds that a line stays.
local SHOWN_FOR = 0.08
-- Nothing is drawn while the game is minimized, so the lines go after this many seconds in any case.
local GONE_AFTER = 2
local WIDTH = 1
local COLOR = Color3.fromRGB(255, 190, 90)

local function draw(from: Vector3, to: Vector3): Part
	local line = Instance.new("Part")
	line.Anchored = true
	line.CanCollide = false
	line.CanTouch = false
	line.CanQuery = false
	line.Material = Enum.Material.Neon
	line.Color = COLOR
	line.Size = Vector3.new(WIDTH, WIDTH, (to - from).Magnitude)
	line.CFrame = CFrame.lookAt(from:Lerp(to, 0.5), to)
	line.Parent = workspace
	Debris:AddItem(line, GONE_AFTER)
	return line
end

-- Shows these shots as straight lines, all at once.
function Tracers.show(shots: { Barrel.Shot })
	local lines: { Part } = {}
	for _, shot in shots do
		local count = Barrel.sections((shot.to - shot.from).Magnitude)
		for index = 1, count do
			local from = shot.from:Lerp(shot.to, (index - 1) / count)
			table.insert(lines, draw(from, shot.from:Lerp(shot.to, index / count)))
		end
	end
	if #lines == 0 then
		return
	end
	local shownAt = os.clock()
	task.spawn(function()
		-- This runs right before a picture is drawn, so the first one with the lines is done by the second time.
		RunService.PreRender:Wait()
		repeat
			RunService.PreRender:Wait()
		until os.clock() - shownAt >= SHOWN_FOR
		for _, line in lines do
			line:Destroy()
		end
	end)
end

return Tracers

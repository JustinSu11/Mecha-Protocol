--!strict
-- Keeps the airlock windows frosted on this player's device until the new arena has arrived here too. The server clears
-- its own windows as soon as the arena stands there. This is for looks only: the server's windows stay solid.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Thaw = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Thaw"))

local WindowCovers = {}

local FADE_TIME = 0.4
-- A little thicker than the window, so the two surfaces don't flicker. In studs.
local THICKER = 0.2

local function cover(window: BasePart): BasePart
	local copy = window:Clone()
	copy.Name = "WindowCover"
	copy.Anchored = true
	copy.CanCollide = false
	copy.CanTouch = false
	copy.CanQuery = false
	copy.Transparency = 0
	copy.Size = window.Size + Vector3.one * THICKER
	copy.Parent = workspace
	return copy
end

local function coverAll(yard: Instance): { BasePart }
	local ring = yard:FindFirstChild("HangarRing")
	local locks = ring and ring:FindFirstChild("Airlocks")
	local covers: { BasePart } = {}
	for _, lock in if locks then locks:GetChildren() else {} do
		local window = lock:FindFirstChild("Forcefield")
		if window and window:IsA("BasePart") then
			table.insert(covers, cover(window))
		end
	end
	return covers
end

function WindowCovers.start()
	local yard = assert(workspace:WaitForChild("SoloYard", math.huge))
	local arena = assert(yard:WaitForChild("Arena", math.huge))
	local layout = assert(arena:WaitForChild("Layout", math.huge))
	local lastPiece = 0
	layout.DescendantAdded:Connect(function()
		lastPiece = os.clock()
	end)
	local function thaw()
		local covers = coverAll(yard)
		local began = os.clock()
		while not Thaw.isOver(os.clock() - began, os.clock() - math.max(began, lastPiece)) do
			RunService.Heartbeat:Wait()
		end
		for _, copy in covers do
			TweenService:Create(copy, TweenInfo.new(FADE_TIME), { Transparency = 1 }):Play()
		end
		task.wait(FADE_TIME)
		for _, copy in covers do
			copy:Destroy()
		end
	end
	local wasFrosted = yard:GetAttribute("Frosted") == true
	yard:GetAttributeChangedSignal("Frosted"):Connect(function()
		local isFrosted = yard:GetAttribute("Frosted") == true
		if wasFrosted and not isFrosted then
			task.spawn(thaw)
		end
		wasFrosted = isFrosted
	end)
end

return WindowCovers

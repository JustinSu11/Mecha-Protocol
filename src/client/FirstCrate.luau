--!strict
-- Opens a new player's free Rustbox by itself: one press takes them out of their mech, and the crate drops in. It always
-- brings a weapon, so there is something to put on the mech right after.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local Guide = require(script.Parent:WaitForChild("Guide"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local RevealScreen = require(script.Parent:WaitForChild("RevealScreen"))

local FirstCrate = {}

local ID, CHOICE = "Rustbox", "Weapon"
-- How often it looks, in seconds, and how long the camera gets to go back to the pilot.
local LOOK_EVERY, SETTLE = 0.2, 0.6

-- Whether the player stands in the hangar with their mech in its dock, at the step that opens the Rustbox.
local function isTime(player: Player): boolean
	if player:GetAttribute("Guide") ~= "Crate" or player:GetAttribute("GuideOnFoot") ~= true then
		return false
	end
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	local isInDock = mech ~= nil and mech:GetAttribute("Piloted") ~= true
	-- Prompts are off while the builder is open.
	return player.Character ~= nil and isInDock and ProximityPromptService.Enabled and not HangarMenu.isOpen()
end

function FirstCrate.start()
	local player = Players.LocalPlayer
	local open = assert(ReplicatedStorage:WaitForChild("OpenCrate", math.huge))
	assert(open:IsA("RemoteFunction"), "OpenCrate has to be a RemoteFunction")
	-- Only players who haven't finished their first fight have a guide.
	while true do
		task.wait(LOOK_EVERY)
		if isTime(player) then
			task.wait(SETTLE)
			if isTime(player) then
				break
			end
		end
	end
	local sent, parts = pcall(function()
		return open:InvokeServer(ID, CHOICE, false)
	end)
	-- They may have opened the builder or a window while the server answered. The crate waits until they are done there.
	while not ProximityPromptService.Enabled or HangarMenu.isOpen() do
		task.wait(LOOK_EVERY)
	end
	if sent and type(parts) == "table" then
		CrateScene.play(ID, Crates.best(parts))
		RevealScreen.show(parts, Crates.list[ID].name)
	else
		Guide.hasCrateFailed = true
	end
end

return FirstCrate

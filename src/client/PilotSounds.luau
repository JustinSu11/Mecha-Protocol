--!strict
-- What only the pilot hears about their own mech in a fight: its weapon energy or its boost runs out, its ability is
-- ready again, and the squad spotted an enemy. When it hits something, wins a kill or is close to exploding is in
-- `FightFeedback`. A hit on it and a lost part sound the same as on any other mech.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ability = require(Shared:WaitForChild("Ability"))
local Spotting = require(Shared:WaitForChild("Spotting"))
local Crosshair = require(script.Parent:WaitForChild("Crosshair"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local Trigger = require(script.Parent:WaitForChild("Trigger"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local PilotSounds = {}

local function number(source: Instance, name: string, otherwise: number): number
	local value = source:GetAttribute(name)
	return if typeof(value) == "number" then value else otherwise
end

local function hasAbility(mech: Instance): boolean
	for _, block in WorkingParts.of(mech) do
		if Ability.of({ block.Name }) then
			return true
		end
	end
	return false
end

function PilotSounds.start()
	local name = tostring(Players.LocalPlayer.UserId)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local function fighting(): Model?
		local mech = mechs:FindFirstChild(name)
		return if mech and mech:IsA("Model") and mech:GetAttribute("Armed") == true then mech else nil
	end

	local watched: Model? = nil
	local boost, isWaiting = 1, false
	-- Whether this press of the trigger clicked already.
	local hasClicked = false
	RunService.PreRender:Connect(function()
		local mech = fighting()
		if not mech then
			-- It exploded or left the fight. What happened to it last has sounds of its own.
			watched = nil
			return
		end
		local now = workspace:GetServerTimeNow()
		local nowBoost = number(mech, "BoostLeft", 1)
		local nowWaiting = Ability.left(number(mech, "AbilityReadyAt", 0), now) > 0
		if mech ~= watched then
			watched, boost, isWaiting = mech, nowBoost, nowWaiting
		end
		if nowBoost == 0 and boost > 0 then
			GameSounds.play("BoostEmpty")
		end
		if isWaiting and not nowWaiting and hasAbility(mech) then
			GameSounds.play("AbilityReady")
		end
		boost, isWaiting = nowBoost, nowWaiting
		-- One click for each press: with the trigger held, the energy runs out again after every shot. Jammed guns say so
		-- themselves.
		local isJammed = Ability.left(number(mech, "JammedUntil", 0), now) > 0
		if not Trigger.isHeld(mech) then
			hasClicked = false
		elseif not hasClicked and not isJammed and Crosshair.isShort(mech, now) then
			hasClicked = true
			GameSounds.play("EnergyEmpty")
		end
	end)

	local spotted: { [string]: true } = {}
	local remote = ReplicatedStorage:WaitForChild("Tags", math.huge)
	assert(remote and remote:IsA("RemoteEvent"), "Tags is a RemoteEvent")
	remote.OnClientEvent:Connect(function(tags: { Spotting.Tag })
		local nowSpotted: { [string]: true } = {}
		local isNew = false
		for _, tag in tags do
			if not tag.isFriend then
				nowSpotted[tag.id] = true
				isNew = isNew or not spotted[tag.id]
			end
		end
		spotted = nowSpotted
		-- Whoever watches from a seat sees the tags of the mech they watch, but it isn't their fight.
		if isNew and fighting() then
			GameSounds.play("Spotted")
		end
	end)
end

return PilotSounds

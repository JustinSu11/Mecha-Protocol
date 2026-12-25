--!strict
-- What only the pilot hears about their own mech in a fight: it is hit, it loses a part, its weapon energy or its boost
-- runs out, its ability is ready again, and the squad spotted an enemy. When it hits something, wins a kill or is close
-- to exploding is in `FightFeedback`.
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
	local losing: RBXScriptConnection? = nil
	local hits, boost = 0, 1
	local hasLost, isWaiting = false, false
	RunService.PreRender:Connect(function()
		local mech = fighting()
		if not mech then
			-- It exploded or left the fight. What happened to it last has sounds of its own.
			watched = nil
			return
		end
		local now = workspace:GetServerTimeNow()
		local nowHits, nowBoost = number(mech, "Hits", 0), number(mech, "BoostLeft", 1)
		local nowWaiting = Ability.left(number(mech, "AbilityReadyAt", 0), now) > 0
		if mech ~= watched then
			if losing then
				losing:Disconnect()
			end
			losing = mech.ChildRemoved:Connect(function(block)
				-- A part that broke off lies loose in the world.
				if block:IsA("BasePart") and block.Parent == workspace then
					hasLost = true
				end
			end)
			watched, hits, boost, isWaiting, hasLost = mech, nowHits, nowBoost, nowWaiting, false
		end
		if nowHits > hits then
			GameSounds.play("HitSelf")
		end
		if hasLost then
			GameSounds.play("PartLost")
		end
		if nowBoost == 0 and boost > 0 then
			GameSounds.play("BoostEmpty")
		end
		if isWaiting and not nowWaiting and hasAbility(mech) then
			GameSounds.play("AbilityReady")
		end
		hits, boost, isWaiting, hasLost = nowHits, nowBoost, nowWaiting, false
		-- The sound's own gap makes this a click now and then, for as long as they hold it. Jammed guns say so themselves.
		local isJammed = Ability.left(number(mech, "JammedUntil", 0), now) > 0
		if Trigger.isHeld(mech) and not isJammed and Crosshair.isShort(mech, now) then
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

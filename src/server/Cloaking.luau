--!strict
-- A cloaking part at work, like Robocraft's Ghost: the mech can't be seen while its weapon energy runs out. It ends early
-- when the pilot presses the key again, attacks or takes damage. The players' devices hide the mech.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Ability = require(ReplicatedStorage.Shared.Ability)
local Energy = require(ReplicatedStorage.Shared.Energy)
local Parts = require(ReplicatedStorage.Shared.Parts)
local MechHealth = require(script.Parent.MechHealth)

local Cloaking = {}

-- How often the players' devices hear how much energy is left, in seconds.
local TELL_EVERY = 0.1

-- What switches off the cloak of each cloaked mech.
local stops: { [Model]: () -> () } = {}

function Cloaking.isOn(mech: Model): boolean
	return stops[mech] ~= nil
end

function Cloaking.stop(mech: Model)
	local stop = stops[mech]
	if stop then
		stop()
	end
end

-- Whether an EMP has this mech jammed right now.
local function isJammed(mech: Model): boolean
	local jammed = mech:GetAttribute("JammedUntil")
	return not Ability.isOver(if typeof(jammed) == "number" then jammed else nil, workspace:GetServerTimeNow())
end

-- Hides a mech with `block`, its cloaking part. Without energy for at least a second, or while an EMP jams it, it does
-- nothing and stays ready.
function Cloaking.start(mech: Model, block: Instance, ability: Parts.Ability)
	local lasts = assert(ability.lasts, "A cloak needs to know how long it lasts")
	local perSecond = Energy.FULL / lasts
	local told = workspace:GetServerTimeNow()
	local energy = Energy.of(mech, told)
	if stops[mech] or energy < perSecond or isJammed(mech) then
		return
	end
	local began = os.clock()

	local function tell(now: number)
		told = now
		mech:SetAttribute("EnergyLeft", energy)
		mech:SetAttribute("EnergySpentAt", now)
	end

	local function isOver(): boolean
		return mech:GetAttribute("Armed") ~= true
			or isJammed(mech)
			or block.Parent ~= mech
			or MechHealth.hitSince(mech, began)
			-- Shots, punches and cuts pay with energy too, so somebody else wrote this: the mech attacked.
			or mech:GetAttribute("EnergySpentAt") ~= told
	end

	local step: RBXScriptConnection
	stops[mech] = function()
		stops[mech] = nil
		step:Disconnect()
		mech:SetAttribute("Cloaked", nil)
		mech:SetAttribute("CloakSeen", nil)
		mech:SetAttribute("AbilityReadyAt", workspace:GetServerTimeNow() + ability.wait)
	end
	tell(told)
	mech:SetAttribute("CloakSeen", ability.far)
	mech:SetAttribute("Cloaked", true)
	step = RunService.Heartbeat:Connect(function()
		if isOver() then
			Cloaking.stop(mech)
			return
		end
		local now = workspace:GetServerTimeNow()
		if now - told >= TELL_EVERY then
			energy = math.max(energy - perSecond * (now - told), 0)
			tell(now)
			if energy == 0 then
				Cloaking.stop(mech)
			end
		end
	end)
end

return Cloaking

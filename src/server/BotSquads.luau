--!strict
-- The bots in the current match. They ride up from an airlock like everyone else.
local Workspace = game:GetService("Workspace")
local BotBrain = require(script.Parent.BotBrain)
local BotBuilds = require(script.Parent.BotBuilds)
local BotPilots = require(script.Parent.BotPilots)
local BotPlan = require(script.Parent.BotPlan)
local Bots = require(script.Parent.Bots)
local Collisions = require(script.Parent.Collisions)
local Fights = require(script.Parent.Fights)
local MechAssembly = require(script.Parent.MechAssembly)
local MechHealth = require(script.Parent.MechHealth)

local BotSquads = {}

export type Bot = { squad: number, name: string }

-- Squads of players count up from 1, so these never meet.
local FIRST_SQUAD = 1000

local random = Random.new()
local list: { [Model]: Bot } = {}

-- Every bot of this match, also the destroyed ones.
function BotSquads.list(): { [Model]: Bot }
	return list
end

-- Puts a squad of `size` bots in an empty airlock. `spacing` is how far apart squadmates stand.
function BotSquads.board(airlock: Model, number: number, size: number, spacing: number): { Model }
	local platform, folder = airlock:FindFirstChild("Platform"), Workspace:FindFirstChild("Mechs")
	assert(platform and platform:IsA("BasePart") and folder, `Missing Platform in {airlock.Name}`)
	local taken: { [string]: boolean } = {}
	for _, bot in list do
		taken[bot.name] = true
	end
	local mechs: { Model } = {}
	for lane = 1, size do
		local build = BotBuilds.list[random:NextInteger(1, #BotBuilds.list)]
		local coat = BotBuilds.COATS[random:NextInteger(1, #BotBuilds.COATS)]
		local painted = BotBuilds.painted(build, coat)
		local across = (lane - (size + 1) / 2) * spacing
		local mech = MechAssembly.create(painted, platform.CFrame * CFrame.new(across, platform.Size.Y / 2, 0))
		local root = mech.PrimaryPart
		assert(root, "The mech has no root")
		root.Anchored = true
		local bot: Bot = { squad = FIRST_SQUAD + number, name = BotPlan.name(taken, random:NextNumber()) }
		taken[bot.name] = true
		mech.Name = bot.name
		mech:SetAttribute("Pilot", bot.name)
		mech:SetAttribute("Squad", bot.squad)
		mech:SetAttribute("InMatch", true)
		MechHealth.add(mech, painted, function()
			BotPilots.die(mech)
		end)
		Collisions.add(mech)
		Fights.unrank(mech)
		mech.Parent = folder
		list[mech] = bot
		table.insert(mechs, mech)
		task.spawn(BotPilots.seat, mech, bot.name)
	end
	return mechs
end

-- Lets the bots go once the lifts are up. `targets` returns the mechs that a squad may fight.
function BotSquads.start(targets: (squad: number) -> { Model })
	for mech, bot in list do
		local root = mech.PrimaryPart
		if mech.Parent and root then
			root.Anchored = false
			Bots.add(mech, BotBrain.skill(random:NextNumber()), function()
				return targets(bot.squad)
			end)
		end
	end
end

-- Takes the bots that are left out of the world.
function BotSquads.remove()
	for mech in list do
		mech:Destroy()
	end
	BotPilots.clear()
end

-- Forgets the last match.
function BotSquads.clear()
	BotSquads.remove()
	table.clear(list)
end

return BotSquads

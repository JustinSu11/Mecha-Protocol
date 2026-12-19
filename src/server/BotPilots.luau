--!strict
-- Puts a pilot in a free rig for each bot, so the hangar shows who drives its mech.
local Players = game:GetService("Players")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")
local Docks = require(script.Parent.Docks)
local PilotTag = require(script.Parent.PilotTag)

local BotPilots = {}

-- Seconds a dead pilot stays in the rig, about as long as a player's body does.
local BODY_TIME = 5
-- Bots are only in the Rookie bracket, where nobody has died often yet.
local MOST_DEATHS = 12

local random = Random.new()
-- The pilot of each bot's mech.
local pilots: { [Model]: Model } = {}

-- One of our own looks from ServerStorage.PilotLooks, which are R15 characters. Without any it is a plain one.
local function newBody(): Model
	local folder = ServerStorage:FindFirstChild("PilotLooks")
	local looks = if folder then folder:GetChildren() else {}
	if #looks > 0 then
		local look = looks[random:NextInteger(1, #looks)]:Clone()
		assert(look:IsA("Model"), `The pilot look {look.Name} isn't a model`)
		return look
	end
	return Players:CreateHumanoidModelFromDescriptionAsync(
		Instance.new("HumanoidDescription"),
		Enum.HumanoidRigType.R15
	)
end

local function folderOf(): Instance
	local found = Workspace:FindFirstChild("Pilots")
	if found then
		return found
	end
	local folder = Instance.new("Folder")
	folder.Name = "Pilots"
	folder.Parent = Workspace
	return folder
end

local function remove(mech: Model)
	local pilot = pilots[mech]
	if pilot then
		pilots[mech] = nil
		Docks.takeBack(pilot)
		pilot:Destroy()
	end
end

-- Gives a mech a pilot with this name. It can take a moment, and the mech can be gone by then.
function BotPilots.seat(mech: Model, name: string)
	local made, body = pcall(newBody)
	if not made then
		warn(`A bot has no pilot: {body}`)
		return
	end
	local root, head = body:FindFirstChild("HumanoidRootPart"), body:FindFirstChild("Head")
	local humanoid = body:FindFirstChildOfClass("Humanoid")
	if not mech.Parent or not root or not root:IsA("BasePart") or not head or not humanoid then
		body:Destroy()
		return
	end
	body.Name = name
	humanoid.DisplayName = name
	root.Anchored = true
	PilotTag.show(head, random:NextInteger(1, MOST_DEATHS))
	if not Docks.lend(body) then
		body:Destroy()
		return
	end
	body.Parent = folderOf()
	pilots[mech] = body
end

-- The pilot dies with the mech, like any other.
function BotPilots.die(mech: Model)
	local pilot = pilots[mech]
	local humanoid = pilot and pilot:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.Health = 0
	end
	task.delay(BODY_TIME, remove, mech)
end

-- Which mech each pilot in a rig is piloting.
function BotPilots.list(): { [Model]: Model }
	local list: { [Model]: Model } = {}
	for mech, pilot in pilots do
		list[pilot] = mech
	end
	return list
end

-- Call after the match, once the bots' mechs are gone.
function BotPilots.clear()
	for mech in table.clone(pilots) do
		remove(mech)
	end
end

return BotPilots

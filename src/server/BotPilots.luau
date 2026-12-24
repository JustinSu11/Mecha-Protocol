--!strict
-- Puts a pilot in the rig of a bot's dock, so the hangar shows who drives its mech.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Workspace = game:GetService("Workspace")
local DockPlan = require(ReplicatedStorage.Shared.DockPlan)
local Docks = require(script.Parent.Docks)
local PilotTag = require(script.Parent.PilotTag)

local BotPilots = {}

-- Seconds a dead pilot stays in the rig, about as long as a player's body does.
local BODY_TIME = 5
-- Most of the players they fight are new, and nobody among those has died often yet.
local MOST_DEATHS = 12

local random = Random.new()
type Seat = { loan: Docks.Loan, pilot: Model? }

-- The dock of each bot's mech, with its pilot once that has loaded.
local seats: { [Model]: Seat } = {}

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

-- Takes the pilot away and gives the dock back.
function BotPilots.remove(mech: Model)
	local seat = seats[mech]
	if seat then
		seats[mech] = nil
		Docks.takeBack(seat.loan)
		if seat.pilot then
			seat.pilot:Destroy()
		end
	end
end

-- Gives a mech a pilot with this name. It can take a moment, and the bot can be gone by then.
function BotPilots.seat(mech: Model, name: string, loan: Docks.Loan)
	local seat: Seat = { loan = loan, pilot = nil }
	seats[mech] = seat
	local made, body = pcall(newBody)
	if not made then
		warn(`A bot has no pilot: {body}`)
		return
	end
	local root, head = body:FindFirstChild("HumanoidRootPart"), body:FindFirstChild("Head")
	local humanoid = body:FindFirstChildOfClass("Humanoid")
	if seats[mech] ~= seat or not root or not root:IsA("BasePart") or not head or not humanoid then
		body:Destroy()
		return
	end
	body.Name = name
	humanoid.DisplayName = name
	root.Anchored = true
	PilotTag.show(head, name, random:NextInteger(1, MOST_DEATHS))
	body:PivotTo(loan.rig + Vector3.yAxis * DockPlan.pilotRise(humanoid.HipHeight, root.Size.Y))
	Docks.setInRig(body, true)
	body.Parent = folderOf()
	seat.pilot = body
end

-- The pilot dies with the mech, like any other.
function BotPilots.die(mech: Model)
	local seat = seats[mech]
	local pilot = seat and seat.pilot
	local humanoid = pilot and pilot:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.Health = 0
	end
	task.delay(BODY_TIME, BotPilots.remove, mech)
end

-- Which mech each pilot in a rig is piloting.
function BotPilots.list(): { [Model]: Model }
	local list: { [Model]: Model } = {}
	for mech, seat in seats do
		if seat.pilot then
			list[seat.pilot] = mech
		end
	end
	return list
end

return BotPilots

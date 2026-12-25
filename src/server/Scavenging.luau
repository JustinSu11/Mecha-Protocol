--!strict
-- Scrap in the arena during a match: picking it up, dropping it when destroyed, and spending it on repairs.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Repair = require(ReplicatedStorage.Shared.Repair)
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local Fights = require(script.Parent.Fights)
local MechHealth = require(script.Parent.MechHealth)

local Scavenging = {}

type Pile = { amount: number, model: Model }
-- Lent Scrap is only for repairs: the mech doesn't drop it or pick up more.
type Purse = { scrap: number, position: Vector3, repairingSince: number?, isLent: boolean }

local CHECK_EVERY = 0.1
-- How close a mech has to get to a pile, measured along the ground. A bigger mech reaches farther.
local REACH = 45
-- How far the middle of a pile sits above the ground.
local PILE_HEIGHT = 3.7
-- Faster than this counts as moving, in studs per second.
local STILL = 4
-- Starting value: how much Scrap a match holds for each mech in it.
local SCRAP_PER_MECH = 480

local piles: { [Pile]: boolean } = {}
local purses: { [Model]: Purse } = {}

local function flat(offset: Vector3): number
	return Vector3.new(offset.X, 0, offset.Z).Magnitude
end

-- The ground under a position, ignoring mechs and loose parts. A destroyed mech's Scrap would hang in the air otherwise.
local function groundUnder(position: Vector3): Vector3
	local mechs = workspace:FindFirstChild("Mechs")
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = if mechs then { mechs } else {}
	params.RespectCanCollide = true
	params.CollisionGroup = "Mechs"
	local hit = workspace:Raycast(position + Vector3.yAxis * 5, Vector3.yAxis * -500, params)
	return if hit then hit.Position else position
end

local function drop(position: Vector3, amount: number)
	local template = ReplicatedStorage:FindFirstChild("ScrapPile")
	assert(template and template:IsA("Model"), "Missing ReplicatedStorage.ScrapPile")
	local model = template:Clone()
	for _, item in model:GetDescendants() do
		if item:IsA("BasePart") then
			-- Shots and crosshairs pass through it.
			item.CanQuery = false
		end
	end
	model:PivotTo(CFrame.new(groundUnder(position) + Vector3.yAxis * PILE_HEIGHT))
	model.Parent = workspace
	local pile: Pile = { amount = amount, model = model }
	piles[pile] = true
end

local function setRepairing(mech: Model, purse: Purse, since: number?)
	purse.repairingSince = since
	if since then
		mech:SetAttribute("RepairStopped", nil)
	end
	mech:SetAttribute("Repairing", since ~= nil)
end

local function update(mech: Model, purse: Purse, seconds: number)
	local root = mech.PrimaryPart
	if not mech.Parent or not root then
		-- Destroyed: what it held is left for anyone to take.
		purses[mech] = nil
		if purse.scrap >= 1 and not purse.isLent then
			drop(purse.position, math.floor(purse.scrap))
		end
		return
	end
	purse.position = root.Position
	local reach = REACH + MechSize.beyond(mech)
	for pile in piles do
		if not purse.isLent and flat(pile.model:GetPivot().Position - root.Position) < reach then
			piles[pile] = nil
			pile.model:Destroy()
			purse.scrap += pile.amount
			Fights.loot(mech, pile.amount)
		end
	end
	local since = purse.repairingSince
	if since then
		-- Moving or taking damage interrupts a repair, and none works outside the closing circle. What was restored stays.
		local moving = flat(root.AssemblyLinearVelocity) > STILL
		-- The closing circle counts as a hit, also between two of its bites.
		local hit = mech:GetAttribute("Outside") == true or MechHealth.hitSince(mech, since)
		local spent = if moving or hit then 0 else MechHealth.repair(mech, seconds, purse.scrap)
		purse.scrap -= spent
		if spent == 0 then
			setRepairing(mech, purse, nil)
			-- The pilot's device says why. The time tells it when to stop saying so.
			mech:SetAttribute("RepairStopped", Repair.whyStopped(moving, hit, MechHealth.condition(mech)))
			mech:SetAttribute("RepairStoppedAt", workspace:GetServerTimeNow())
		end
	end
	mech:SetAttribute("Scrap", math.floor(purse.scrap))
end

-- Starts or stops repairing. Only works for mechs in a running match.
function Scavenging.toggleRepair(mech: Model)
	local purse = purses[mech]
	if purse then
		setRepairing(mech, purse, if purse.repairingSince then nil else os.clock())
	end
end

-- Gives a mech a purse, so it can pick up Scrap and repair.
function Scavenging.add(mech: Model, scrap: number)
	purses[mech] = { scrap = scrap, position = mech:GetPivot().Position, repairingSince = nil, isLent = false }
	mech:SetAttribute("Scrap", scrap)
end

-- Lets a mech without a purse repair outside of a match. Safe to call again and again.
function Scavenging.lend(mech: Model, scrap: number)
	if not purses[mech] then
		purses[mech] = { scrap = scrap, position = mech:GetPivot().Position, repairingSince = nil, isLent = true }
	end
end

-- Ends what `lend` started.
function Scavenging.takeBack(mech: Model)
	local purse = purses[mech]
	if purse and purse.isLent then
		setRepairing(mech, purse, nil)
		purses[mech] = nil
		mech:SetAttribute("Scrap", nil)
	end
end

-- Where the nearest pile is, if there is one within `reach` studs along the ground.
function Scavenging.nearest(position: Vector3, reach: number): Vector3?
	local best: Vector3? = nil
	local least = reach
	for pile in piles do
		local at = pile.model:GetPivot().Position
		local distance = flat(at - position)
		if distance < least then
			best, least = at, distance
		end
	end
	return best
end

local function positionOf(marker: Instance): Vector3?
	if marker:IsA("BasePart") then
		return marker.Position
	elseif marker:IsA("Attachment") then
		return marker.WorldPosition
	end
	return nil
end

-- Fills the arena with Scrap and gives every mech an empty purse.
function Scavenging.begin(yard: Model, mechs: { Model })
	local arena = yard:FindFirstChild("Arena")
	local layout = arena and arena:FindFirstChild("Layout")
	assert(layout, "Missing SoloYard.Arena.Layout")
	local spots: { { position: Vector3, weight: number } } = {}
	local total = 0
	for _, slot in layout:GetChildren() do
		local markers = slot:FindFirstChild("ScrapSpots")
		for _, marker in if markers then markers:GetChildren() else {} do
			local position, weight = positionOf(marker), marker:GetAttribute("ScrapWeight")
			if position and typeof(weight) == "number" then
				table.insert(spots, { position = position, weight = weight })
				total += weight
			end
		end
	end
	for _, spot in spots do
		local amount = math.floor(SCRAP_PER_MECH * #mechs * spot.weight / total + 0.5)
		if amount > 0 then
			drop(spot.position, amount)
		end
	end
	for _, mech in mechs do
		Scavenging.add(mech, 0)
	end
end

-- The looted Scrap a working mech still holds.
function Scavenging.held(mech: Model): number
	local purse = purses[mech]
	return if purse and mech.Parent then math.floor(purse.scrap) else 0
end

-- Call before the surviving mechs go home, so they don't drop what they hold.
function Scavenging.finish()
	for pile in piles do
		pile.model:Destroy()
	end
	table.clear(piles)
	table.clear(purses)
end

local sinceCheck = 0
RunService.Heartbeat:Connect(function(seconds)
	sinceCheck += seconds
	if sinceCheck < CHECK_EVERY then
		return
	end
	for mech, purse in table.clone(purses) do
		update(mech, purse, sinceCheck)
	end
	sinceCheck = 0
end)

return Scavenging

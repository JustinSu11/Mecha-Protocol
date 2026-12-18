--!strict
-- Scrap in the arena during a match: picking it up, dropping it when destroyed, and spending it on repairs.
local RunService = game:GetService("RunService")
local MechHealth = require(script.Parent.MechHealth)

local Scavenging = {}

type Pile = { amount: number, block: BasePart }
type Purse = { scrap: number, position: Vector3, repairingSince: number? }

local CHECK_EVERY = 0.1
-- How close a mech has to get to a pile, measured along the ground.
local REACH = 45
-- Faster than this counts as moving, in studs per second.
local STILL = 4
-- Starting value: how much Scrap a match holds for each mech in it.
local SCRAP_PER_MECH = 60

local piles: { [Pile]: boolean } = {}
local purses: { [Model]: Purse } = {}

local function flat(offset: Vector3): number
	return Vector3.new(offset.X, 0, offset.Z).Magnitude
end

local function drop(position: Vector3, amount: number)
	local block: BasePart = Instance.new("Part")
	block.Name = "ScrapPile"
	block.Size = Vector3.one * 8
	block.Position = position
	block.Anchored = true
	block.CanCollide = false
	block.CanTouch = false
	block.CanQuery = false
	block.Material = Enum.Material.Neon
	block.Color = Color3.fromRGB(255, 200, 60)
	block.Parent = workspace
	local pile: Pile = { amount = amount, block = block }
	piles[pile] = true
end

local function setRepairing(mech: Model, purse: Purse, since: number?)
	purse.repairingSince = since
	mech:SetAttribute("Repairing", since ~= nil)
end

local function update(mech: Model, purse: Purse, seconds: number)
	local root = mech.PrimaryPart
	if not mech.Parent or not root then
		-- Destroyed: what it held is left for anyone to take.
		purses[mech] = nil
		if purse.scrap >= 1 then
			drop(purse.position, math.floor(purse.scrap))
		end
		return
	end
	purse.position = root.Position
	for pile in piles do
		if flat(pile.block.Position - root.Position) < REACH then
			piles[pile] = nil
			pile.block:Destroy()
			purse.scrap += pile.amount
		end
	end
	local since = purse.repairingSince
	if since then
		-- Moving or taking damage interrupts a repair. What was restored stays.
		local moving = flat(root.AssemblyLinearVelocity) > STILL
		local spent = if moving or MechHealth.hitSince(mech, since)
			then 0
			else MechHealth.repair(mech, seconds, purse.scrap)
		purse.scrap -= spent
		if spent == 0 then
			setRepairing(mech, purse, nil)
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
		purses[mech] = { scrap = 0, position = mech:GetPivot().Position, repairingSince = nil }
		mech:SetAttribute("Scrap", 0)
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
		pile.block:Destroy()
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

--!strict
-- Swings the punching arms on this player's device. The server says when a punch lands, and every device winds the arm up
-- for that moment. The solid blocks that get hit stay put.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local ArmSkin = require(Shared:WaitForChild("ArmSkin"))
local Barrel = require(Shared:WaitForChild("Barrel"))
local Parts = require(Shared:WaitForChild("Parts"))
local Punch = require(Shared:WaitForChild("Punch"))

local Arms = {}

local ROD_WIDTH = 5
-- A device that hears of a punch late still shows this much of its wind-up, in seconds.
local SHORTEST = 0.08

-- A punch in the air. `lands` is the server's time, `lead` how long this device had until then, and `at` what it hit.
type Swing = { lands: number, started: number, lead: number, at: Vector3? }
local swings: { [BasePart]: Swing } = {}
-- The last punch of each arm that this device showed.
local seen: { [BasePart]: number } = {}
setmetatable(seen, { __mode = "k" })
local rods: { [BasePart]: Part } = {}

local function forget(block: BasePart)
	local rod = rods[block]
	swings[block], rods[block] = nil, nil
	if rod then
		rod:Destroy()
	end
end

local function weld(block: BasePart, name: string): Weld?
	local joint = block:FindFirstChild(name)
	return if joint and joint:IsA("Weld") then joint else nil
end

-- The rod between the forearm and a fist that slid out of it.
local function stretch(block: BasePart, out: number)
	local rod, fore = rods[block], block:FindFirstChild("Fore")
	if out < 1 or not fore or not fore:IsA("BasePart") then
		if rod then
			rods[block] = nil
			rod:Destroy()
		end
		return
	end
	if not rod then
		local made = Instance.new("Part")
		made.Name = "Piston"
		made.Material = Enum.Material.Metal
		made.Color = Color3.fromRGB(120, 120, 125)
		made.Massless = true
		made.CanCollide, made.CanTouch, made.CanQuery = false, false, false
		local hold = Instance.new("Weld")
		hold.Name = "Hold"
		hold.Part0, hold.Part1 = fore, made
		hold.Parent = made
		made.Parent = block
		rods[block] = made
		rod = made
	end
	rod.Size = Vector3.new(ROD_WIDTH, ROD_WIDTH, out)
	local hold = weld(rod, "Hold")
	if hold then
		hold.C0 = ArmSkin.rod(out)
	end
end

-- How the model of an arm stands in its block, which is upside down on the left of a mech.
local function uprightOf(block: BasePart): CFrame
	local roll = block:GetAttribute("Roll")
	return CFrame.Angles(0, 0, if typeof(roll) == "number" then math.rad(roll) else 0)
end

local function show(block: BasePart, pose: Punch.Pose, way: Vector3)
	local joint = weld(block, "SkinJoint")
	if not joint then
		return
	end
	local shoulder, elbowTurn, wristTurn = ArmSkin.joints(pose, way, uprightOf(block))
	joint.C0 = shoulder
	local elbow, wrist = weld(block, "Elbow"), weld(block, "Wrist")
	if elbow and wrist then
		elbow.C0, wrist.C0 = elbowTurn, wristTurn
	end
	stretch(block, pose.out)
end

-- Moves an arm on by one frame. `aim` is what its mech aims at, as far as this device knows.
function Arms.move(block: BasePart, aim: Vector3?)
	local part = Parts.list[block.Name]
	local gun = part and part.gun
	if not gun then
		return
	end
	local now, clock = os.clock(), workspace:GetServerTimeNow()
	local lands = block:GetAttribute("PunchLands")
	if typeof(lands) == "number" and seen[block] ~= lands then
		if seen[block] == nil then
			block.Destroying:Once(function()
				forget(block)
			end)
		end
		seen[block] = lands
		-- One that is long over stays unseen, such as when a mech comes into view.
		if clock < lands + Punch.WIND then
			swings[block] = {
				lands = lands,
				started = now,
				lead = math.clamp(lands - clock, SHORTEST, Punch.WIND),
			}
		end
	end
	local swing = swings[block]
	if not swing then
		return
	end
	local seconds = Punch.clock(now - swing.started, swing.lead)
	local ahead = block.CFrame.LookVector
	if seconds >= Punch.ends(gun.cooldown) then
		show(block, Punch.REST, -Vector3.zAxis)
		forget(block)
		return
	end
	local from = Barrel.base(block)
	local way = (swing.at or aim or from + ahead * gun.range) - from
	local distance = math.min(way.Magnitude, gun.range)
	local reach = block:GetAttribute("Reach")
	-- Seen from the block, but with the arm upright.
	local upright = block.CFrame * uprightOf(block)
	local toward = if distance < 1 then -Vector3.zAxis else upright:VectorToObjectSpace(way.Unit)
	toward = Barrel.shown(toward, if typeof(reach) == "number" then reach else 0)
	show(block, Punch.pose(seconds, gun.cooldown, distance), toward)
end

-- A punch hit something at this spot, so the fist goes there.
function Arms.landed(block: BasePart, at: Vector3)
	local swing = swings[block]
	if swing then
		swing.at = at
	end
end

-- Whether an arm still has to come back to its place.
function Arms.isBusy(): boolean
	return next(swings) ~= nil
end

return Arms

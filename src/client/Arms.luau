--!strict
-- Swings the punching arms on this player's device. The server says when a punch lands, and every device winds the arm up
-- for that moment. The solid blocks that get hit stay put.
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local ArmSkin = require(Shared:WaitForChild("ArmSkin"))
local Barrel = require(Shared:WaitForChild("Barrel"))
local Parts = require(Shared:WaitForChild("Parts"))
local Punch = require(Shared:WaitForChild("Punch"))
local PunchReach = require(Shared:WaitForChild("PunchReach"))

local GameSounds = require(script.Parent:WaitForChild("GameSounds"))

local Arms = {}

local ROD_WIDTH = 5
-- A device that hears of a punch late still shows this much of its wind-up, in seconds.
local SHORTEST = 0.08

-- A punch in the air. `lands` is the server's time, `lead` how long this device had until then, `goal` what it goes for as
-- far as this device knows, and `at` what it hit.
type Swing = { lands: number, started: number, lead: number, goal: Vector3?, at: Vector3? }
local swings: { [BasePart]: Swing } = {}
-- The last punch of each arm that this device showed.
local seen: { [BasePart]: number } = {}
setmetatable(seen, { __mode = "k" })
local rods: { [BasePart]: Part } = {}

local function weld(block: BasePart, name: string): Weld?
	local joint = block:FindFirstChild(name)
	return if joint and joint:IsA("Weld") then joint else nil
end

-- The joints that the arms of one mech turn in this frame. They all turn at the end, because after each turned joint, Roblox
-- works out the place of every part again as soon as someone asks for one.
local turned: { [Weld]: CFrame } = {}

-- A joint that already stands right is left alone, such as while a fist stays out.
local function turn(joint: Weld, to: CFrame)
	if not joint.C0:FuzzyEq(to, 0.0005) then
		turned[joint] = to
	end
end

-- The rod between the forearm and a fist that slid out of it. It keeps its length and slides out of the forearm with the fist,
-- because a part that changes its size in every frame costs a lot of time.
local function stretch(block: BasePart, out: number, longest: number)
	local rod, fore = rods[block], block:FindFirstChild("Fore")
	if not rod then
		if out < 1 or not fore or not fore:IsA("BasePart") then
			return
		end
		local made = Instance.new("Part")
		made.Name = "Piston"
		made.Material = Enum.Material.Metal
		made.Color = Color3.fromRGB(120, 120, 125)
		made.Size = Vector3.new(ROD_WIDTH, ROD_WIDTH, longest)
		made.Massless = true
		made.CanCollide, made.CanTouch, made.CanQuery = false, false, false
		local hold = Instance.new("Weld")
		hold.Name = "Hold"
		hold.Part0, hold.Part1 = fore, made
		hold.C0 = ArmSkin.rod(out, longest)
		hold.Parent = made
		made.Parent = block
		rods[block] = made
		return
	end
	rod.Transparency = if out < 1 then 1 else 0
	local hold = weld(rod, "Hold")
	if hold and out >= 1 then
		turn(hold, ArmSkin.rod(out, longest))
	end
end

-- How the model of an arm stands in its block, which is upside down on the left of a mech.
local function uprightOf(block: BasePart): CFrame
	local roll = block:GetAttribute("Roll")
	return CFrame.Angles(0, 0, if typeof(roll) == "number" then math.rad(roll) else 0)
end

local function show(block: BasePart, pose: Punch.Pose, way: Vector3, longest: number)
	local joint = weld(block, "SkinJoint")
	if not joint then
		return
	end
	local shoulder, elbowTurn, wristTurn = ArmSkin.joints(pose, way, uprightOf(block))
	turn(joint, shoulder)
	local elbow, wrist = weld(block, "Elbow"), weld(block, "Wrist")
	if elbow and wrist then
		turn(elbow, elbowTurn)
		turn(wrist, wristTurn)
	end
	stretch(block, pose.out, longest)
end

-- Moves an arm on by one frame, which shows after `Arms.settle`. `aim` is what its mech aims at, as far as this device knows.
function Arms.move(mech: Model, block: BasePart, aim: Vector3?)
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
				swings[block], rods[block] = nil, nil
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
			if mech:GetAttribute("Cloaked") ~= true then
				GameSounds.voiced("Punch", block.Name, block, false, block.Position)
			end
		end
	end
	local swing = swings[block]
	if not swing then
		return
	end
	-- How far this fist can slide out.
	local longest = math.max(1, gun.range - Punch.LENGTH)
	local seconds = Punch.clock(now - swing.started, swing.lead)
	local ahead = block.CFrame.LookVector
	if seconds >= Punch.ends(gun.cooldown) then
		show(block, Punch.REST, -Vector3.zAxis, longest)
		swings[block] = nil
		return
	end
	-- Follows the mech it goes for until it lands. One that gets away leaves the fist where it was.
	if aim and seconds < Punch.WIND then
		swing.goal = PunchReach.find(mech, block, aim) or swing.goal
	end
	local from = Barrel.base(block)
	local way = (swing.at or swing.goal or aim or from + ahead * gun.range) - from
	local distance = math.min(way.Magnitude, gun.range)
	local reach = block:GetAttribute("Reach")
	-- Seen from the block, but with the arm upright.
	local upright = block.CFrame * uprightOf(block)
	local toward = if distance < 1 then -Vector3.zAxis else upright:VectorToObjectSpace(way.Unit)
	toward = Barrel.shown(toward, if typeof(reach) == "number" then reach else 0)
	show(block, Punch.pose(seconds, gun.cooldown, distance), toward, longest)
end

-- Turns everything that `move` worked out. Call this once all arms of a mech have moved.
function Arms.settle()
	for joint, to in turned do
		joint.C0 = to
	end
	table.clear(turned)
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

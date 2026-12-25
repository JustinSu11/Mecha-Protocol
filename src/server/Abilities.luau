--!strict
-- What happens when a pilot presses the ability key: a blink, an EMP or a cloak, whichever part the mech carries.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Ability = require(ReplicatedStorage.Shared.Ability)
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local Parts = require(ReplicatedStorage.Shared.Parts)
local Cloaking = require(script.Parent.Cloaking)
local MechHealth = require(script.Parent.MechHealth)
local MoveGuard = require(script.Parent.MoveGuard)
local Practice = require(script.Parent.Practice)

local Abilities = {}

-- The shortest blink, in studs. One stud, with room for how Roblox rounds the length of a path.
local SHORTEST_BLINK = 0.9999
-- Ground that faces up at least this much is a slope that a blink follows, and not a wall. This is 45 degrees, with
-- room for rounding.
local SLOPE = 0.7
-- How many times a blink may turn up a steeper slope.
local TURNS = 3

-- The ability part that is still on the mech, and what it does. One that broke off doesn't work until it is repaired.
local function carried(mech: Model): (Parts.Ability?, Instance?)
	for _, block in mech:GetChildren() do
		local ability = Ability.of({ block.Name })
		if ability then
			return ability, block
		end
	end
	return nil, nil
end

-- Where a jump the way the mech faces would take it, short of anything in the way of its body. Nothing if it has no
-- room to go anywhere.
local function blinkWay(mech: Model, far: number): Vector3?
	local root = mech.PrimaryPart
	local look = root and root.CFrame.LookVector
	local way = look and Vector3.new(look.X, 0, look.Z)
	if not root or not way or way.Magnitude < 0.1 then
		return nil
	end
	-- A practice arena ends at its edge.
	local path = Practice.limit(mech, root.Position, way.Unit * far)
	if not path or path.Magnitude < SHORTEST_BLINK then
		return nil
	end
	local frame, size = mech:GetBoundingBox()
	local body = Vector3.new(size.X, size.Y * Ability.BODY_SHARE, size.Z)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local lifted = frame + Vector3.yAxis * (size.Y - body.Y) / 2
	-- The first thing in the way, and how far away it is. A wide mech on a slope touches the ground with its body, and
	-- a block that starts inside something doesn't notice it. The line from its middle does.
	local function blockedAt(along: Vector3): (RaycastResult?, number?)
		local hit = workspace:Blockcast(lifted, body, along, params)
		local inside = workspace:Raycast(lifted.Position, along, params)
		local past = if inside then inside.Distance - size.Z / 2 else math.huge
		if inside and (not hit or past < hit.Distance) then
			return inside, past
		end
		return hit, if hit then hit.Distance else nil
	end
	-- Straight ahead, or up the slope in front if that gets it further.
	local flat = path.Unit
	local best, climbs = Vector3.zero, 0
	for _ = 0, TURNS do
		local along = (flat + Vector3.yAxis * climbs).Unit * path.Magnitude
		local hit, distance = blockedAt(along)
		local jump = along.Unit * Ability.jump(along.Magnitude, distance)
		if jump:Dot(flat) > best:Dot(flat) then
			best = jump
		end
		local steeper = if hit and hit.Normal.Y >= SLOPE then -hit.Normal:Dot(flat) / hit.Normal.Y else 0
		if steeper <= climbs + 0.001 then
			break
		end
		climbs = steeper
	end
	return if best.Magnitude >= SHORTEST_BLINK then best else nil
end

local function blink(mech: Model, way: Vector3)
	-- The server moves it, so the guard against cheating starts over from the new place.
	mech:PivotTo(mech:GetPivot() + way)
	MoveGuard.watch(mech)
end

-- Switches off the weapons of every enemy mech near this one for a moment.
local function emp(mech: Model, ability: Parts.Ability, now: number)
	local middle, far = mech:GetBoundingBox().Position, ability.far + MechSize.beyond(mech)
	for _, other in MechHealth.enemiesOf(mech) do
		local reach = far + MechSize.beyond(other)
		if (other:GetBoundingBox().Position - middle).Magnitude <= reach then
			-- A short EMP never ends a longer one early.
			local jammed = other:GetAttribute("JammedUntil")
			local ends = now + (ability.lasts or 0)
			other:SetAttribute("JammedUntil", if typeof(jammed) == "number" then math.max(jammed, ends) else ends)
		end
	end
end

-- Uses the mech's ability if it has one and it is ready. Like weapons, it only works in the arena and in practice.
function Abilities.use(mech: Model)
	if mech:GetAttribute("Armed") ~= true then
		return
	end
	-- The same key switches a cloak off again.
	if Cloaking.isOn(mech) then
		Cloaking.stop(mech)
		return
	end
	local ability, block = carried(mech)
	local now = workspace:GetServerTimeNow()
	local readyAt = mech:GetAttribute("AbilityReadyAt")
	if not ability or not block or not Ability.isOver(if typeof(readyAt) == "number" then readyAt else nil, now) then
		return
	end
	if ability.name == "Cloak" then
		-- It counts the wait itself, from when the mech can be seen again.
		Cloaking.start(mech, block, ability)
		return
	end
	local way = if ability.name == "Blink" then blinkWay(mech, ability.far) else nil
	if ability.name == "Blink" and not way then
		-- Right at a wall or at the edge of a practice arena. The ability stays ready.
		return
	end
	-- Every device can read these, to show when it is ready again and that it went off.
	mech:SetAttribute("AbilityReadyAt", now + ability.wait)
	if way then
		-- A device can see the mech at its new place before it hears of the blink, so it can't tell where it left.
		-- This has to be set before the count.
		mech:SetAttribute("BlinkFrom", mech:GetPivot())
	end
	local used = mech:GetAttribute("AbilityUses")
	mech:SetAttribute("AbilityUses", (if typeof(used) == "number" then used else 0) + 1)
	if way then
		blink(mech, way)
	else
		emp(mech, ability, now)
	end
end

return Abilities

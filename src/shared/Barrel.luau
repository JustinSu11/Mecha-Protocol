--!strict
-- Where a gun's barrel ends when it aims at something. Shots and the models that turn both use this, so they agree.
local Aim = require("./Aim")
local Drift = require("./Drift")
local Parts = require("./Parts")
local Styles = require("./Styles")

local Barrel = {}

-- One shot as everyone sees it. `gun` is missing on devices that haven't loaded that mech.
-- `lands` is how many seconds a lobbed shot takes to come down on `to`.
-- `mends` is the part that a repair beam hit, if it gave its mech health. `chases` is the part a missile flies after.
export type Shot = {
	gun: BasePart?,
	from: Vector3,
	to: Vector3,
	lands: number?,
	mends: BasePart?,
	chases: BasePart?,
}

-- Roblox cuts off anything longer than 2,048 studs. This stays a little under it.
local LONGEST = 2000
-- Roblox drops an unreliable message that is too big, so a mech with many guns sends several.
Barrel.SHOTS_PER_MESSAGE = 10
-- A line shorter than this, in studs, can't be seen.
local SHORTEST = 0.05

-- How many equally long pieces a line of this length is drawn in. 0 for one that is too short to see.
function Barrel.sections(length: number): number
	return if length < SHORTEST then 0 else math.ceil(length / LONGEST)
end

-- Splits shots into messages. Any message can arrive late or never, so all pellets of one gun go into the same one.
-- The shots of a gun come one after another in `shots`.
function Barrel.messages(shots: { Shot }): { { Shot } }
	local messages: { { Shot } } = {}
	local message: { Shot } = {}
	local first = 1
	while first <= #shots do
		local last = first
		while last < #shots and shots[last + 1].gun == shots[first].gun do
			last += 1
		end
		if #message == 0 or #message + last - first + 1 > Barrel.SHOTS_PER_MESSAGE then
			message = {}
			table.insert(messages, message)
		end
		table.move(shots, first, last, #message + 1, message)
		first = last + 1
	end
	return messages
end

-- What a gun at `at` points at when its pellets fly `ways`, which are the directions of those that arrived. They are
-- scattered up to `spread` degrees around the aim. `aimAt` is what the pilot aims at, as far as this device knows.
function Barrel.middle(at: Vector3, ways: { Vector3 }, spread: number, aimAt: Vector3?): Vector3
	local sum = Vector3.zero
	for _, way in ways do
		sum += way
	end
	local aim = aimAt and (aimAt - at).Unit
	local isCurrent = aim ~= nil
	for _, way in ways do
		-- A pellet too far off means that the aim is from an earlier shot. One degree leaves room for a moving mech.
		isCurrent = isCurrent and aim ~= nil and Aim.within(way:Dot(aim), spread + 1)
	end
	return if aimAt and isCurrent then aimAt else at + sum
end

-- The direction a gun shows when it points along `way`, seen from the gun itself, where -Z is straight ahead. Its mech
-- can be somewhere else on this device than on the server, so the line to a target can be past what the gun reaches.
-- Then it stops at its limit, `reach` in degrees.
function Barrel.shown(way: Vector3, reach: number): Vector3
	local side = Vector3.new(way.X, way.Y, 0)
	if math.deg(math.atan2(side.Magnitude, -way.Z)) <= reach then
		return way
	end
	-- Straight behind it, every side is as close.
	local out = if side.Magnitude < 1e-3 then Vector3.xAxis else side.Unit
	local angle = math.rad(reach)
	return out * math.sin(angle) - Vector3.zAxis * math.cos(angle)
end

-- Where the pipe of each style of mortar ends while it points straight ahead, in studs from the middle of its block.
local MOUTHS: { [string]: Vector3 } = {
	Mortar = Vector3.new(0, 7.55, -4.45),
	["Siege mortar"] = Vector3.new(0, 6.6, -3.95),
	["Quick fuse"] = Vector3.new(0, 8, -5.25),
	Carpet = Vector3.new(0, 8.55, -5.6),
}

-- The pipe of every mortar leans this far to the front, in degrees from straight up.
local LEAN = math.rad(28)

-- How the model of a gun turns toward `target`, in the space of its block. A mortar only turns on its base, which stays
-- flat, because its shells go up and over anyway.
function Barrel.facing(block: BasePart, target: Vector3): CFrame
	local part = Parts.list[block.Name]
	local toward = block.CFrame:PointToObjectSpace(target)
	if part and part.gun and part.gun.lob then
		toward = Vector3.new(toward.X, 0, toward.Z)
	end
	if toward.Magnitude < 1e-3 then
		return CFrame.identity
	end
	local reach = block:GetAttribute("Reach")
	if typeof(reach) == "number" then
		toward = Barrel.shown(toward, reach)
	end
	local up = if math.abs(toward.Unit.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	-- A drone floats, so it stays upright however its snap is turned. Straight up and down have no upright.
	if part and part.gap then
		local sky = block.CFrame:VectorToObjectSpace(Vector3.yAxis)
		up = if math.abs(toward.Unit:Dot(sky)) < 0.9999 then sky else block.CFrame:VectorToObjectSpace(Vector3.zAxis)
	end
	return CFrame.lookAt(Vector3.zero, toward, up)
end

-- Where the model of a part hangs. It rides on the mech's body, which bounces with every step, but its block doesn't.
local function hangs(block: BasePart): CFrame
	local joint = block:FindFirstChild("SkinJoint")
	local mount = if joint and joint:IsA("Weld") then joint.Part0 else nil
	return if mount then mount.CFrame else block.CFrame
end

-- How far the model of a drone is from its block at `clock` seconds, in the space of its block. Nothing for other parts.
function Barrel.adrift(block: BasePart, clock: number): Vector3
	local part = Parts.list[block.Name]
	if not (part and part.gap) then
		return Vector3.zero
	end
	local index = block:GetAttribute("Index")
	return Vector3.new(Drift.offset(clock, if typeof(index) == "number" then index else 0))
end

-- Where the line of a shot starts: at the muzzle that players see. The model of a drone drifts, but its block doesn't.
function Barrel.tip(block: BasePart, target: Vector3, from: Vector3, clock: number): Vector3
	local part = Parts.list[block.Name]
	if not (part and part.gap and block:FindFirstChild("SkinJoint")) then
		return from
	end
	local muzzle = Barrel.facing(block, target).LookVector * block.Size.Z / 2
	return hangs(block) * (muzzle + Barrel.adrift(block, clock))
end

-- Where a mortar's shell comes out when it is fired at `target`. Nothing for other guns, and for a mortar that has no
-- model to come out of.
function Barrel.mouth(block: BasePart, target: Vector3): Vector3?
	local part = Parts.list[block.Name]
	if not (part and part.gun and part.gun.lob and block:FindFirstChild("SkinJoint")) then
		return nil
	end
	local mouth = MOUTHS[Styles.of(Parts.jobs[block.Name], part.grade).name]
	return if mouth then hangs(block) * Barrel.facing(block, target) * mouth else nil
end

-- Which way a mortar's pipe points when it is fired at `target`.
function Barrel.pipe(block: BasePart, target: Vector3): Vector3
	local out = Vector3.new(0, math.cos(LEAN), -math.sin(LEAN))
	local pipe = (hangs(block) * Barrel.facing(block, target)):VectorToWorldSpace(out)
	return pipe
end

-- Whether a mortar has three thin pipes instead of one wide one.
function Barrel.isThin(id: string): boolean
	local part = Parts.list[id]
	return part ~= nil and Parts.jobs[id] == "Mortar" and Styles.of(Parts.jobs[id], part.grade).name == "Carpet"
end

-- The end of the launch tube closest to `from` when a gun aims at `target`. The model marks its tubes with attachments
-- named `Tube` on its PrimaryPart. Nothing for a model without them.
function Barrel.tube(block: BasePart, target: Vector3, from: Vector3): Vector3?
	local skin = block:FindFirstChild("Skin")
	local root = if skin and skin:IsA("Model") then skin.PrimaryPart else nil
	if not root then
		return nil
	end
	local stands = hangs(block) * Barrel.facing(block, target)
	local best: Vector3? = nil
	for _, item in root:GetChildren() do
		if item.Name == "Tube" and item:IsA("Attachment") then
			local at = stands * item.Position
			if not best or (at - from).Magnitude < (best - from).Magnitude then
				best = at
			end
		end
	end
	return best
end

-- Whether a shot was a punch, which has no bullet to show.
function Barrel.isPunch(gun: BasePart?): boolean
	local part = gun and Parts.list[gun.Name]
	return part ~= nil and part.gun ~= nil and part.gun.punch == true
end

-- Returns nothing if the gun can't turn that far, or if a joint would turn its barrel into another part of the mech.
-- A drone also holds its fire while its barrel touches a part, because it can float right next to one.
function Barrel.muzzle(mech: Model, gun: BasePart, target: Vector3): Vector3?
	local reach = gun:GetAttribute("Reach")
	local path = target - gun.Position
	if typeof(reach) ~= "number" or path.Magnitude < 1 then
		return nil
	end
	local straightness = path.Unit:Dot(gun.CFrame.LookVector)
	if not Aim.within(straightness, reach) then
		return nil
	end
	local muzzle = gun.Position + path.Unit * gun.Size.Z / 2
	local own = Parts.list[gun.Name]
	local floats = own ~= nil and own.gap ~= nil
	-- The reach every mounted gun has always works, even if the model clips a little.
	if not floats and Aim.within(straightness, Aim.FIXED) then
		return muzzle
	end
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and block ~= gun and block:IsA("BasePart") then
			local at = block.CFrame:PointToObjectSpace(muzzle)
			if Aim.inside(at.X, at.Y, at.Z, part.size, floats) then
				return nil
			end
		end
	end
	return muzzle
end

return Barrel

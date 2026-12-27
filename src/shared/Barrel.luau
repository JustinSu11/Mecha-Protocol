--!strict
-- Where a gun's barrel ends when it aims at something. Shots and the models that turn both use this, so they agree.
local Aim = require("./Aim")
local Drift = require("./Drift")
local Parts = require("./Parts")
local Punch = require("./Punch")
local Styles = require("./Styles")

local Barrel = {}

-- One shot as everyone sees it. `gun` is missing on devices that haven't loaded that mech.
-- `lands` is how many seconds a lobbed shot takes to come down on `to`.
-- `mends` is the part that a repair beam hit, if it gave its mech health. `chases` is the part a missile flies after.
-- `soaked` is the share of its damage to the mech it hit that the shield took, from 0 to 1. It is missing for a shot
-- that did no damage, or none yet. `bursts` is for a flak shell that went off next to a mech in the air.
export type Shot = {
	gun: BasePart?,
	from: Vector3,
	to: Vector3,
	lands: number?,
	mends: BasePart?,
	chases: BasePart?,
	soaked: number?,
	bursts: boolean?,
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

-- What each scattergun among these shots points at. It turns once for all its pellets, and they all leave its muzzle.
function Barrel.aims(shots: { Shot }): { [BasePart]: Vector3 }
	local pellets: { [BasePart]: { Vector3 } } = {}
	for _, shot in shots do
		local part = shot.gun and Parts.list[shot.gun.Name]
		local path = shot.to - shot.from
		if shot.gun and part and part.gun and part.gun.pellets and path.Magnitude > 0 then
			local ways = pellets[shot.gun] or {}
			pellets[shot.gun] = ways
			table.insert(ways, path.Unit)
		end
	end
	local aims: { [BasePart]: Vector3 } = {}
	for gun, ways in pellets do
		local mech, part = gun.Parent, Parts.list[gun.Name]
		local aimAt = mech and mech:GetAttribute("AimAt")
		local spread = part.gun and part.gun.spread or 0
		aims[gun] = Barrel.middle(gun.Position, ways, spread, if typeof(aimAt) == "Vector3" then aimAt else nil)
	end
	return aims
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

-- The guns whose model is held on both sides, so it can hang either way up.
-- An arm for the left has a model of its own, which is made for the same half turn.
local HELD_ON_BOTH_SIDES = { Railgun = true, Scattergun = true, Launcher = true, Fist = true }
-- These are held on one side only. Where one would hang upside down, it gets a model of its own like an arm: its mirror image,
-- which stands upright, is still held by its foot and still shows its best side.
local HELD_ON_ONE_SIDE =
	{ Cannon = true, MachineGun = true, Flak = true, Missile = true, Seeker = true, RepairBeam = true }
-- Up to this grade, all of them have a top and a bottom.
local TOP_UP_TO = 6
-- Of the higher grades, only these do. The others look the same upside down.
local WITH_TOP = {
	WarlordCannon = true,
	WarlordMachineGun = true,
	ExtinctionMissile = true,
	GodMissile = true,
	WarlordSeeker = true,
	ColossusSeeker = true,
	CataclysmSeeker = true,
	ExtinctionSeeker = true,
	ColossusRepairBeam = true,
	ForbiddenRepairBeam = true,
}

-- Whether a gun or a wing has a second model, its mirror image, for the left of a mech.
function Barrel.isMirrored(id: string): boolean
	if Parts.jobs[id] == "Wing" then
		return true
	end
	return HELD_ON_ONE_SIDE[Parts.jobs[id]] == true and (Parts.list[id].grade <= TOP_UP_TO or WITH_TOP[id] == true)
end

-- What a gun turns around when it aims away from straight ahead, in the space of its block. Nothing for one that turns around
-- its own up, as most do. `frame` and `roll` are where it goes on its mech and how far its model turned, as in `Barrel.roll`.
function Barrel.axis(id: string, frame: CFrame, roll: number): Vector3?
	local part = Parts.list[id]
	-- Mortars, arms and drones turn in ways of their own.
	if not part.gun or part.gun.lob or part.gun.punch or part.gap then
		return nil
	end
	local top = frame:VectorToObjectSpace(Vector3.yAxis)
	if math.abs(top.Z) > 0.99 then
		-- It points straight up or down until it aims. One on the left without a mirror image hangs upside down on its foot.
		local isOver = (frame * CFrame.Angles(0, 0, math.rad(roll))).RightVector.X < -0.99
		return if isOver then -top else top
	end
	-- On its side, such as on the roof, it turns on its foot, which is on its left.
	return if roll == 0 and math.abs(top.X) > 0.99 then Vector3.xAxis else nil
end

-- How far the model of a gun turns around its own barrel to stand upright, in the space of its block. `frame` is where the
-- block goes on a mech that stands upright, seen from that mech. Every gun is mounted by its left side, so without this
-- it hangs upside down on the left of a mech and lies on its side on the roof.
function Barrel.roll(id: string, frame: CFrame): number
	local isMirrored = Barrel.isMirrored(id)
	if not (HELD_ON_BOTH_SIDES[Parts.jobs[id]] or isMirrored) then
		return 0
	end
	-- A gun that points straight up or down has no upright. On the left of a mech it still gets the half turn, so it is the
	-- mirror image of the one on the right.
	if math.abs(frame.LookVector.Y) > 0.99 then
		return if frame.RightVector.X < -0.99 then 180 else 0
	end
	local best, highest = 0, frame.UpVector.Y
	for turn = 90, 270, 90 do
		local height = (frame * CFrame.Angles(0, 0, math.rad(turn))).UpVector.Y
		if height > highest + 0.01 then
			best, highest = turn, height
		end
	end
	-- Where a mirrored one lies on its side, such as on the roof, it stays on its foot.
	return if isMirrored and best ~= 180 then 0 else best
end

-- One piece of a model: where it is, seen from the middle of the model, and how big it is.
export type Piece = { at: CFrame, size: Vector3 }

-- Whether the model of a gun moves in its block to touch what it sits on. One that rolls can have any of its sides there,
-- and most are slimmer than the block. An arm only hangs by its shoulder, so it never has to.
function Barrel.settles(id: string): boolean
	local job = Parts.jobs[id]
	return HELD_ON_BOTH_SIDES[job] == true and job ~= "Fist"
end

-- How much air is left between a model and what its block sits on, in studs, while the model is turned by `roll` degrees.
-- `width` is how wide the block is. Every gun is mounted by its left side.
function Barrel.air(width: number, roll: number, pieces: { Piece }): number
	local nearest = math.huge
	for _, piece in pieces do
		local at, half = CFrame.Angles(0, 0, math.rad(roll)) * piece.at, piece.size / 2
		local reach = math.abs(at.RightVector.X) * half.X
			+ math.abs(at.UpVector.X) * half.Y
			+ math.abs(at.LookVector.X) * half.Z
		nearest = math.min(nearest, at.Position.X - reach)
	end
	return if nearest < math.huge then math.max(0, nearest + width / 2) else 0
end

-- How far the model of a gun is moved out of the middle of its block, so that it sits on its mount without air. The block
-- has the air that PartBlock measured as `MountAir`, so every device shows the model in the same spot.
function Barrel.seat(block: BasePart): Vector3
	local air = block:GetAttribute("MountAir")
	return if typeof(air) == "number" then Vector3.new(-air, 0, 0) else Vector3.zero
end

-- How the model of a gun turns toward `target`, in the space of its block. A mortar only turns on its base, which stays
-- flat, because its shells go up and over anyway.
function Barrel.facing(block: BasePart, target: Vector3): CFrame
	local part = Parts.list[block.Name]
	local toward = block.CFrame:PointToObjectSpace(target)
	if part and part.gun and part.gun.lob then
		toward = Vector3.new(toward.X, 0, toward.Z)
	end
	local roll = block:GetAttribute("Roll")
	local rest = CFrame.Angles(0, 0, if typeof(roll) == "number" then math.rad(roll) else 0)
	if toward.Magnitude < 1e-3 then
		return rest
	end
	local reach = block:GetAttribute("Reach")
	if typeof(reach) == "number" then
		toward = Barrel.shown(toward, reach)
	end
	toward = toward.Unit
	-- Which side of it stays up, and which one while it points right along that. Then it shows what it would after coming
	-- from straight ahead.
	local up, along = rest.UpVector, Vector3.zAxis * toward:Dot(rest.UpVector)
	local axis = block:GetAttribute("Axis")
	if typeof(axis) == "Vector3" then
		-- Its foot stays down on the roof, so there its side keeps to the axis and not its top.
		up, along = if math.abs(axis.X) > 0.5 then axis:Cross(toward) else axis, rest.UpVector
	end
	-- A drone floats, so it stays upright however its snap is turned.
	if part and part.gap then
		up = block.CFrame:VectorToObjectSpace(Vector3.yAxis)
		along = block.CFrame:VectorToObjectSpace(Vector3.zAxis)
	end
	return CFrame.lookAt(Vector3.zero, toward, if up:Cross(toward).Magnitude < 0.014 then along else up)
end

-- Where the model of a part hangs. It rides on the mech's body, which bounces with every step, but its block doesn't.
local function hangs(block: BasePart): CFrame
	local joint = block:FindFirstChild("SkinJoint")
	local mount = if joint and joint:IsA("Weld") then joint.Part0 else nil
	return if mount then mount.CFrame else block.CFrame
end

-- A part next to a drone: the axis of the drone's block that it is on, its side there, and how far its face is from the
-- middle of that block. `turns` is whether its model turns and can stick out past that face.
type Wall = { axis: number, side: number, far: number, turns: boolean }
-- The parts next to each drone, and when they were last looked up. Parts break off and come back.
-- `was` is the size before the last change, which a model that grows back starts from.
local walls: { [BasePart]: { at: number, list: { Wall }, size: number, was: number } } = {}
setmetatable(walls, { __mode = "k" })
local LOOK_EVERY = 1
-- The room that is left to a part, in studs.
local CLEAR = 0.04
-- How far the model of a mortar can stick out past the sides of its block while it turns, in studs. Danny's agent
-- measured that one stud is enough.
local MORTAR_TURNS = 1
-- The armor of some mortars reaches further out. A drone leans away from it as far as it may, and is made small enough for
-- the rest. With this number it is 80% next to a mortar that touches its block, which is what Danny's agent found clear.
local MORTAR_ARMOR = 1.8
-- The same for a drone with something on its other side, so that it can't lean away. Between two mortars that touch its
-- block it is 48%, which is what Danny's agent found clear.
local MORTAR_SQUEEZE = 1.965

-- How big the model of a drone may be, as a share of its full size: smaller between parts on opposite sides, and next to
-- a mortar that turns. It fits however it is turned, so it keeps that size while it aims. A drone has its cells of
-- 10 studs for itself, so nothing comes closer to its middle than 5 studs, and this never gets below 0.35.
local function sizeBetween(list: { Wall }): number
	local size = 1
	local before, behind = { math.huge, math.huge, math.huge }, { math.huge, math.huge, math.huge }
	for _, wall in list do
		local rooms = if wall.side > 0 then before else behind
		local room = wall.far - CLEAR - (if wall.turns then MORTAR_SQUEEZE else 0)
		rooms[wall.axis] = math.min(rooms[wall.axis], room)
		if wall.turns then
			size = math.min(size, (wall.far - CLEAR - MORTAR_ARMOR + Drift.MOST) / Drift.WIDEST)
		end
	end
	for axis = 1, 3 do
		size = math.min(size, (before[axis] + behind[axis]) / (2 * Drift.WIDEST))
	end
	return size
end

-- All blocks of a mech are turned by quarter turns, so one flat face always separates two of them.
local function wallsOf(block: BasePart, clock: number): ({ Wall }, number, number)
	local known = walls[block]
	if known and math.abs(clock - known.at) < LOOK_EVERY then
		return known.list, known.size, known.was
	end
	local list: { Wall } = {}
	local mech = block.Parent
	for _, other in if mech then mech:GetChildren() else {} do
		local part = Parts.list[other.Name]
		if not part or other == block or not other:IsA("BasePart") then
			continue
		end
		local at = block.CFrame:ToObjectSpace(other.CFrame)
		local middle, size = at.Position, other.Size / 2
		local right, up, back = at.RightVector * size.X, at.UpVector * size.Y, at.LookVector * size.Z
		local places = { middle.X, middle.Y, middle.Z }
		local halves = {
			math.abs(right.X) + math.abs(up.X) + math.abs(back.X),
			math.abs(right.Y) + math.abs(up.Y) + math.abs(back.Y),
			math.abs(right.Z) + math.abs(up.Z) + math.abs(back.Z),
		}
		-- A mortar turns on its base, so nothing sticks out above or below it.
		local base = { at.UpVector.X, at.UpVector.Y, at.UpVector.Z }
		local isMortar = part.gun ~= nil and part.gun.lob ~= nil
		local best: Wall = { axis = 1, side = 1, far = -math.huge, turns = false }
		for axis, place in places do
			-- Two drones share the room between them.
			local far = if part.gap then math.abs(place) / 2 else math.abs(place) - halves[axis]
			if far > best.far then
				local turns = isMortar and math.abs(base[axis]) < 0.5
				best = { axis = axis, side = if place < 0 then -1 else 1, far = far, turns = turns }
			end
		end
		table.insert(list, best)
	end
	local size = sizeBetween(list)
	local was = if not known then size elseif known.size ~= size then known.size else known.was
	walls[block] = { at = clock, list = list, size = size, was = was }
	return list, size, was
end

-- How big the model of a drone is at `clock` seconds, as a share of its full size. It is smaller while it is squeezed
-- between two parts or right next to a mortar. Its block, which gets hit, keeps its size.
function Barrel.size(block: BasePart, clock: number): number
	local _, size = wallsOf(block, clock)
	return size
end

-- Seconds a drone's model takes to grow from nothing to its full size. It shrinks at once, so it never touches a part.
local GROWS_IN = 1.5

-- The size a drone's model shows after `seconds`, from `shown` toward `size`, both shares of its full size.
function Barrel.grow(shown: number, size: number, seconds: number): number
	return if size <= shown then size else math.min(size, shown + seconds / GROWS_IN)
end

-- How far the model of a drone may be from the middle of its block along each axis, while it is turned like `facing`.
local function limits(block: BasePart, clock: number, facing: CFrame): ({ number }, { number })
	local up = facing.UpVector
	local upright = { up.X, up.Y, up.Z }
	local lows, highs = { -math.huge, -math.huge, -math.huge }, { math.huge, math.huge, math.huge }
	-- The same with room for mortars that turn.
	local wideLows, wideHighs = table.clone(lows), table.clone(highs)
	-- How far the closest mortar is on each side.
	local behind, ahead = table.clone(highs), table.clone(highs)
	local list, size, was = wallsOf(block, clock)
	-- A model that is still growing back, such as after a mortar beside it broke off, is smaller than `size` for a moment.
	local skin = block:FindFirstChild("Skin")
	local mark = skin and skin:GetAttribute("Shrunk")
	local shown = if typeof(mark) == "number" then math.min(mark, size) else size
	for _, wall in list do
		local axis = wall.axis
		local reach = Drift.reach(upright[axis] * wall.side)
		local room = wall.far - CLEAR - reach * size
		-- A smaller drone doesn't get to drift closer to a mortar, or its armor would reach it again.
		local wide = if wall.turns then wall.far - CLEAR - MORTAR_TURNS - reach else room
		if wall.turns and shown < size and was < size then
			-- While it grows, it may stay where it was clear at its smaller size, and leans away step by step until it
			-- keeps the distance of its new size.
			local grown = math.clamp((shown - was) / (size - was), 0, 1)
			local small = wall.far - CLEAR - MORTAR_SQUEEZE - reach * shown
			local gap = math.max(0, wall.far - CLEAR - MORTAR_SQUEEZE - reach * size - wide)
			wide = math.max(wide, small - gap * grown)
		end
		if wall.turns then
			local mortars = if wall.side > 0 then ahead else behind
			mortars[axis] = math.min(mortars[axis], wall.far)
		end
		if wall.side > 0 then
			highs[axis] = math.min(highs[axis], room)
			wideHighs[axis] = math.min(wideHighs[axis], wide)
		else
			lows[axis] = math.max(lows[axis], -room)
			wideLows[axis] = math.max(wideLows[axis], -wide)
		end
	end
	for axis = 1, 3 do
		local low, high = lows[axis], highs[axis]
		if low <= high and wideLows[axis] > wideHighs[axis] and math.max(ahead[axis], behind[axis]) < math.huge then
			-- Two mortars that are this close keep it halfway between them, however it is turned.
			lows[axis] = math.clamp((ahead[axis] - behind[axis]) / 2, low, high)
			highs[axis] = lows[axis]
		elseif low <= high then
			-- It gives a mortar as much of that room as the part on its other side leaves.
			lows[axis], highs[axis] = math.min(wideLows[axis], high), math.max(wideHighs[axis], low)
		end
	end
	return lows, highs
end

-- How far the model of a drone is from its block at `clock` seconds, in the space of its block. Nothing for other parts.
-- `facing` is how the model is turned. It keeps clear of the parts next to it.
function Barrel.adrift(block: BasePart, clock: number, facing: CFrame): Vector3
	local part = Parts.list[block.Name]
	if not (part and part.gap) then
		return Vector3.zero
	end
	local index = block:GetAttribute("Index")
	local drift = { Drift.offset(clock, if typeof(index) == "number" then index else 0) }
	return Vector3.new(Drift.fit(drift, limits(block, clock, facing)))
end

-- Where the model of a gun is while it aims at `target`, in the space of its block. The barrels that players see and the
-- lines of their shots both use this, so they stay together.
function Barrel.pose(block: BasePart, target: Vector3, clock: number): CFrame
	local facing = Barrel.facing(block, target)
	return facing + Barrel.seat(block) + Barrel.adrift(block, clock, facing)
end

-- Moves the model of a drone clear of the parts next to it while it is still turning. `at` is where it is, in the space
-- of its block. Its first and last pose being clear doesn't make the ones in between clear.
function Barrel.cleared(block: BasePart, clock: number, at: CFrame): CFrame
	local lows, highs = limits(block, clock, at)
	local place = at.Position
	return at + (Vector3.new(Drift.fit({ place.X, place.Y, place.Z }, lows, highs)) - place)
end

-- Where shots leave the model of a gun, counted from its middle while it points straight ahead. A model can mark the
-- spot with an attachment named `Muzzle` on its PrimaryPart, which shrinks with the model. Its `Shrunk` is the
-- share of its full size that the model of a drone has on this device.
local function muzzleOf(block: BasePart): Vector3
	local skin = block:FindFirstChild("Skin")
	local root = if skin and skin:IsA("Model") then skin.PrimaryPart else nil
	local mark = if root then root:FindFirstChild("Muzzle") else nil
	if mark and mark:IsA("Attachment") then
		return mark.Position
	end
	local shrunk = skin and skin:GetAttribute("Shrunk")
	return Vector3.new(0, 0, -block.Size.Z / 2 * (if typeof(shrunk) == "number" then shrunk else 1))
end

-- Where the muzzle of a gun's model is right now. Nothing for a gun without a model.
function Barrel.live(block: BasePart): Vector3?
	local joint = block:FindFirstChild("SkinJoint")
	if not joint or not joint:IsA("Weld") then
		return nil
	end
	return hangs(block) * joint.C0 * muzzleOf(block)
end

-- Where the line of a shot starts: at the muzzle that players see. The model turns toward what the shot hit, which can
-- be off the aim, and the model of a drone drifts. For a pellet, `target` is what `Barrel.aims` says about its gun, so
-- all of them start at the same spot.
function Barrel.tip(block: BasePart, target: Vector3, from: Vector3, clock: number): Vector3
	local part = Parts.list[block.Name]
	if not (part and part.gun and block:FindFirstChild("SkinJoint")) then
		return from
	end
	return hangs(block) * Barrel.pose(block, target, clock) * muzzleOf(block)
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
-- named `Tube` on its PrimaryPart, or its one missile with the `Muzzle` of any gun. Nothing for a model without them.
function Barrel.tube(block: BasePart, target: Vector3, from: Vector3): Vector3?
	local skin = block:FindFirstChild("Skin")
	local root = if skin and skin:IsA("Model") then skin.PrimaryPart else nil
	if not root then
		return nil
	end
	local stands = hangs(block) * Barrel.facing(block, target)
	local best: Vector3? = nil
	for _, item in root:GetChildren() do
		if (item.Name == "Tube" or item.Name == "Muzzle") and item:IsA("Attachment") then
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

-- Where a gun turns: its middle, or the shoulder of an arm. A punch reaches as far as its range from here.
function Barrel.base(gun: BasePart): Vector3
	if not Barrel.isPunch(gun) then
		return gun.Position
	end
	local roll, at = gun:GetAttribute("Roll"), Punch.JOINTS.shoulder
	local upright = CFrame.Angles(0, 0, if typeof(roll) == "number" then math.rad(roll) else 0)
	return gun.CFrame * upright * Vector3.new(at.x, at.y, at.z)
end

-- Returns nothing if the gun can't turn that far, or if it would turn its barrel into another part of the mech.
-- A mortar only looks to the side: its shells leave upward, so the part next to it isn't in the way.
-- A drone also holds its fire while its barrel touches a part, because it can float right next to one.
function Barrel.muzzle(mech: Model, gun: BasePart, target: Vector3): Vector3?
	local reach = gun:GetAttribute("Reach")
	local base = Barrel.base(gun)
	local path = target - base
	if typeof(reach) ~= "number" or path.Magnitude < 1 then
		return nil
	end
	local straightness = path.Unit:Dot(gun.CFrame.LookVector)
	if not Aim.within(straightness, reach) then
		return nil
	end
	local muzzle = base + path.Unit * gun.Size.Z / 2
	local own = Parts.list[gun.Name]
	local floats = own ~= nil and own.gap ~= nil
	local lobs = own ~= nil and own.gun ~= nil and own.gun.lob ~= nil
	if lobs or (not floats and Aim.within(straightness, Aim.AHEAD)) then
		return muzzle
	end
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and block ~= gun and block:IsA("BasePart") then
			-- The whole barrel counts, or the end of a long one could come out behind a thin part.
			local from = block.CFrame:PointToObjectSpace(gun.Position)
			local way = block.CFrame:PointToObjectSpace(muzzle) - from
			if Aim.crosses(from, way, block.Size, floats) then
				return nil
			end
		end
	end
	return muzzle
end

return Barrel

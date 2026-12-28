--!strict
-- Knows which enemies each squad has spotted, and tells every pilot and spectator which mechs carry a tag: blue ones for
-- the squad, always, and red ones for spotted enemies. An enemy nobody spotted is never sent, so a cheating device
-- doesn't learn where it is.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CameraFrame = require(ReplicatedStorage.Shared.CameraFrame)
local MechSize = require(ReplicatedStorage.Shared.MechSize)
local Spotting = require(ReplicatedStorage.Shared.Spotting)
local MechHealth = require(script.Parent.MechHealth)

local Spotters = {}

-- Seconds between two updates of the tags.
local TICK = 0.2
-- How far a pilot's camera can be farther than it zooms out, in studs: the way the mech goes during a slow connection.
-- How far out it zooms grows with the mech, see src/shared/CameraFrame.luau.
local ON_THE_WAY = 160

-- Until when each mech is spotted, for every side that spotted it.
local marks: { [Model]: { [string]: number } } = {}
-- Who has tags on their screen now.
local told: { [Player]: true } = {}

local function isFighting(mech: Model): boolean
	return mech.Parent ~= nil and mech:GetAttribute("Armed") == true
end

-- A mech without a squad is a side of its own.
local function sideOf(mech: Model): string
	local squad = mech:GetAttribute("Squad")
	return if squad ~= nil then `Squad {squad}` else mech.Name
end

local function isSpotted(mech: Model, side: string, now: number): boolean
	local ends = marks[mech] and marks[mech][side]
	return ends ~= nil and now < ends and mech:GetAttribute("Cloaked") ~= true
end

-- How far a mech's box reaches up from its middle. The box leans with the mech.
local function halfHeight(box: CFrame, size: Vector3): number
	return (
		math.abs(box.RightVector.Y) * size.X
		+ math.abs(box.UpVector.Y) * size.Y
		+ math.abs(box.LookVector.Y) * size.Z
	) / 2
end

-- Where a pilot looks from who says that their camera is at `from`, or nothing if it can't be there. The camera turns
-- around a point above the mech, which lies on the line it looks along, and never goes behind a wall as seen from there.
-- What is behind the first wall doesn't count, so a cheater can't look over the hill they hide behind. An honest camera
-- can be a bit inside a wall or a roof, because it checks for them more coarsely, and still sees what is before it.
local function viewpoint(mech: Model, root: BasePart, from: Vector3, look: Vector3): Vector3?
	local box, size = mech:GetBoundingBox()
	local middle = root.Position
	local flat = Vector3.new(look.X, 0, look.Z)
	-- Where that line is closest to the mech's middle, seen from above.
	local along = if flat.Magnitude > 0.01 then (middle - from):Dot(flat) / flat:Dot(flat) else 0
	local top = box.Position.Y + halfHeight(box, size) - middle.Y
	local height = from.Y + look.Y * math.max(along, 0) - middle.Y
	local _, farthest = CameraFrame.range(MechSize.beyond(mech))
	local pivot = middle + Vector3.yAxis * math.clamp(height, 0, CameraFrame.lift(top, farthest))
	if (from - pivot).Magnitude > farthest + ON_THE_WAY then
		return nil
	end
	local ignored: { Instance } = {}
	for _, other in MechHealth.mechs() do
		table.insert(ignored, other)
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignored
	params.RespectCanCollide = true
	-- The end of the line from `start` to `goal`, or a stud before the first wall on it.
	local function reach(start: Vector3, goal: Vector3): Vector3
		local hit = workspace:Raycast(start, goal - start, params)
		return if hit then hit.Position - (goal - start).Unit else goal
	end
	return reach(reach(middle, pivot), from)
end

-- Whether a line from `from` reaches the mech before anything else.
local function isInSight(from: Vector3, mech: Model, params: RaycastParams): boolean
	local box, size = mech:GetBoundingBox()
	for _, point in Spotting.points(box, size) do
		local way = point - from
		-- On through the whole mech, because there can be a gap at the point itself.
		local hit = workspace:Raycast(from, way + way.Unit * size.Magnitude, params)
		if hit and hit.Instance:IsDescendantOf(mech) then
			return true
		end
	end
	return false
end

-- The enemy under the crosshair, or else the one closest to it that the pilot can see.
local function find(mech: Model, from: Vector3, look: Vector3): Model?
	local enemies: { Model } = {}
	local ignored: { Instance } = { mech }
	for _, enemy in MechHealth.enemiesOf(mech) do
		if enemy:GetAttribute("Cloaked") == true then
			table.insert(ignored, enemy)
		elseif isFighting(enemy) then
			table.insert(enemies, enemy)
		end
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = ignored
	local hit = workspace:Raycast(from, look * Spotting.FAR, params)
	local best: Model?, least = nil, Spotting.BESIDE
	for _, enemy in enemies do
		if hit and hit.Instance:IsDescendantOf(enemy) then
			return enemy
		end
		local point, beside = Spotting.closest(from, look, enemy:GetBoundingBox())
		local isNear = beside <= least and (point - from).Magnitude <= Spotting.FAR
		if isNear and isInSight(from, enemy, params) then
			best, least = enemy, beside
		end
	end
	return best
end

-- `overs` keeps what each mech's box says until the next tick, because reading it goes through every part of the mech.
local function describe(mech: Model, isFriend: boolean, overs: { [Model]: Vector3 }): Spotting.Tag?
	local root = mech.PrimaryPart
	if not root then
		return nil
	end
	local over = overs[mech]
	if not over then
		local box, size = mech:GetBoundingBox()
		over = box.Position + Vector3.yAxis * halfHeight(box, size) - root.Position
		overs[mech] = over
	end
	local pilot, power = mech:GetAttribute("Pilot"), mech:GetAttribute("PowerLeft")
	return {
		id = mech.Name,
		name = if typeof(pilot) == "string" then pilot else mech.Name,
		isFriend = isFriend,
		power = if typeof(power) == "number" then power else 1,
		at = root.Position,
		over = over,
	}
end

-- The tags that the pilot of this mech sees, and everyone who watches it. `overs` is shared by the pilots of one tick.
function Spotters.tagsFor(mech: Model, overs: { [Model]: Vector3 }?): { Spotting.Tag }
	local known: { [Model]: Vector3 } = overs or {}
	local tags: { Spotting.Tag } = {}
	local now, side = workspace:GetServerTimeNow(), sideOf(mech)
	for _, other in MechHealth.mechs() do
		if
			other == mech
			or not isFighting(other)
			or other:GetAttribute("Practice") ~= mech:GetAttribute("Practice")
		then
			continue
		end
		local isFriend = sideOf(other) == side
		local tag = if isFriend or isSpotted(other, side, now) then describe(other, isFriend, known) else nil
		if tag then
			table.insert(tags, tag)
		end
	end
	return tags
end

-- A pilot whose camera is at `from` looks along `look`, which is one stud long, and wants to spot who is there.
function Spotters.use(mech: Model, from: Vector3, look: Vector3)
	local root = mech.PrimaryPart
	local eye = if root and isFighting(mech) then viewpoint(mech, root, from, look) else nil
	if not eye then
		return
	end
	local now, readyAt = workspace:GetServerTimeNow(), mech:GetAttribute("SpotReadyAt")
	if typeof(readyAt) == "number" and now < readyAt then
		return
	end
	local enemy = find(mech, eye, look)
	if not enemy then
		mech:SetAttribute("SpotReadyAt", now + Spotting.MISS_WAIT)
		return
	end
	local seen = marks[enemy] or {}
	seen[sideOf(mech)] = now + Spotting.LASTS
	marks[enemy] = seen
end

-- `mechOf` says which mech a player is piloting.
function Spotters.start(mechOf: (Player) -> Model?)
	local tell = Instance.new("RemoteEvent")
	tell.Name = "Tags"
	tell.Parent = ReplicatedStorage
	Players.PlayerRemoving:Connect(function(player)
		told[player] = nil
	end)

	-- The mech a player pilots in a fight, or else the one they watch from a seat.
	local function viewOf(player: Player): Model?
		local own = mechOf(player)
		if own then
			return if isFighting(own) then own else nil
		end
		local watching, mechs = player:GetAttribute("Watching"), workspace:FindFirstChild("Mechs")
		local watched = if typeof(watching) == "string" and mechs then mechs:FindFirstChild(watching) else nil
		return if watched and watched:IsA("Model") then watched else nil
	end
	local overs: { [Model]: Vector3 } = {}
	local function update(player: Player)
		local mech = viewOf(player)
		local tags = if mech then Spotters.tagsFor(mech, overs) else {}
		if #tags > 0 or told[player] then
			told[player] = if #tags > 0 then true else nil
			tell:FireClient(player, tags)
		end
	end
	task.spawn(function()
		while true do
			task.wait(TICK)
			table.clear(overs)
			for mech in marks do
				if not mech.Parent then
					marks[mech] = nil
				end
			end
			for _, player in Players:GetPlayers() do
				-- An error for one player is logged, or nobody would see tags anymore.
				xpcall(update, function(problem)
					warn(`Tags for {player.UserId} failed: {debug.traceback(tostring(problem))}`)
				end, player)
			end
		end
	end)
end

return Spotters

--!strict
-- Knows which enemies each squad has spotted, and tells every pilot and spectator which mechs carry a tag: blue ones for
-- the squad, always, and red ones for spotted enemies. An enemy nobody spotted is never sent, so a cheating device
-- doesn't learn where it is.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Spotting = require(ReplicatedStorage.Shared.Spotting)
local MechHealth = require(script.Parent.MechHealth)

local Spotters = {}

-- Seconds between two updates of the tags.
local TICK = 0.2
-- How far a pilot's camera can be from their mech, in studs: 320 out, up above a mech of 330, and the way the mech goes
-- during a slow connection.
local CAMERA_REACH = 800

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

local function describe(mech: Model, isFriend: boolean): Spotting.Tag?
	local root = mech.PrimaryPart
	if not root then
		return nil
	end
	local box, size = mech:GetBoundingBox()
	-- The box leans with the mech.
	local half = (
		math.abs(box.RightVector.Y) * size.X
		+ math.abs(box.UpVector.Y) * size.Y
		+ math.abs(box.LookVector.Y) * size.Z
	) / 2
	local pilot, power = mech:GetAttribute("Pilot"), mech:GetAttribute("PowerLeft")
	return {
		id = mech.Name,
		name = if typeof(pilot) == "string" then pilot else mech.Name,
		isFriend = isFriend,
		power = if typeof(power) == "number" then power else 1,
		at = root.Position,
		over = box.Position + Vector3.yAxis * half - root.Position,
	}
end

-- The tags that the pilot of this mech sees, and everyone who watches it.
function Spotters.tagsFor(mech: Model): { Spotting.Tag }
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
		local tag = if isFriend or isSpotted(other, side, now) then describe(other, isFriend) else nil
		if tag then
			table.insert(tags, tag)
		end
	end
	return tags
end

-- A pilot at `from` looks along `look`, which is one stud long, and wants to spot who is there.
function Spotters.use(mech: Model, from: Vector3, look: Vector3)
	local root = mech.PrimaryPart
	if not root or not isFighting(mech) or (from - root.Position).Magnitude > CAMERA_REACH then
		return
	end
	local now, readyAt = workspace:GetServerTimeNow(), mech:GetAttribute("SpotReadyAt")
	if typeof(readyAt) == "number" and now < readyAt then
		return
	end
	local enemy = find(mech, from, look)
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
	local function update(player: Player)
		local mech = viewOf(player)
		local tags = if mech then Spotters.tagsFor(mech) else {}
		if #tags > 0 or told[player] then
			told[player] = if #tags > 0 then true else nil
			tell:FireClient(player, tags)
		end
	end
	task.spawn(function()
		while true do
			task.wait(TICK)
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

--!strict
-- Takes a player from the hangar straight into the yard: to TEST the mech they built, or to TRY a part that is for sale
-- on it for a minute. Either ends with the mech back in its dock, built from their save, which is never changed here.
-- Docks.dock ends both, so leaving the mech, a new clone or a match ends them too.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local MechLayout = require(ReplicatedStorage.Shared.MechLayout)
local TryPart = require(ReplicatedStorage.Shared.TryPart)
local YardSpot = require(ReplicatedStorage.Shared.YardSpot)
local ClearSpot = require(script.Parent.ClearSpot)
local Docks = require(script.Parent.Docks)
local Muster = require(script.Parent.Muster)
local PlayerData = require(script.Parent.PlayerData)
local Practice = require(script.Parent.Practice)
local YardTargets = require(script.Parent.YardTargets)

local TryDrive = {}

local AGAIN = "Please try again in a moment"

-- Which players are on their way out right now, and how many trials each had, so a timer only ends its own.
local starting: { [Player]: boolean } = {}
local trials: { [Player]: number } = {}

-- Whether the player's mech has a part on it that they only try. Such a mech must never go into a match.
function TryDrive.isOn(player: Player): boolean
	return player:GetAttribute("Trying") ~= nil
end

-- Ends a test drive or a trial: the player's own mech stands in its dock and they stand at their rig. Returns false if
-- they weren't on either.
function TryDrive.stop(player: Player): boolean
	if player:GetAttribute("Testing") == nil and not TryDrive.isOn(player) then
		return false
	end
	Docks.dock(player)
	Docks.bringHome(player)
	return true
end

-- Why this player can't go out, or their own build, which has to be fit to leave the dock.
local function check(player: Player): (string?, BuildRules.Build?)
	if not Practice.yard() then
		return "Practice opens with the new hangar", nil
	end
	local data = PlayerData.get(player)
	if not data or starting[player] then
		return AGAIN, nil
	elseif not data.firstFightDone then
		return "Finish your first fight first", nil
	end
	local mech = Docks.piloted(player)
	if mech and mech:GetAttribute("InMatch") == true then
		return "Not during a match", nil
	elseif not Docks.isOutOfMatch(player) then
		return AGAIN, nil
	end
	local build = data.builds[data.selected]
	local problems = BuildRules.problems(build, data.owned)
	if #problems == 0 then
		problems = MechLayout.problems(build)
	end
	if #problems > 0 then
		return table.concat(problems, ". "), nil
	end
	return nil, build
end

-- Puts the player's mech on a free spot by the practice targets. Returns false if there is none.
local function moveOut(player: Player, mech: Model): boolean
	local middle, radius = Practice.yard()
	local home = Docks.homeOf(player)
	if not middle or not radius or not home then
		return false
	end
	local targets: { YardSpot.Point } = {}
	local floor = middle.Y
	for _, ground in YardTargets.grounds() do
		table.insert(targets, { x = ground.X, z = ground.Z })
		floor = ground.Y
	end
	local box, size = mech:GetBoundingBox()
	-- A mech's pivot doesn't have to be in its middle, and it keeps its height above the ground.
	local off = mech:GetPivot():PointToObjectSpace(box.Position)
	local lift = mech:GetPivot().Position.Y - home.Y
	local wide = math.max(size.X, size.Z)
	for _, spot in YardSpot.candidates({ x = middle.X, z = middle.Z }, radius, targets, { x = home.X, z = home.Z }) do
		local at = Vector3.new(spot.x, floor, spot.z)
		local facing = CFrame.lookAt(at, Vector3.new(spot.faceX, floor, spot.faceZ))
		local ground = ClearSpot.free(facing, Vector3.new(wide, size.Y, wide))
		if ground then
			mech:PivotTo(
				facing.Rotation + ground + Vector3.yAxis * lift - facing.Rotation * Vector3.new(off.X, 0, off.Z)
			)
			Docks.handOver(player, mech)
			return true
		end
	end
	return false
end

-- Stands `build` in the dock, marks the player, plugs them in and drives the mech out. Returns why it didn't work.
local function drive(player: Player, build: BuildRules.Build?, mark: string, value: boolean | string): string?
	starting[player] = true
	-- A fresh mech, which also ends whatever they were on.
	Docks.dock(player, build)
	-- Marked before anything can yield, so a launch never takes this mech along.
	player:SetAttribute(mark, value)
	local problem: string? = nil
	local seated = Muster.seat(player)
	local mech = Docks.piloted(player)
	if not seated or not mech or player:GetAttribute(mark) ~= value then
		problem = "Your mech isn't ready yet. Try again in a moment"
	elseif not moveOut(player, mech) then
		problem = "The yard is full. Try again in a moment"
	end
	starting[player] = nil
	-- A match that took their mech meanwhile keeps it.
	local now = Docks.piloted(player)
	if problem and not (now and now:GetAttribute("InMatch") == true) then
		Docks.dock(player)
		Docks.bringHome(player)
	end
	return problem
end

-- Drives the player's own build in the yard. Returns why it didn't work, or nothing.
function TryDrive.test(player: Player): string?
	local problem = check(player)
	if problem then
		return problem
	end
	return drive(player, nil, "Testing", true)
end

-- Drives the player's build with the part `id`, one that is for sale, on it in place of one of theirs, for TryPart.SECONDS from when it stands
-- in the yard. Returns why it didn't work, or nothing.
function TryDrive.try(player: Player, id: string): string?
	local problem, build = check(player)
	if not build then
		return problem
	end
	local tried = TryPart.swap(build, id)
	-- The same part on a mech of any size: its new shape still has to be one that can stand and drive.
	if not tried or #MechLayout.problems(tried) > 0 then
		return "Your mech has nothing this can replace"
	end
	local failed = drive(player, tried, "Trying", id)
	if failed then
		return failed
	end
	local trial = (trials[player] or 0) + 1
	trials[player] = trial
	player:SetAttribute("TryEndsAt", workspace:GetServerTimeNow() + TryPart.SECONDS)
	task.delay(TryPart.SECONDS, function()
		if trials[player] == trial and player.Parent and TryDrive.isOn(player) then
			TryDrive.stop(player)
		end
	end)
	return nil
end

function TryDrive.forget(player: Player)
	starting[player], trials[player] = nil, nil
end

return TryDrive

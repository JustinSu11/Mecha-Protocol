-- Justin approved on 2026-12-24: "TEST in the builder: one press and you drive your build in the yard, with targets.
-- BACK TO BUILD returns you to the same spot." and "TRY IT on a part's page puts it on your own mech for a minute in the
-- yard." Runs the real server rules with a stand-in dock, yard and save.
local StandIns = require("./lib/standIns")
local BuildRules = require("../src/shared/BuildRules")
local MechLayout = require("../src/shared/MechLayout")
local StarterKit = require("../src/shared/StarterKit")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- What the player's dock holds: whether they pilot it, the build that stands there and whether it is in a match.
local piloted = false
local stood: any = nil
local inMatch = false
local free, yard = true, true
local save: any = { builds = { StarterKit.build }, selected = 1, owned = StarterKit.owned, firstFightDone = true }
local player: any
local mech: any = {
	PivotTo = function(self, to)
		self.at = to
	end,
	GetPivot = function()
		return CFrame.new(0, 60, 4170)
	end,
	GetBoundingBox = function()
		return CFrame.new(0, 60, 4170), Vector3.new(50, 100, 50)
	end,
	GetAttribute = function(_, name: string)
		return if name == "InMatch" then inMatch else nil
	end,
}

local world = StandIns.server({
	["server/Docks"] = {
		-- As the real one does, docking ends a test drive or a trial.
		dock = function(_, instead)
			piloted, stood = false, instead or save.builds[1]
			for _, name in { "Testing", "Trying", "TryEndsAt" } do
				player:SetAttribute(name, nil)
			end
		end,
		bringHome = function() end,
		piloted = function()
			return if piloted then mech else nil
		end,
		isOutOfMatch = function()
			return not inMatch
		end,
		homeOf = function()
			return Vector3.new(0, 0, 4170)
		end,
		handOver = function() end,
	},
	["server/Muster"] = {
		seat = function()
			piloted = true
			return true
		end,
	},
	["server/PlayerData"] = {
		get = function()
			return save
		end,
	},
	["server/Practice"] = {
		yard = function()
			if yard then
				return Vector3.new(0, 0, 0), 3202
			end
			return nil
		end,
	},
	["server/YardTargets"] = {
		grounds = function()
			return { Vector3.new(0, 0, 1400) }
		end,
	},
	["server/ClearSpot"] = {
		free = function(at)
			return if free then at.Position else nil
		end,
	},
})
local TryDrive = world.load("server/TryDrive")
player = world.join(1)

local function at(name: string): any
	return player:GetAttribute(name)
end
local function legs(): string
	return stood[7].id
end

-- TEST.
assert(TryDrive.test(player) == nil, "A valid build can't be tested")
assert(at("Testing") == true and piloted, "They are not out on a test drive")
assert(not TryDrive.isOn(player), "A test drive has no tried part")
-- By the target, 1,400 out, and facing it.
local spot = mech.at.Position
assert((Vector3.new(spot.X, 0, spot.Z) - Vector3.new(0, 0, 1400)).Magnitude < 1100, "Not near the targets")
assert(spot.Y == 60, "It keeps its height above the floor")
assert(mech.at.LookVector:Dot((Vector3.new(0, 60, 1400) - spot).Unit) > 0.9, "It doesn't face the targets")
-- BACK TO BUILD.
assert(TryDrive.stop(player), "They can't go back")
assert(not piloted and at("Testing") == nil, "Their mech is not back in its dock")
assert(not TryDrive.stop(player), "There is nothing to go back from")

-- Refusals.
local function refused(why: string?, what: string)
	assert((TryDrive.test(player)) == why or why == nil, `{what}: {TryDrive.test(player)}`)
	assert(TryDrive.try(player, "SalvageLeg") ~= nil, `{what}: a part could be tried`)
	assert(not piloted and at("Testing") == nil and at("Trying") == nil, `{what}: they went out`)
end
yard = false
refused("Practice opens with the new hangar", "A map without a yard")
yard = true
inMatch = true
assert(TryDrive.test(player) ~= nil and at("Testing") == nil, "Someone in a match went out")
inMatch = false
save.firstFightDone = false
refused(nil, "The first fight")
save.firstFightDone = true
save.owned = { JunkLeg = 1, JunkCannon = 1 }
local reason = assert(TryDrive.test(player), "A build with a leg they don't have was taken out")
assert(string.find(reason, "Patchwork Leg", 1, true), `The reason doesn't name the part: {reason}`)
save.owned = StarterKit.owned
free = false
refused(nil, "A full yard")
assert(stood == save.builds[1], "The tried part stayed in the dock")
free = true

-- TRY, for a minute from when it stands in the yard.
-- A mech with every part it can have, and none like the new one.
local own, full = save.builds[1], table.clone(StarterKit.build)
for y = 3, 5 do
	for x = -6, 5 do
		for z = -6, 5 do
			if #full < BuildRules.MAX_PARTS then
				table.insert(full, { id = "JunkCube", cell = { x = x, y = y, z = z }, face = 1 })
			end
		end
	end
end
save.builds[1] = (MechLayout.tidy(full))
assert(#save.builds[1] == BuildRules.MAX_PARTS, "Not a full mech")
assert(TryDrive.try(player, "SalvageShield") == "Your mech has no room for it")
assert(not piloted and at("Trying") == nil, "They went out without the part")
save.builds[1] = own
assert(TryDrive.try(player, "SalvageLeg") == nil, "The part can't be tried")
assert(piloted and TryDrive.isOn(player) and at("Trying") == "SalvageLeg")
assert(legs() == "SalvageLeg", "The mech doesn't have the tried part")
assert(at("TryEndsAt") == world.now + 60, "It doesn't end in a minute")
assert(save.builds[1][7].id == "JunkLeg" and save.owned.SalvageLeg == nil, "The save was changed")
world.pass(59)
assert(TryDrive.isOn(player), "It ended early")
world.pass(2)
assert(not TryDrive.isOn(player) and not piloted and at("TryEndsAt") == nil, "It didn't end after a minute")
assert(legs() == "JunkLeg", "Their own build doesn't stand in the dock")

-- A second trial gets its own minute, whatever the timer of the first one says.
assert(TryDrive.try(player, "SalvageLeg") == nil)
world.pass(30)
assert(TryDrive.stop(player))
assert(TryDrive.try(player, "SalvageCannon") == nil)
world.pass(40)
assert(TryDrive.isOn(player), "The first trial's timer ended the second one")
world.pass(30)
assert(not TryDrive.isOn(player))

assert(#world.errors == 0, world.errors[1])
print("ok: TEST drives the saved build, TRY puts a part on for a minute, and both end in the dock")

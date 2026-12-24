--!strict
-- The list of starter jobs that Justin chose on 2026-12-24: "Six one-time jobs in any order, with the next one always on
-- the hangar screen: beat the target, put a part on, finish a match, destroy a mech, paint your mech, reach level 3. Each
-- pays Scrap, and the last a Rustbox. It never expires and never blocks anything."
local BuildEdit = require("../src/shared/BuildEdit")
local BuildRules = require("../src/shared/BuildRules")
local FirstSteps = require("../src/shared/FirstSteps")
local HudText = require("../src/shared/HudText")
local Levels = require("../src/shared/Levels")
local StarterKit = require("../src/shared/StarterKit")
local TesterKit = require("../src/shared/TesterKit")
local SaveRecord = require("../src/shared/SaveRecord")

local function newPlayer(): SaveRecord.Save
	local _, record = SaveRecord.open(nil, "Test", 0)
	return assert(record).save
end
local function names(steps: { FirstSteps.Step }): string
	local all: { string } = {}
	for _, step in steps do
		table.insert(all, step.name)
	end
	return table.concat(all, ", ")
end
local function progress(save: SaveRecord.Save): (number, string)
	local done, following = FirstSteps.progress(function(id)
		return save.extras[FirstSteps.key(id)] ~= nil
	end)
	return done, if following then following.name else "nothing"
end
local function expect(save: SaveRecord.Save, new: { FirstSteps.Step }, named: string, scrap: number, following: string)
	assert(names(new) == named, `Done: {names(new)} instead of {named}`)
	assert(save.scrap == scrap, `{save.scrap} Scrap instead of {scrap} after {named}`)
	local _, coming = progress(save)
	assert(coming == following, `Next is {coming} instead of {following}`)
end

-- Someone who does them in the order of the list.
local save = newPlayer()
-- The first fight itself leads to the target, so the list starts with what comes after it.
expect(save, FirstSteps.claim(save), "", 0, "Put a part on")
expect(save, FirstSteps.claim(save, true), "Beat the target", 300, "Put a part on")
expect(save, FirstSteps.claim(save, true), "", 300, "Put a part on")
-- Saving the starter mech as it is doesn't count, and neither does taking something off.
save.builds[1] = BuildEdit.remove(StarterKit.build, 5)
expect(save, FirstSteps.claim(save), "", 300, "Put a part on")
local with = BuildEdit.add(StarterKit.build, "JunkCube", { cell = { x = -1, y = 3, z = 0 }, face = 1 })
save.builds[1] = with
expect(save, FirstSteps.claim(save), "Put a part on", 600, "Finish a match")
save.xp = 200
expect(save, FirstSteps.claim(save), "Finish a match", 1100, "Destroy a mech")
save.feats.Kills = 1
expect(save, FirstSteps.claim(save), "Destroy a mech", 1600, "Paint your mech")
save.builds[1] = BuildEdit.paintAll(with, 1, 2)
expect(save, FirstSteps.claim(save), "Paint your mech", 1900, "Reach level 3")
save.xp = Levels.xpFor(3) - 1
expect(save, FirstSteps.claim(save), "", 1900, "Reach level 3")
save.xp = Levels.xpFor(3)
expect(save, FirstSteps.claim(save), "Reach level 3", 1900, "nothing")
assert(save.crates.Rustbox == 1, "The last one gives a Rustbox")
assert(progress(save) == 6)
-- Nothing pays twice, whatever happens to the mech afterward.
save.builds[1] = StarterKit.build
assert(#FirstSteps.claim(save, true) == 0 and save.scrap == 1900 and save.crates.Rustbox == 1, "A step paid twice")
save.builds[1] = with
assert(#FirstSteps.claim(save) == 0 and save.scrap == 1900, "A step paid twice")

-- Any order, and whoever skipped the target isn't sent back to it: destroying any mech counts for it too.
save = newPlayer()
save.firstFightDone = true
save.xp = 200
FirstSteps.claim(save, false)
save.builds[1] = with
FirstSteps.claim(save)
local done, following = progress(save)
assert(done == 2 and following == "Destroy a mech", `{done} done, then {following}`)
save.feats.Kills = 1
expect(save, FirstSteps.claim(save), "Beat the target, Destroy a mech", 1600, "Paint your mech")

-- A new part in place of an old one counts.
save = newPlayer()
local gun = table.clone(StarterKit.build[#StarterKit.build])
gun.id = "JunkMachineGun"
local swapped: BuildRules.Build = table.clone(StarterKit.build)
swapped[#swapped] = gun
save.builds[1] = swapped
assert(names(FirstSteps.claim(save)) == "Put a part on")

-- The IDs are in saves, and every job says where to do it in one short line.
local ids: { string } = {}
for _, step in FirstSteps.list do
	table.insert(ids, step.id)
	assert(#step.name <= 16 and #step.how <= 34, `Too long for a phone: {step.name}`)
	assert((step.scrap ~= nil) ~= (step.crate ~= nil), `{step.name} gives one thing`)
end
assert(table.concat(ids, " ") == "Target Part Match Kill Paint Level")

-- Testers have done them all.
save = newPlayer()
TesterKit.fill(save)
assert(progress(save) == 6 and #FirstSteps.claim(save, true) == 0, "Testers get the first steps")

-- The hangar always says the next one, and a fight never does.
local function show(phase: string): string
	return HudText.format({
		phase = phase,
		timeLeft = 42,
		ready = 0,
		needed = 1,
		alive = 2,
		isReady = false,
		powerLimit = 0,
		mates = "",
		winner = "",
		practiceShield = 0,
		bank = 600,
		xp = 0,
		news = "",
		nextStep = { done = 2, name = "Finish a match", reward = "500 Scrap" },
	})
end
local line = "First steps 2/6: Finish a match for 500 Scrap"
assert(string.find(show("Break"), line, 1, true) and string.find(show("Waiting"), line, 1, true), show("Break"))
assert(
	not string.find(show("Fight"), "First steps", 1, true) and not string.find(show("Launch"), "First steps", 1, true)
)

print("ok: six starter jobs, each paid once, in any order")

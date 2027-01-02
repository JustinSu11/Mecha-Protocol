--!strict
-- Everything the builder shows about a mech while it is built: its numbers, and a check for each rule.
-- The server decides with BuildRules and MechLayout. This only puts their answers side by side.
local Brackets = require("./Brackets")
local BuildRules = require("./BuildRules")
local Damage = require("./Damage")
local MechLayout = require("./MechLayout")
local MechStats = require("./MechStats")
local Parts = require("./Parts")
local Passives = require("./Passives")
local Reload = require("./Reload")
local Saw = require("./Saw")

local BuildSummary = {}

export type Check = { name: string, ok: boolean, text: string }
-- Firepower is the damage per second of every gun and fist firing at once, with every blade touching an enemy. Size is
-- width, height and length.
export type Summary = {
	power: number,
	bracket: string,
	-- How much of the part limit it uses.
	parts: number,
	health: number,
	weight: number,
	carry: number,
	speed: number,
	turnRate: number,
	firepower: number,
	shield: number,
	size: { number },
	checks: { Check },
	problems: { string },
	ready: boolean,
}

-- The type of part, such as Cannon or Track, that has the most Power among a build's parts of one kind.
function BuildSummary.main(build: BuildRules.Build, kind: Parts.Kind): string?
	local power: { [string]: number } = {}
	local best: string? = nil
	for _, placed in build do
		local part, job = Parts.list[placed.id], Parts.jobs[placed.id]
		if part and job and part.kind == kind then
			power[job] = (power[job] or 0) + part.power
			if not best or power[job] > power[best] then
				best = job
			end
		end
	end
	return best
end

-- The grade that has the most Power among a build's parts of one type, such as Cannon. The lower one if two are equal.
function BuildSummary.mainGrade(build: BuildRules.Build, job: string): number?
	local power: { [number]: number } = {}
	for _, placed in build do
		if Parts.jobs[placed.id] == job then
			local part = Parts.list[placed.id]
			power[part.grade] = (power[part.grade] or 0) + part.power
		end
	end
	local best: number? = nil
	for grade, total in power do
		if not best or total > power[best] or (total == power[best] and grade < best) then
			best = grade
		end
	end
	return best
end

-- Marks a summary as not ready because of parts that nothing joins to the rest, by their IDs. The summary itself is of
-- the mech without them, so no other check would count them or say which they are.
function BuildSummary.loose(summary: Summary, ids: { string })
	if #ids == 0 then
		return
	end
	local name = Parts.list[ids[1]].name
	local words = if #ids == 1 then `{name} isn't joined` else `{name} and {#ids - 1} more aren't joined`
	for _, check in summary.checks do
		if check.name == "Parts" then
			check.ok, check.text = false, words
		end
	end
	summary.ready = false
	local them = if #ids == 1 then "it" else "them"
	table.insert(summary.problems, 1, `{words}. Join {them} again, or saving takes {them} off`)
end

-- Only call this with a build whose parts are all joined, as every build in the builder does.
-- `known` and `worked` are its spots and numbers, when the caller has them already.
function BuildSummary.of(
	build: BuildRules.Build,
	owned: { [string]: number },
	known: { MechLayout.Spot }?,
	worked: MechStats.Stats?
): Summary
	local spots = known or MechLayout.place(build)
	local low, high = MechLayout.bounds(build, spots)
	local stats = worked or MechStats.of(build, nil, spots)
	local health, firepower = 0, 0
	local overclocked = Passives.count(build, "Overclock") > 0
	local kinds: { [string]: number } = {}
	local used: { [string]: number } = {}
	local abilities = 0
	-- More guns of one kind add less and less, see Reload.share.
	local guns: { [string]: number } = {}
	local blades = 0
	for _, placed in build do
		local job = Parts.jobs[placed.id]
		local gun = Parts.list[placed.id].gun
		if job and gun then
			guns[job] = (guns[job] or 0) + 1
		end
		blades += if Parts.list[placed.id].cut then 1 else 0
	end
	for _, placed in build do
		local part = Parts.list[placed.id]
		abilities += if part.ability then 1 else 0
		kinds[part.kind] = (kinds[part.kind] or 0) + 1
		used[placed.id] = (used[placed.id] or 0) + 1
		health += part.health
		local gun = part.gun
		if gun and not gun.mend then
			local crowd = Reload.crowd(guns[Parts.jobs[placed.id]] or 1, gun)
			firepower += Parts.shotDamage(gun) / (Reload.time(gun.cooldown, Reload.charge(gun), 1 / crowd, overclocked) + Reload.charge(
				gun
			))
		end
		if part.cut then
			firepower += part.cut / Saw.every(blades)
		end
	end
	local short = 0
	for id, count in used do
		short += math.max(0, count - BuildRules.have(owned, id))
	end

	local size = { math.ceil(high.x - low.x), math.ceil(high.y - low.y), math.ceil(high.z - low.z) }
	local fits = math.max(high.x - low.x, high.y - low.y, high.z - low.z) <= MechLayout.MAX_SIZE
	local moves, grounded = (kinds.Movement or 0) > 0, MechLayout.grounded(build, spots)
	local weapons = kinds.Weapon or 0
	local partCount = BuildRules.partCount(build)
	local checks: { Check } = {
		{
			name = "Movement",
			ok = moves and grounded,
			text = if not moves
				then "Add legs, wheels, tracks, rotors or wings"
				elseif grounded then "Reaches the ground"
				else "No movement part reaches the ground",
		},
		{
			name = "Weapon",
			ok = weapons > 0,
			text = if weapons == 0 then "Add a weapon" elseif weapons == 1 then "1 weapon" else `{weapons} weapons`,
		},
		{
			name = "Size",
			ok = fits,
			text = `{size[1]} x {size[2]} x {size[3]} studs`
				.. (if fits then "" else `, the limit is {MechLayout.MAX_SIZE}`),
		},
		{
			name = "Parts",
			ok = partCount <= BuildRules.MAX_PARTS and abilities <= 1,
			text = if abilities > 1 then "Only one ability part" else `{partCount} of {BuildRules.MAX_PARTS}`,
		},
		{
			name = "Owned",
			ok = short == 0,
			text = if short == 0
				then "Every part is yours"
				elseif short == 1 then "1 part you don't own"
				else `{short} parts you don't own`,
		},
	}

	local problems = BuildRules.problems(build, owned)
	table.move(MechLayout.problems(build), 1, 4, #problems + 1, problems)
	local power = BuildRules.power(build)
	return {
		power = power,
		bracket = Brackets.of(power),
		parts = partCount,
		health = health,
		weight = stats.weight,
		carry = stats.carry,
		speed = stats.speed,
		turnRate = stats.turnRate,
		firepower = firepower,
		shield = Damage.shieldOf(build),
		size = size,
		checks = checks,
		problems = problems,
		ready = #problems == 0,
	}
end

return BuildSummary

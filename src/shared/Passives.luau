--!strict
-- Small effects that some parts have on their own. A mech with several copies still gets each effect once.
-- The server decides when one triggers.
local BuildRules = require("./BuildRules")
local Designs = require("./Designs")
local Pace = require("./Pace")
local Parts = require("./Parts")
local Styles = require("./Styles")

local Passives = {}

-- Styles.luau says which parts have which one, and Designs.luau which second and third designs. `isOwn` is for one that
-- only changes the gun it is on, so each copy of that gun has it. `brief` is for a part's page, where `text` is too long,
-- and `costs` is what that page says the part pays for it.
export type Passive = { name: string, text: string, brief: string?, costs: string?, isOwn: boolean? }

-- Starting values. Times are in seconds and speeds in studs per second.
Passives.CLOAK_TIME = 2
local CLOAK_AGAIN = 20
local BRACE_SPEED = 20 * Pace
local BRACE_SHARE = 0.8
local OVERPRESSURE_AFTER = 5
local OVERPRESSURE_SHARE = 1.15
-- Holding this much harder means the same push moves the mech 30% less.
Passives.ANCHOR_HOLD = 1 / 0.7
Passives.SECOND_WIND_AFTER = 10
Passives.SECOND_WIND_SHARE = 0.25
-- How fast a hop starts, in studs per second. At Roblox's usual gravity it goes about 24 studs up: higher
-- than plain legs, and still too low to be a target for flak.
Passives.SPRING_JUMP = 97
Passives.BALANCE_TURN = 1.1
Passives.CRUSH_SHARE = 1.1
Passives.CRUMPLE_SHARE = 0.9
local RAMJET_SHARE = 1.1
-- How much faster than it can walk a mech has to move before its thrusters must be pushing it.
local RAMJET_MARGIN = 3 * Pace
local DIG_IN_AFTER = 2
local DIG_IN_SHARE = 0.9
Passives.SHRED_TIME = 3
Passives.SHRED_SHARE = 1.1
Passives.FOLLOW_THROUGH_SHARE = 1.1

Passives.list = {
	{
		name = "Cloak",
		text = "invisible for 2 seconds after a part breaks off, at most once every 20 seconds",
		brief = "Invisible for 2 s after losing a part",
	},
	{
		name = "Brace",
		text = "20% less collision damage taken while charging forward",
		brief = "20% less crash damage while charging",
	},
	{
		name = "Overpressure",
		text = "the first shot after 5 seconds without firing deals 15% more damage",
		brief = "First shot after 5 s deals 15% more",
	},
	{ name = "Grip", text = "no speed loss on steep heaps" },
	{ name = "Anchor", text = "pushed around 30% less" },
	{
		name = "Second wind",
		text = "a broken shield comes back at 25% strength after 10 seconds, even under fire, once per match",
		brief = "A broken shield comes back once, at 25%",
	},
	{
		name = "Spring",
		text = "the jump key makes the mech jump about 24 studs, even without thrusters",
		brief = "Jumps 24 studs high, even without thrusters",
	},
	{
		name = "Dig in",
		text = "10% less damage taken after standing still for 2 seconds",
		brief = "10% less damage while standing still",
	},
	{ name = "Crush", text = "the mech's collisions deal 10% more damage" },
	{ name = "Balance", text = "the mech turns 10% faster" },
	{ name = "Crumple zone", text = "10% less collision damage taken" },
	{
		name = "Ramjet",
		text = "collisions deal 10% more damage while thrusters push the mech past its own speed",
		brief = "10% more ramming damage while boosting",
	},
	{
		name = "Spin-up",
		text = "fires up to 25% faster after 2 seconds on the trigger",
		brief = "Fires up to 25% faster while you hold",
	},
	{
		name = "Shred",
		text = "a part it hits takes 10% more damage from everything for 3 seconds",
		brief = "Parts it hits take 10% more damage",
	},
	{ name = "Overclock", text = "all weapons reload 5% faster" },
	{ name = "Follow-through", text = "all punches deal 10% more damage" },
	{
		name = "Direct hit",
		text = "deals 40% more damage to the mech it lands on, but reloads 40% slower and its burst is a third as wide",
		brief = "40% more damage to the mech it hits",
		costs = "Reloads 40% slower, its burst is smaller",
		isOwn = true,
	},
	{
		name = "Splinters",
		text = "a hit throws splinters into 3 more parts nearby for 8% of its damage each, but the hit itself is 10% weaker",
		brief = "Splinters hit 3 more parts nearby",
		costs = "The hit itself is 10% weaker",
		isOwn = true,
	},
} :: { Passive }

local byPart: { [string]: Passive } = {}
for id, part in Parts.list do
	local twists = Designs.twists[Parts.jobs[id]]
	local twist = twists and twists[(table.find(Parts.designs[Parts.first[id]], id) or 1) - 1]
	local wanted = if twist then twist.passive else Styles.of(Parts.jobs[id], part.grade).passive
	for _, passive in Passives.list do
		if passive.name == wanted then
			byPart[id] = passive
		end
	end
end

function Passives.of(id: string): Passive?
	return byPart[id]
end

-- How many parts of a build have a passive. In a fight, `attached` says which parts are still on.
function Passives.count(build: BuildRules.Build, name: string, attached: { boolean }?): number
	local count = 0
	for index, placed in build do
		local passive = Passives.of(placed.id)
		if passive and passive.name == name and (not attached or attached[index]) then
			count += 1
		end
	end
	return count
end

-- `since` is how long ago the mech last cloaked, or nothing if it never did.
function Passives.canCloak(since: number?): boolean
	return not since or since >= CLOAK_AGAIN
end

-- The share of collision damage a mech with Brace takes. `forward` is how fast it moves the way it faces.
function Passives.brace(forward: number): number
	return if forward > BRACE_SPEED then BRACE_SHARE else 1
end

-- The share of collision damage a mech with Ramjet deals. Both are flat speeds: how fast it moves, and how fast its
-- movement parts can carry it. Only thrusters get a mech past its own speed.
function Passives.ramjet(speed: number, own: number): number
	return if speed > own + RAMJET_MARGIN then RAMJET_SHARE else 1
end

-- The share of damage a mech with Dig in takes. `still` is for how long it has stood still.
function Passives.digIn(still: number): number
	return if still >= DIG_IN_AFTER then DIG_IN_SHARE else 1
end

-- The share of damage the first shot deals. `idle` is how long the mech hasn't fired, or nothing if never.
function Passives.overpressure(idle: number?): number
	return if not idle or idle >= OVERPRESSURE_AFTER then OVERPRESSURE_SHARE else 1
end

-- What a build's passives do, one line each, for the builder.
function Passives.describe(build: BuildRules.Build): { string }
	local lines: { string } = {}
	for _, passive in Passives.list do
		local count = Passives.count(build, passive.name)
		if count > 0 then
			local extra = if count > 1 and not passive.isOwn then ". More copies add nothing" else ""
			table.insert(lines, `{passive.name}: {passive.text}{extra}`)
		end
	end
	return lines
end

return Passives

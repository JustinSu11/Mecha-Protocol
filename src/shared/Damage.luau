--!strict
-- Damage rules from docs/DESIGN.md, without any Roblox objects. Only the server changes a mech's damage.
local BuildRules = require("./BuildRules")
local MechLayout = require("./MechLayout")
local Parts = require("./Parts")
local Passives = require("./Passives")

local Damage = {}

-- Health and attached follow the order of the build. `lost` in a result lists the parts that just came off.
-- `shield` is the damage the mech's shield can still soak up, and `secondWind` whether it can still come back.
-- `dealt` is what the shield and the part really lost, so a big hit on a nearly broken part doesn't score extra.
-- `soaked` is how much of that the shield lost.
export type State = {
	build: BuildRules.Build,
	health: { number },
	attached: { boolean },
	-- Which parts hold each other, as MechLayout.links gives it.
	links: { { number } },
	-- Where each part sits, as MechLayout.place gives it. Parts never move, and working it out is slow.
	spots: { MechLayout.Spot },
	power: number,
	shield: number,
	secondWind: boolean,
}
export type Result = { lost: { number }, exploded: boolean, dealt: number, soaked: number, shieldBroke: boolean }
-- What one blast knows about a mech between the parts it hits. `whole` is that all parts still on are one piece, and
-- `power` how much Power they have, so neither is worked out again for every part.
export type Blast = { whole: boolean, power: number? }

-- A mech explodes with this share of its Power left, or less.
Damage.EXPLODES_AT = 0.25
-- A shield refills by itself once the mech took no damage for this many seconds, and goes from empty to full in this many.
Damage.SHIELD_WAIT = 10
Damage.SHIELD_REFILL = 5
-- Shields after the strongest one add this share of theirs, and only this many of them do.
Damage.EXTRA_SHIELD_SHARE = 0.25
Damage.EXTRA_SHIELDS = 4
-- A bot deals this much less to a player's mech for each grade its parts are above Junk.
Damage.BOT_STEP = 0.03
-- Closing speeds below this are free bumps, in studs per second.
Damage.SAFE_SPEED = 20
local SAFE_SPEED = Damage.SAFE_SPEED
local USUAL_IMPACT = 2
local USUAL_RECOIL = 0.3

-- What all shields of a build soak up together: the strongest one in full and a share of the next strongest ones. Without
-- `attached`, every part counts.
function Damage.shieldOf(build: BuildRules.Build, attached: { boolean }?): number
	local shields: { number } = {}
	for index, placed in build do
		local shield = Parts.list[placed.id].shield
		if shield and (not attached or attached[index]) then
			table.insert(shields, shield)
		end
	end
	table.sort(shields, function(a: number, b: number)
		return a > b
	end)
	local total = shields[1] or 0
	for index = 2, math.min(#shields, Damage.EXTRA_SHIELDS + 1) do
		total += shields[index] * Damage.EXTRA_SHIELD_SHARE
	end
	return total
end

-- A fresh copy at full health. The saved build never changes.
function Damage.new(build: BuildRules.Build): State
	local health: { number } = {}
	local attached: { boolean } = {}
	for index, placed in build do
		health[index] = Parts.list[placed.id].health
		attached[index] = true
	end
	return {
		build = build,
		health = health,
		attached = attached,
		links = MechLayout.links(build),
		spots = MechLayout.place(build),
		power = BuildRules.power(build),
		shield = Damage.shieldOf(build, attached),
		secondWind = true,
	}
end

-- What the mech's shield can take when it is full, with the shield parts that are still on.
function Damage.fullShield(state: State): number
	return Damage.shieldOf(state.build, state.attached)
end

-- The share of a bot's damage that a player's mech takes: less for better parts, so they pay off against bots while fights
-- between players stay the same. Parts count by their Power. Body blocks come in one grade only, so they don't count.
function Damage.botShare(build: BuildRules.Build): number
	local above, power = 0, 0
	for _, placed in build do
		local part = Parts.list[placed.id]
		if not Parts.block[placed.id] then
			above += (part.grade - 1) * part.power
			power += part.power
		end
	end
	return if power > 0 then 1 - Damage.BOT_STEP * above / power else 1
end

-- How much health all its parts have together when none is hurt.
function Damage.wholeHealth(state: State): number
	local whole = 0
	for _, placed in state.build do
		whole += Parts.list[placed.id].health
	end
	return whole
end

local function powerOn(state: State): number
	local left = 0
	for index, placed in state.build do
		if state.attached[index] then
			left += Parts.list[placed.id].power
		end
	end
	return left
end

-- How much of the mech's Power is still attached, from 0 to 1.
function Damage.powerLeft(state: State): number
	return powerOn(state) / state.power
end

-- Brings a broken shield back, once. Returns false if it can't come back.
function Damage.restoreShield(state: State): boolean
	local full = Damage.shieldOf(state.build, state.attached)
	local canReturn = state.secondWind and Passives.count(state.build, "Second wind", state.attached) > 0
	if full == 0 or state.shield > 0 or not canReturn or Damage.powerLeft(state) <= Damage.EXPLODES_AT then
		return false
	end
	state.secondWind = false
	state.shield = full * Passives.SECOND_WIND_SHARE
	return true
end

-- Refills the shield for `seconds`, a broken one too, if a shield part is still attached. `quiet` is how long the mech took
-- no damage. Returns whether the shield grew.
function Damage.refillShield(state: State, quiet: number, seconds: number): boolean
	if quiet < Damage.SHIELD_WAIT then
		return false
	end
	local full = Damage.shieldOf(state.build, state.attached)
	if state.shield >= full then
		return false
	end
	state.shield = math.min(full, state.shield + full / Damage.SHIELD_REFILL * seconds)
	return true
end

-- Gives the mech a fresh shield for a new fight, if it still has a shield part.
function Damage.renewShield(state: State)
	state.shield = Damage.shieldOf(state.build, state.attached)
	state.secondWind = true
end

-- Whether the parts that held `index`, which just came off, still hold each other. If they did before, then nothing
-- else falls off. In a body of cubes they do by a short way, so this looks at a few parts and not all of them.
local function stillJoined(state: State, index: number): boolean
	local wanted: { [number]: boolean } = {}
	local missing = -1
	local queue: { number } = {}
	for _, other in state.links[index] do
		if state.attached[other] then
			wanted[other] = true
			missing += 1
			queue[1] = other
		end
	end
	if missing <= 0 then
		return true
	end
	local seen: { [number]: boolean } = { [queue[1]] = true }
	local next = 1
	while queue[next] do
		for _, other in state.links[queue[next]] do
			if state.attached[other] and not seen[other] then
				seen[other] = true
				table.insert(queue, other)
				if wanted[other] then
					missing -= 1
					if missing == 0 then
						return true
					end
				end
			end
		end
		next += 1
	end
	return false
end

-- Damages the shield first, and one part with what is left. If it breaks, the connected piece with the most Power stays
-- and everything else falls off. A blast that hits many parts passes the same `blast` each time, which is much faster.
function Damage.hit(state: State, index: number, amount: number, blast: Blast?): Result
	assert(amount >= 0, "Damage can't be negative")
	local power = blast and blast.power or powerOn(state)
	if blast then
		blast.power = power
	end
	if not state.attached[index] or power / state.power <= Damage.EXPLODES_AT then
		return { lost = {}, exploded = false, dealt = 0, soaked = 0, shieldBroke = false }
	end
	local soaked = math.min(state.shield, amount)
	state.shield -= soaked
	local shieldBroke = soaked > 0 and state.shield == 0
	local hurt = math.min(state.health[index], amount - soaked)
	state.health[index] -= hurt
	local dealt = soaked + hurt
	if state.health[index] > 0 then
		return { lost = {}, exploded = false, dealt = dealt, soaked = soaked, shieldBroke = shieldBroke }
	end

	state.attached[index] = false
	if blast and blast.whole and stillJoined(state, index) then
		power -= Parts.list[state.build[index].id].power
		blast.power = power
		return {
			lost = { index },
			exploded = power / state.power <= Damage.EXPLODES_AT,
			dealt = dealt,
			soaked = soaked,
			shieldBroke = shieldBroke,
		}
	end
	-- The pieces the mech is in now: parts still joined to each other through parts that are still on, the way
	-- Robocraft's cubes held together. Each piece is named after its first part.
	local top: { [number]: number } = {}
	local pieces: { [number]: number } = {}
	local best = 0
	for at, placed in state.build do
		if state.attached[at] and not top[at] then
			top[at] = at
			local queue = { at }
			local next = 1
			while queue[next] do
				for _, other in state.links[queue[next]] do
					if state.attached[other] and not top[other] then
						top[other] = at
						table.insert(queue, other)
					end
				end
				next += 1
			end
		end
		if state.attached[at] then
			local piece = top[at]
			pieces[piece] = (pieces[piece] or 0) + Parts.list[placed.id].power
		end
	end
	for piece, total in pieces do
		if best == 0 or total > pieces[best] or (total == pieces[best] and piece < best) then
			best = piece
		end
	end
	local lost = { index }
	for at in state.build do
		if state.attached[at] and top[at] ~= best then
			state.attached[at] = false
			-- It has to be built again from nothing.
			state.health[at] = 0
			table.insert(lost, at)
		end
	end
	-- Only the best piece is left now.
	power = powerOn(state)
	if blast then
		blast.whole = true
		blast.power = power
	end
	return {
		lost = lost,
		exploded = power / state.power <= Damage.EXPLODES_AT,
		dealt = dealt,
		soaked = soaked,
		shieldBroke = shieldBroke,
	}
end

-- Like `hit`, but when the part breaks, what is left of the damage goes on into the parts that were joined to it, the
-- closest to where the hit landed first, and into at most `further` more parts. So a hole grows from the part that was
-- hit and never jumps a gap.
function Damage.carry(state: State, index: number, amount: number, further: number, blast: Blast?): Result
	-- Without one, every part that breaks would search the whole mech again.
	local shared: Blast = blast or { whole = false }
	local total = Damage.hit(state, index, amount, shared)
	local from = state.spots[index].position
	local broken = { index }
	local broke = #total.lost > 0
	for _ = 1, further do
		local left = amount - total.dealt
		if not broke or total.exploded or left <= 0 then
			break
		end
		local next, nearest = nil, math.huge
		for _, gone in broken do
			for _, other in state.links[gone] do
				if state.attached[other] then
					local at = state.spots[other].position
					local far = (at.x - from.x) ^ 2 + (at.y - from.y) ^ 2 + (at.z - from.z) ^ 2
					if far < nearest or (far == nearest and next and other < next) then
						next, nearest = other, far
					end
				end
			end
		end
		if not next then
			break
		end
		local result = Damage.hit(state, next, left, shared)
		broke = #result.lost > 0
		table.insert(broken, next)
		table.move(result.lost, 1, #result.lost, #total.lost + 1, total.lost)
		total.exploded = result.exploded
		total.dealt += result.dealt
	end
	return total
end

-- Whether a hit like `carry` would make the mech explode, without doing it.
function Damage.isLethal(state: State, index: number, amount: number, further: number): boolean
	local copy = table.clone(state)
	copy.health, copy.attached = table.clone(state.health), table.clone(state.attached)
	return Damage.carry(copy, index, amount, further).exploded
end

-- What a railgun shot still carries after a hit that `dealt` of its `amount`: a part that broke lets the rest go on,
-- and a shield stops the whole shot.
function Damage.pierces(amount: number, dealt: number, soaked: number): number
	if soaked > 0 or dealt <= 0 then
		return 0
	end
	return math.max(amount - dealt, 0)
end

-- What a collision does to the part that was struck and to the part that struck it.
function Damage.collision(striker: Parts.Part, closingSpeed: number): (number, number)
	local struck = math.max(closingSpeed - SAFE_SPEED, 0) * (striker.impact or USUAL_IMPACT)
	return struck, struck * (striker.recoil or USUAL_RECOIL)
end

-- Damage to each of two parts that hit each other. Each speed is how fast that part was moving toward the other one.
-- A part only counts as striking if it was moving in fast enough itself. `dealA` and `dealB` are the shares of damage
-- their mechs deal. They don't change what a part takes from its own strike.
function Damage.clash(
	a: Parts.Part,
	b: Parts.Part,
	speedA: number,
	speedB: number,
	dealA: number,
	dealB: number
): (number, number)
	local toA, toB = 0, 0
	if speedA > SAFE_SPEED then
		local struck, recoil = Damage.collision(a, speedA + speedB)
		toA += recoil
		toB += struck * dealA
	end
	if speedB > SAFE_SPEED then
		local struck, recoil = Damage.collision(b, speedA + speedB)
		toA += struck * dealB
		toB += recoil
	end
	return toA, toB
end

return Damage

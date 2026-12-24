--!strict
-- The part roster in the design doc says what each style gains and what it pays. This reads those sentences and checks
-- them against the parts players get, so a part that doesn't do what its row says fails, and so does one that changes
-- something its row doesn't mention. A sentence this test can't read fails too: teach it here, don't skip it.
local fs = require("@lune/fs")

local Grades = require("../src/shared/Grades")
local Parts = require("../src/shared/Parts")
local Passives = require("../src/shared/Passives")
local Styles = require("../src/shared/Styles")

type Stats = { [string]: number }
-- What a row says about one number: `times` the plain part's, or exactly `is`. `was` is what it says the plain one has.
-- `within` is how far off a rounded number in the text may be.
type Claim = { stat: string, times: number?, is: number?, was: number?, within: number? }

-- "Part grades": every grade is 5% of the Junk part stronger than the one before. Only these numbers grow.
local GROWS =
	{ health = true, carry = true, impact = true, cut = true, thrust = true, shield = true, damage = true, far = true }
-- "Collisions": a part that isn't made for hitting has an impact rating of 2, at every grade.
local USUAL_IMPACT = 2

local function statsOf(part: Parts.Part): Stats
	local stats: Stats = { health = part.health, weight = part.weight }
	local function add(name: string, value: number?)
		if value then
			stats[name] = value
		end
	end
	add("speed", part.speed)
	add("carry", part.carry)
	add("impact", part.impact)
	add("cut", part.cut)
	add("recoil", part.recoil)
	add("thrust", part.thrust)
	add("climb", part.climb)
	add("jump", part.jump)
	add("float", part.float)
	add("firm", part.firm)
	add("hold", part.hold)
	add("steady", part.steady)
	add("shield", part.shield)
	add("gap", part.gap)
	add("reach", part.reach)
	local skate, ability, gun = part.skate, part.ability, part.gun
	if skate then
		add("skateSpeed", skate.speed)
		add("skateHold", skate.hold)
		add("skateClimb", skate.climb)
	end
	if ability then
		add("wait", ability.wait)
		add("far", ability.far)
		add("lasts", ability.lasts)
	end
	if gun then
		add("damage", gun.damage)
		add("range", gun.range)
		-- What a player notices is the time from one shot to the next, with the charge in it. A missile launcher only
		-- locks once, before its first shot.
		add("every", gun.cooldown + (if gun.fly then 0 else gun.charge or 0))
		add("charge", gun.charge)
		add("pellets", gun.pellets)
		add("spread", gun.spread)
		add("splash", gun.splash)
		add("lob", gun.lob)
		add("flak", gun.flak)
		add("seek", gun.seek)
		add("fly", gun.fly)
	end
	return stats
end

-- Sentences of the form "25% more health". Each word list maps to the number it is about.
local MORE = {
	["health"] = "health",
	["range"] = "range",
	["thrust"] = "thrust",
	["collision damage"] = "impact",
	["collision damage dealt"] = "impact",
}

-- A percentage that was made bigger or smaller, as a factor.
local function factor(percent: string?, isUp: boolean): number
	local share = (tonumber(percent) or error("Not a number")) / 100
	return if isUp then 1 + share else 1 - share
end

-- What one sentence says, or nothing if it can't be read. `plain` is the plain part of the same type.
local function read(text: string, plain: Stats): { Claim }?
	local function has(stat: string): boolean
		return plain[stat] ~= nil
	end
	local percent, word, what = string.match(text, "^(%d+)%% (%a+) ([%a ]+)$")
	if percent and (word == "more" or word == "less") then
		local stat = MORE[what]
		-- A blade cuts and charges, and its style changes both.
		if what == "damage" and has("cut") then
			local times = factor(percent, word == "more")
			return { { stat = "impact", times = times }, { stat = "cut", times = times } }
		end
		if what == "damage" then
			stat = if has("damage") then "damage" else "impact"
		end
		return if stat then { { stat = stat, times = factor(percent, word == "more") } } else nil
	end
	percent, word = string.match(text, "^(%d+)%% (%a+)$")
	if percent then
		if word == "faster" or word == "slower" then
			local claims: { Claim } = { { stat = "speed", times = factor(percent, word == "faster") } }
			if has("skateSpeed") then
				table.insert(claims, { stat = "skateSpeed", times = factor(percent, word == "faster") })
			end
			return claims
		elseif word == "heavier" or word == "lighter" then
			return { { stat = "weight", times = factor(percent, word == "heavier") } }
		elseif word == "stronger" or word == "weaker" then
			return { { stat = "shield", times = factor(percent, word == "stronger") } }
		end
		return nil
	end

	-- Sentences with one percentage in a fixed place, as a pattern, the number it is about and which way it goes.
	local shares: { { any: string, stat: string, isUp: boolean } } = {
		{ any = "^skates (%d+)%% faster$", stat = "skateSpeed", isUp = true },
		{ any = "^carries (%d+)%% more$", stat = "carry", isUp = true },
		{ any = "^carries (%d+)%% less$", stat = "carry", isUp = false },
		{ any = "^jumps (%d+)%% higher$", stat = "jump", isUp = true },
		{ any = "^jumps (%d+)%% further$", stat = "far", isUp = true },
		{ any = "^jumps (%d+)%% less far$", stat = "far", isUp = false },
		{ any = "^reaches (%d+)%% further$", stat = "far", isUp = true },
		{ any = "^reaches (%d+)%% less far$", stat = "far", isUp = false },
		{ any = "^hides the mech for (%d+)%% longer$", stat = "lasts", isUp = true },
		{ any = "^hides the mech for (%d+)%% less time$", stat = "lasts", isUp = false },
		{ any = "^jams for (%d+)%% longer$", stat = "lasts", isUp = true },
		{ any = "^jams for (%d+)%% less time$", stat = "lasts", isUp = false },
		{ any = "^takes (%d+)%% longer to work again$", stat = "wait", isUp = true },
		{ any = "^works again (%d+)%% sooner$", stat = "wait", isUp = false },
		{ any = "^reloads (%d+)%% slower$", stat = "every", isUp = true },
		{ any = "^reloads (%d+)%% faster$", stat = "every", isUp = false },
		{ any = "^each hit is (%d+)%% weaker$", stat = "damage", isUp = false },
		{ any = "^repairs (%d+)%% more$", stat = "rate", isUp = true },
		{ any = "^repairs (%d+)%% less$", stat = "rate", isUp = false },
		{ any = "^for (%d+)%% more damage over time$", stat = "rate", isUp = true },
	}
	for _, share in shares do
		local found = string.match(text, share.any)
		if found then
			return { { stat = share.stat, times = factor(found, share.isUp) } }
		end
	end

	-- Sentences that give the new number, and the plain part's after "instead of".
	local is, was = string.match(text, "^[%a ]+ ([%d.]+) [%a ]+ instead of ([%d.]+)$")
	if is then
		local starts = {
			{ text = "fires every ", stat = "every" },
			{ text = "the burst reaches ", stat = if has("flak") then "flak" else "splash" },
			{ text = "lands after ", stat = "lob" },
			{ text = "turns onto a mech up to ", stat = "seek" },
			{ text = "locks in ", stat = "charge" },
			{ text = "reaches ", stat = "range" },
		}
		for _, start in starts do
			if string.sub(text, 1, #start.text) == start.text then
				-- A number with one decimal may be rounded.
				local within = if string.find(is, ".", 1, true) then 0.05 else 0
				return { { stat = start.stat, is = tonumber(is), was = tonumber(was), within = within } }
			end
		end
		return nil
	end
	is = string.match(text, "^punches every ([%d.]+) seconds$")
		or string.match(text, "^punches every ([%d.]+) seconds instead of every second$")
	if is then
		return { { stat = "every", is = tonumber(is), was = 1 } }
	end
	is, was = string.match(text, "^pushed around (%d+)%% less instead of (%d+)%%$")
	if is then
		-- Holding on twice as hard means the same push moves it half as far.
		return { { stat = "firm", is = 1 / factor(is, false), was = 1 / factor(was, false) } }
	end
	is, was = string.match(text, "^keeps (%d+)%% of its speed on a steep slope instead of (%d+)%%$")
	if is and was then
		return { { stat = "climb", is = tonumber(is) / 100, was = tonumber(was) / 100 } }
	end
	is = string.match(text, "^leaves (%d+)%% of a spin$")
	if is then
		return { { stat = "steady", is = tonumber(is) / 100 } }
	end
	is = string.match(text, "^guns behind it reach (%d+) degrees further$")
	if is then
		return { { stat = "reach", is = tonumber(is) } }
	end
	is = string.match(text, "^charges for ([%d.]+) seconds before each shot$")
	if is then
		return { { stat = "charge", is = tonumber(is) } }
	end

	local fixed: { [string]: { Claim } } = {
		["nothing"] = {},
		["nothing special"] = {},
		["shimmers only within half the distance"] = { { stat = "far", times = 0.5 } },
		["hovers twice as long"] = { { stat = "float", times = 2 } },
		["half the spread"] = { { stat = "spread", times = 0.5 } },
		["each shot deals 3 times the damage"] = { { stat = "damage", times = 3 } },
		["fires twice as often"] = { { stat = "every", times = 0.5 } },
		["fires at a third of the rate"] = { { stat = "every", times = 3 } },
		["leaves half of a spin"] = { { stat = "steady", is = 0.5 } },
		["it fires as often as a plain cannon"] = { { stat = "every", times = 1 } },
		["in one pulse a second"] = { { stat = "every", is = 1 } },
		["deals three times the collision damage of a plain tail"] = {
			{ stat = "impact", is = 3 * USUAL_IMPACT },
		},
		-- Halfway from the plain part's hold to a full one is half the drift.
		["drifts about half as much"] = { { stat = "hold", is = 1 - (1 - (plain.hold or 1)) / 2 } },
		["drifts about half as much while skating"] = {
			{ stat = "skateHold", is = 1 - (1 - (plain.skateHold or 1)) / 2 },
		},
		-- These explain the sentence before them.
		["where everyone sees it"] = {},
		["so it misses a squadmate who moves out of the aim"] = {},
		["for builds that want to spin a little"] = {},
		["holds the mech steady the least"] = {},
		-- Part of Spin-up, which `tests/reload.luau` checks.
		["starts 20% slower"] = {},
	}
	return fixed[text]
end

-- Cuts a cell of the table into its sentences, in lower case. The passive comes last and is cut off before this.
local function sentences(cell: string): { string }
	local found: { string } = {}
	for piece in string.gmatch((string.gsub(string.lower(cell), "[,.] ", "\n")), "[^\n]+") do
		table.insert(found, (string.gsub(piece, "%.$", "")))
	end
	return found
end

local function numbersIn(text: string): string
	local found: { string } = {}
	for number in string.gmatch(text, "%d+") do
		table.insert(found, number)
	end
	table.sort(found)
	return table.concat(found, " ")
end

local idOf: { [string]: string } = {}
for id, part in Parts.list do
	idOf[`{part.name} ({Grades.names[part.grade]})`] = id
end

local wrong: { string } = {}
local function check(isRight: boolean, message: string)
	if not isRight then
		table.insert(wrong, message)
	end
end

-- The numbers a part of `grade` should have if its row says `claims`.
local function expect(claims: { Claim }, junk: Stats, grade: number, isCloak: boolean): (Stats, Stats)
	local wanted: Stats, within: Stats = {}, {}
	for stat, value in junk do
		local grows = GROWS[stat]
		-- A higher grade hides a mech for longer, and isn't seen from further.
		if isCloak and (stat == "far" or stat == "lasts") then
			grows = stat == "lasts"
		end
		wanted[stat] = if grows then value * (1 + 0.05 * (grade - 1)) else value
	end
	local rate: number? = nil
	for _, claim in claims do
		local times, is = claim.times, claim.is
		if claim.stat == "rate" then
			rate = times
		elseif times then
			wanted[claim.stat] = (wanted[claim.stat] or error(`A plain part has no {claim.stat}`)) * times
		elseif is then
			wanted[claim.stat] = is
			within[claim.stat] = claim.within or 0
		end
	end
	if rate then
		-- Over time, so a slower pulse has to be that much stronger.
		wanted.damage = junk.damage * (1 + 0.05 * (grade - 1)) / junk.every * rate * wanted.every
	end
	return wanted, within
end

local seen = 0
for line in string.gmatch(fs.readFile("docs/DESIGN.md"), "[^\r\n]+") do
	local styleName, gains, pays, names =
		string.match(line, "^| [^|]+ | ([^|]+) | ([^|]+) | ([^|]+) | [^|]+ | ([^|]+%)) |$")
	if not (styleName and gains and pays and names) then
		continue
	end
	local passiveName, passiveText = string.match(gains, "%*%*([^*]+):%*%* (.+)$")
	local ownGains = string.gsub(string.gsub(gains, "%*%*.+$", ""), "%.? $", "")
	for full in string.gmatch(names .. ", ", "(.-%)), ") do
		local id = idOf[full]
		if not id then
			check(false, `There is no part called {full}`)
			continue
		end
		seen += 1
		local part, job = Parts.list[id], Parts.jobs[id]
		local style = Styles.of(job, part.grade)
		local junk = statsOf(Parts.list[`Junk{job}`])
		local title = `{full}, {job} {styleName}`

		local claims: { Claim } = {}
		for _, cell in { ownGains, pays } do
			for _, sentence in sentences(cell) do
				local said = read(sentence, junk)
				check(said ~= nil, `{title}: this test can't read "{sentence}"`)
				for _, claim in said or {} do
					table.insert(claims, claim)
					local was = claim.was
					if was then
						local plain = junk[claim.stat]
						check(
							plain ~= nil and math.abs(plain - was) < 1e-6,
							`{title}: the plain part has {plain} {claim.stat}, not {was}`
						)
					end
				end
			end
		end
		local wanted, within = expect(claims, junk, part.grade, job == "Cloak")
		local has = statsOf(part)
		for stat, value in wanted do
			local real = has[stat]
			-- Health, weight, speed, range and reach are whole numbers in the game.
			local isWhole = real ~= nil and real % 1 == 0
			local slack = (within[stat] or 0) + (if isWhole then 0.5 else 0) + 1e-6
			check(real ~= nil and math.abs(real - value) <= slack, `{title}: {stat} is {real}, should be {value}`)
		end
		for stat, value in has do
			check(wanted[stat] ~= nil, `{title}: {stat} is {value}, and its row doesn't mention it`)
		end

		-- The store and the builder tell players the same thing as the roster.
		if style.gains then
			check(style.gains == ownGains, `{title}: players read "{style.gains}", not "{ownGains}"`)
		elseif Styles.list[job] and style ~= Styles.list[job].styles[1] then
			check(ownGains == "", `{title}: players don't read "{ownGains}"`)
		end
		check((style.pays or "Nothing") == pays, `{title}: players read "{style.pays}", not "{pays}"`)
		local passive = Passives.of(id)
		check((passive and passive.name) == passiveName, `{title}: the passive should be {passiveName}`)
		if passive and passiveText then
			check(
				numbersIn(passive.text) == numbersIn(passiveText),
				`{title}: players read "{passive.text}", not "{passiveText}"`
			)
		end
	end
end
local total = 0
-- The roster has the first design of each part. The others have the same stats, which tests/designs.luau checks,
-- and tests/chassis.luau checks the other kinds of body block.
for id in Parts.list do
	total += if Parts.first[id] == id and (Parts.shape[id] or id) == id then 1 else 0
end
check(seen == total, `The roster has {seen} of {total} parts`)
assert(#wrong == 0, `{#wrong} parts don't do what the design doc says:\n{table.concat(wrong, "\n")}`)
print(`ok: all {seen} parts gain and pay what their row in the design doc says, and nothing else`)

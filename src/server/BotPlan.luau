--!strict
-- How many bots join a match, and what they are called. No Roblox objects, so Lune can test it.
local BotPlan = {}

-- The largest share of a match's squads that can be bots, while the lowest level among its players is under `below`.
-- Starting values from docs/DESIGN.md. From the last level on there are none.
local SHARES = {
	{ below = 5, share = 3 / 4 },
	{ below = 10, share = 1 / 2 },
	{ below = 15, share = 1 / 4 },
}
-- Roblox doesn't allow spaces in usernames, so these can never be a real account's.
local FIRST = {
	"Rusty",
	"Greasy",
	"Loud",
	"Lucky",
	"Mad",
	"Quiet",
	"Crooked",
	"Salty",
	"Grumpy",
	"Dusty",
	"Wired",
	"Sleepy",
	"Bent",
	"Hungry",
	"Scrappy",
	"Stubborn",
}
local LAST = {
	"Otter",
	"Kettle",
	"Magpie",
	"Wrench",
	"Badger",
	"Piston",
	"Goose",
	"Toaster",
	"Gasket",
	"Ferret",
	"Bucket",
	"Walrus",
	"Sprocket",
	"Pigeon",
	"Anvil",
	"Moose",
}

-- How many bot squads join `ready` human ones. `everyone` is how many human squads are on the server, so there is always
-- an airlock left for each of them.
function BotPlan.count(ready: number, everyone: number, lowestLevel: number, airlocks: number): number
	for _, step in SHARES do
		if lowestLevel < step.below then
			local wanted = math.floor(ready * step.share / (1 - step.share) + 1e-6)
			return math.clamp(airlocks - math.max(everyone, ready), 0, wanted)
		end
	end
	return 0
end

-- A name that isn't in `taken` yet. `roll` goes from 0 up to but not including 1.
function BotPlan.name(taken: { [string]: boolean }, roll: number): string
	local total = #FIRST * #LAST
	local start = math.floor(roll * total)
	local name = ""
	for step = 0, total - 1 do
		local at = (start + step) % total
		name = `{FIRST[at // #LAST + 1]} {LAST[at % #LAST + 1]}`
		if not taken[name] then
			break
		end
	end
	return name
end

return BotPlan

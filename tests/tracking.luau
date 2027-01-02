--!strict
-- The tracking plan stays inside Roblox's limits, matches the design doc's "Tracking" section, and every name the code
-- sends is in it. Roblox drops events it doesn't expect without telling anyone, so a wrong name has to fail here.
local fs = require("@lune/fs")

local DesignDoc = require("../.lune/designDoc")
local TrackingPlan = require("../src/shared/TrackingPlan")

local wrong: { string } = {}
local function check(isFine: boolean, problem: string)
	if not isFine then
		table.insert(wrong, problem)
	end
end

-- Roblox's limits for one experience.
local funnels = 0
local onceOnly: { string } = {}
for name, funnel in TrackingPlan.funnels do
	funnels += 1
	check(TrackingPlan.isSafeName(name), `The funnel name "{name}" can't go to Roblox`)
	check(#funnel.steps >= 2 and #funnel.steps <= 100, `The funnel {name} has {#funnel.steps} steps`)
	local seen: { [string]: boolean } = {}
	for _, step in funnel.steps do
		check(not seen[step], `{name} has the step "{step}" twice`)
		check(TrackingPlan.isSafeName(step), `The step "{step}" can't go to Roblox`)
		seen[step] = true
	end
	if not funnel.recurring then
		table.insert(onceOnly, name)
	end
end
check(funnels <= 10, `Roblox allows 10 funnels, and the plan has {funnels}`)
-- Roblox has one funnel that counts each player once, and the rest need a session.
check(#onceOnly == 1 and onceOnly[1] == TrackingPlan.ONBOARDING, "Only the onboarding funnel may count players once")
local events = 0
for name in TrackingPlan.events do
	events += 1
	check(TrackingPlan.isSafeName(name), `The event name "{name}" can't go to Roblox`)
end
check(events <= 100, `Roblox allows 100 custom events, and the plan has {events}`)
-- Roblox takes 8,000 different combinations of the three fields and calls the rest "Other": here five level groups,
-- three places and the details, which is 533 details for all events together.
local details = 0
for name, most in TrackingPlan.mostDetails do
	check(
		TrackingPlan.events[name] ~= nil or TrackingPlan.funnels[name] ~= nil,
		`The plan counts details of {name}, which is no event or funnel`
	)
	details += most
end
check(details * 5 * 3 <= 8000, `{details} details make {details * 15} combinations, and Roblox takes 8,000`)
check(TrackingPlan.mostDetails.ScreenOpened >= #TrackingPlan.screens, "There are more screens than the plan counts")
-- The shop's details: every kind and grade a part can be, every crate, "Look", and the products with no page.
local labels: { [string]: boolean } = { Look = true }
local Parts = require("../src/shared/Parts")
for _, part in Parts.list do
	labels[`{part.kind} grade {part.grade}`] = true
end
local Crates = require("../src/shared/Crates")
for id in Crates.list do
	labels[id] = true
end
local Products = require("../src/shared/Products")
for _, product in Products.list do
	if product.kind ~= "Part" and product.kind ~= "Crate" and product.kind ~= "Look" then
		labels[product.kind] = true
	end
end
local armed, tiers = {} :: { [string]: boolean }, 0
for id, part in Parts.list do
	if part.kind == "Weapon" then
		local name = TrackingPlan.weaponTiers(Parts.jobs[id], part.grade)
		tiers += if armed[name] then 0 else 1
		armed[name] = true
	end
end
for _, event in { "MatchDamage", "WeaponOutlived" } do
	check(TrackingPlan.mostDetails[event] >= tiers, `There are {tiers} weapons by tier, more than {event} counts`)
end
local items = 0
for _ in labels do
	items += 1
end
check(TrackingPlan.mostDetails.ShopItem >= items, `There are {items} kinds of item, more than the plan counts`)
check(TrackingPlan.mostDetails.Shop >= 6, "The shop has six tabs")
check(TrackingPlan.mostDetails.ShopEnd >= 6 * #TrackingPlan.shopStages, "A visit can end at any stage on any tab")
check(TrackingPlan.mostDetails.ShopFrom >= #TrackingPlan.shopSources, "There are more ways in than the plan counts")
-- The last place is a screen, or one of the six places on the map and Loading. Each has three lengths.
check(TrackingPlan.mostDetails.LeftFrom >= (#TrackingPlan.screens + 6) * 3, "There are more places to leave from")
check(#TrackingPlan.currencies <= 5, "Roblox allows 5 currencies")
check(#TrackingPlan.transactionTypes <= 20, "Roblox allows 20 kinds of transaction")
for _, screen in TrackingPlan.screens do
	check(TrackingPlan.isSafeName(screen), `The screen "{screen}" can't go to Roblox`)
end

check(TrackingPlan.stepOf("Match", "Launched") == 2, "Launched is the second step of a match")
check(TrackingPlan.stepOf("Match", "Paid") == nil, "A step from another funnel has no number")
check(TrackingPlan.stepOf("Nothing", "Joined") == nil, "A funnel that doesn't exist has no steps")
check(not TrackingPlan.isSafeName("a,b") and not TrackingPlan.isSafeName("__x"), "Roblox refuses commas and __")

-- The level groups the design doc names: 1-4, 5-9, 10-14, 15-24, 25+.
for level, band in
	{
		[1] = "Level 1-4",
		[4] = "Level 1-4",
		[5] = "Level 5-9",
		[14] = "Level 10-14",
		[15] = "Level 15-24",
		[25] = "Level 25+",
		[80] = "Level 25+",
	}
do
	check(TrackingPlan.levelBand(level) == band, `Level {level} should be in {band}`)
end

-- The tier groups the design doc names: 1 to 4, 5 to 8 and 9 to 12.
for tier, group in { [1] = "1-4", [4] = "1-4", [5] = "5-8", [8] = "5-8", [9] = "9-12", [12] = "9-12" } do
	check(TrackingPlan.weaponTiers("Cannon", tier) == `Cannon tier {group}`, `Tier {tier} should be in {group}`)
end

-- Roblox's bounce rate has two groups, up to 60 seconds and 61 to 180. It counts an hour a day at most.
for seconds, group in
	{
		[5] = "0-60 s",
		[60] = "0-60 s",
		[61] = "61-180 s",
		[180] = "61-180 s",
		[181] = "3-10 min",
		[1200] = "10-30 min",
		[3600] = "30-60 min",
		[3601] = "Over 60 min",
	}
do
	check(TrackingPlan.stay(seconds) == group, `{seconds} seconds should be in {group}`)
end
for seconds, group in { [60] = "0-60 s", [61] = "61-180 s", [180] = "61-180 s", [181] = "Stayed" } do
	check(TrackingPlan.bounce(seconds) == group, `{seconds} seconds should be {group}`)
end
-- What the builder tells a player about a build, in words the chart can count.
for problem, kind in
	{
		["Colossus Cannon: uses 3, you own 1"] = "Missing parts",
		["2 parts aren't held by anything"] = "Loose parts",
		["A mech needs a weapon"] = "No weapon",
		["A mech needs a movement part"] = "No movement part",
		["No movement part reaches the ground"] = "No contact with the ground",
		["Too big: the width is 130 of 120 studs"] = "Too big",
		["You don't have the color Gold yet"] = "Locked color or finish",
		["Part 3 doesn't exist"] = "Something else",
	}
do
	check(TrackingPlan.buildProblem(problem) == kind, `"{problem}" should count as {kind}`)
end
-- Every button of the card after a mech is destroyed counts, or "stayed in the hangar" looks like "ignored the card".
local remote = fs.readFile("src/server/Remotes/Downtime.luau")
for choice in string.gmatch(fs.readFile("src/client/AfterDeath.luau"), '{ name = "(%w+)", detail') do
	check(string.find(remote, `Funnels.afterDeath(player, "{choice}")`, 1, true) ~= nil, `Nothing counts {choice}`)
end
-- The starter pack is on Extras and the shop opens on Featured, so those count as the shop too.
for _, name in { "Shop", "Crates", "Black Market", "Featured", "Extras", "Season" } do
	check(TrackingPlan.isShopScreen(name), `{name} sells something`)
	check(table.find(TrackingPlan.screens, name) ~= nil, `{name} isn't a tracked screen`)
end
check(not TrackingPlan.isShopScreen("Inventory"), "The inventory sells nothing for Robux")

-- The design doc's funnel table. Its funnels and their steps, in order, are the plan's.
local doc = string.gsub(DesignDoc.read(), "\r", "")
local section = string.match(doc, "\n## Tracking\n(.-)\n## ") or ""
check(section ~= "", "The design doc has no Tracking section")
local inDoc = 0
for name, counts, steps in string.gmatch(section, "\n| (%w+) | ([^|]-) | ([^|\n]-) |") do
	if
		name == "Funnel"
		or name == "Currency"
		or TrackingPlan.currencies[1] == name
		or table.find(TrackingPlan.currencies, name)
	then
		continue
	end
	inDoc += 1
	local funnel = TrackingPlan.funnels[name]
	check(funnel ~= nil, `The design doc tracks the funnel {name}, which the plan lacks`)
	if funnel then
		check(table.concat(funnel.steps, ", ") == steps, `The steps of {name} differ from the design doc`)
		check((string.find(counts, "^once") ~= nil) == not funnel.recurring, `{name} counts differently in the doc`)
	end
end
check(inDoc == funnels, `The design doc lists {inDoc} funnels, and the plan has {funnels}`)

-- Every name in the code is in the plan.
local function sources(folder: string, found: { string })
	for _, name in fs.readDir(folder) do
		local path = `{folder}/{name}`
		if fs.isDir(path) then
			sources(path, found)
		elseif string.match(name, "%.luau$") then
			table.insert(found, path)
		end
	end
end
local files: { string } = {}
sources("src", files)
local stepsSent, eventsSent, screensSent = 0, 0, 0
for _, path in files do
	local code = fs.readFile(path)
	for funnel, step in string.gmatch(code, 'Tracking%.step%(%s*[%w_]+,%s*([^,]+),%s*"([^"]+)"') do
		local name = if funnel == "TrackingPlan.ONBOARDING" or funnel == "ONBOARDING"
			then "Onboarding"
			else string.match(funnel, '^"(.*)"$')
		check(name ~= nil and TrackingPlan.stepOf(name, step) ~= nil, `{path} sends "{step}" for {funnel}`)
		stepsSent += 1
	end
	for step in string.gmatch(code, 'onboarding%(player, "([^"]+)"%)') do
		check(TrackingPlan.stepOf("Onboarding", step) ~= nil, `{path} sends the onboarding step "{step}"`)
		stepsSent += 1
	end
	for _, step in string.gmatch(code, '\n%s+(%w+) = "([^"]+)",') do
		if path == "src/server/Funnels.luau" then
			check(
				TrackingPlan.stepOf("Onboarding", step) ~= nil,
				`The first fight maps to "{step}", which isn't a step`
			)
		end
	end
	for event in string.gmatch(code, 'Tracking%.event%(%s*[%w_]+,%s*"([^"]+)"') do
		check(TrackingPlan.events[event] ~= nil, `{path} sends the event "{event}"`)
		eventsSent += 1
	end
	for screen in string.gmatch(code, 'Track%.screen%("([^"]+)"%)') do
		check(table.find(TrackingPlan.screens, screen) ~= nil, `{path} reports the screen "{screen}"`)
		screensSent += 1
	end
	for source in string.gmatch(code, 'Track%.from%("([^"]+)"%)') do
		check(table.find(TrackingPlan.shopSources, source) ~= nil, `{path} says "{source}" opens the shop`)
	end
	-- Every hangar window reports its own name when it opens.
	for screen in string.gmatch(code, 'HangarMenu%.create%("([^"]+)"') do
		check(table.find(TrackingPlan.screens, screen) ~= nil, `The window "{screen}" in {path} isn't a tracked screen`)
		-- A window that handles its own button press reports itself only through menu.show, or by saying so. The Invite
		-- button went straight to Roblox's invite window, and a playtest found its visits missing.
		local ownPress = string.find(code, "toggle.Activated", 1, true) ~= nil
		local reports = string.find(code, "menu.show()", 1, true) ~= nil
			or string.find(code, `Track.screen("{screen}")`, 1, true) ~= nil
		check(not ownPress or reports, `Opening the window "{screen}" in {path} isn't reported`)
	end
end
check(
	stepsSent >= 20 and eventsSent >= 10 and screensSent >= 2,
	"The scan found too few calls, so it is reading the code wrong"
)

-- Every way into the shop says so, or its visits count as "Other".
local opened = ""
for _, path in files do
	opened ..= fs.readFile(path)
end
for _, source in TrackingPlan.shopSources do
	check(
		source == "Other" or string.find(opened, `Track.from("{source}")`, 1, true) ~= nil,
		`Nothing says "{source}" opened the shop`
	)
end

-- Every step of every funnel is sent somewhere.
local everything = ""
for _, path in files do
	everything ..= fs.readFile(path)
end
for name, funnel in TrackingPlan.funnels do
	for _, step in funnel.steps do
		check(string.find(everything, `"{step}"`, 1, true) ~= nil, `Nothing sends the step "{step}" of {name}`)
	end
end
for event in TrackingPlan.events do
	check(string.find(everything, `"{event}"`, 1, true) ~= nil, `Nothing sends the event {event}`)
end

assert(#wrong == 0, table.concat(wrong, "\n"))

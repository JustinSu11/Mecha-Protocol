--!strict
-- This game's funnels: turns what happens in the game into the steps of TrackingPlan and sends them through Tracking.
-- The design doc's "Tracking" section says what each step means.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local Brackets = require(ReplicatedStorage.Shared.Brackets)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local BuildSummary = require(ReplicatedStorage.Shared.BuildSummary)
local Contracts = require(ReplicatedStorage.Shared.Contracts)
local Crates = require(ReplicatedStorage.Shared.Crates)
local FirstFightSteps = require(ReplicatedStorage.Shared.FirstFight)
local Looks = require(ReplicatedStorage.Shared.Looks)
local MatchRewards = require(ReplicatedStorage.Shared.MatchRewards)
local Parts = require(ReplicatedStorage.Shared.Parts)
local TrackingPlan = require(ReplicatedStorage.Shared.TrackingPlan)
local PlayerData = require(script.Parent.PlayerData)
local Squads = require(script.Parent.Squads)
local Tracking = require(script.Parent.Tracking)

local Funnels = {}

local ONBOARDING = TrackingPlan.ONBOARDING

-- What each step of the first fight means once the player is in it. A step is reached when the guide moves on to it.
local FIRST_FIGHT: { [FirstFightSteps.Stage]: string } = {
	Aim = "Reached practice arena",
	Break = "Hit the target",
	Crate = "Destroyed the target",
	Airlock = "Opened the Rustbox",
}

local joinedAt: { [Player]: number } = {}
-- The match each player is in or getting ready for, as a funnel session.
local round = Tracking.newSession()
-- A shop visit lasts from opening the shop until closing it. It has a funnel session for each tab opened and for each
-- kind of item looked at, how far it got as a place in TrackingPlan.shopStages, and the tab where it got there.
type Visit = {
	tab: string,
	tabs: { [string]: string },
	items: { [string]: string },
	furthest: number,
	at: string,
}
-- A Robux purchase window: its own session, and what in the shop it was opened from, if it was.
type Prompt = { session: string, visit: Visit?, tab: string, label: string? }

local shopVisit: { [Player]: Visit } = {}
-- What is about to open the shop.
local shopFrom: { [Player]: string } = {}
-- The builder visit each player is in.
local builderVisit: { [Player]: string } = {}
-- Builder visits whose build was saved, waiting to be taken into a match.
local savedIn: { [Player]: string } = {}
-- Each Robux product a player opened the purchase window for.
local prompts: { [Player]: { [number]: Prompt } } = {}
local inviteVisit: { [Player]: string } = {}
local matchesFinished: { [Player]: number } = {}
-- The onboarding steps each new player really did, so each one goes out once.
local didSteps: { [Player]: { [string]: boolean } } = {}
local launchedOnce: { [Player]: boolean } = {}
-- The day each player earned the last of the day's match rewards.
local ladderDone: { [Player]: string } = {}
-- When each player was first ready for the next match, and when they went up.
local readySince: { [Player]: number } = {}
local launchedAt: { [Player]: number } = {}
-- What a player already reported since the last break. Players can press these as often as they like, and too many
-- events make Roblox drop the ones that matter.
local saidThisRound: { [Player]: { [string]: boolean } } = {}

local function today(): string
	return `Day {os.time() // Contracts.DAY}`
end

local function oncePerRound(player: Player, name: string, detail: string)
	local said = saidThisRound[player] or {}
	saidThisRound[player] = said
	local key = `{name} {detail}`
	if not said[key] then
		said[key] = true
		Tracking.event(player, name, 1, detail)
	end
end

local function onboarding(player: Player, step: string)
	if not PlayerData.isNewcomer(player) then
		return
	end
	Tracking.step(player, ONBOARDING, step)
	-- Roblox counts the steps before this one as done too, so the funnel can't show who walked past the first fight.
	-- The event only has what they really did.
	local steps = didSteps[player] or {}
	didSteps[player] = steps
	if not steps[step] then
		steps[step] = true
		Tracking.event(player, "NewcomerStep", 1, step)
	end
end

local function sessionEnd(player: Player)
	local since = joinedAt[player]
	if not since then
		return
	end
	local seconds = math.floor(os.clock() - since)
	local who, place = "Unknown", "Loading"
	if PlayerData.hasLoaded(player) then
		who = if PlayerData.isNewcomer(player) then "New" else "Returning"
		place = Tracking.placeOf(player) or "Hangar"
	end
	Tracking.event(player, "SessionEnd", seconds, `{who} {TrackingPlan.stay(seconds)}`)
	-- Apart from the one above, because all of it together would be over 6,000 combinations of the 8,000 Roblox allows.
	Tracking.event(player, "LeftFrom", 1, `{place} {TrackingPlan.bounce(seconds)}`)
end

-- Call on every step of a new player's first fight, with whether they are in their mech, and with nothing once they
-- are done and in an airlock.
function Funnels.firstFight(player: Player, stage: FirstFightSteps.Stage?, inMech: boolean)
	if not stage then
		onboarding(player, "Ready in an airlock")
		return
	end
	if inMech then
		onboarding(player, "In mech")
	end
	local step = FIRST_FIGHT[stage]
	if step then
		onboarding(player, step)
	end
end

function Funnels.skippedFirstFight(player: Player, stage: FirstFightSteps.Stage)
	Tracking.event(player, "SkippedFirstFight", 1, stage)
end

-- Call when a break starts, so the next match is a new session.
function Funnels.newRound()
	round = Tracking.newSession()
	table.clear(readySince)
	table.clear(saidThisRound)
end

-- Call for every player whose squad is ready in an airlock. Safe to call on every tick. `waited` is for how many seconds
-- they have been, if they began on another server.
function Funnels.inAirlock(player: Player, waited: number?)
	readySince[player] = readySince[player] or os.clock() - (waited or 0)
	Tracking.step(player, "Match", "In an airlock", round)
	onboarding(player, "Ready in an airlock")
	Tracking.visit(player, "Airlock")
end

-- Call when the fighters go up to the arena, with the squad each one launched in. With `late`, only those just went up.
function Funnels.launched(squadOf: { [Player]: number }, late: { [Player]: number }?)
	local withFriend: { [Player]: boolean } = {}
	local now, players = os.clock(), 0
	for _ in squadOf do
		players += 1
	end
	for player, squad in late or squadOf do
		Tracking.step(player, "Match", "In an airlock", round)
		Tracking.step(player, "Match", "Launched", round)
		Tracking.visit(player, "Match")
		Tracking.event(player, "MatchWait", math.floor(now - (readySince[player] or now)))
		Tracking.event(player, "MatchPlayers", players)
		launchedAt[player] = now
		if PlayerData.isNewcomer(player) and not launchedOnce[player] then
			launchedOnce[player] = true
			onboarding(player, "First match launched")
			local since = joinedAt[player]
			if since then
				Tracking.event(player, "SecondsToFirstMatch", math.floor(os.clock() - since))
			end
		end
		local visit = savedIn[player]
		if visit then
			Tracking.step(player, "Builder", "Took it into a match", visit)
			savedIn[player] = nil
		end
		-- The friend they came for went up with them.
		local host = Squads.cameFor(player)
		local hostVisit = host and inviteVisit[host]
		-- In Solo every squad is one pilot, so there it is enough that both are in the match.
		if host and squadOf[host] and (Squads.size() == 1 or squadOf[host] == squad) then
			if hostVisit then
				Tracking.step(host, "Social", "Played a match together", hostVisit)
			end
			withFriend[player], withFriend[host] = true, true
		end
	end
	for player in withFriend do
		Tracking.event(player, "PlayedWithFriend")
	end
end

-- Call once it is clear whether the player's squad won. `build` is what they launched with.
function Funnels.result(player: Player, won: boolean, build: BuildRules.Build?)
	local movement = build and BuildSummary.main(build, "Movement")
	Tracking.event(player, "MatchResult", 1, `{if won then "Won" else "Lost"} {movement or "Unknown"}`)
end

-- Call when a match is over for a player: their mech is destroyed, or the match ended. `match` is what they did, if
-- they fought at all, `build` what they launched with, and `outlived` the percent of the other mechs that fell first.
function Funnels.finished(
	player: Player,
	match: Achievements.Match?,
	scrap: number,
	build: BuildRules.Build?,
	outlived: number?
)
	Tracking.step(player, "Match", "Finished", round)
	matchesFinished[player] = (matchesFinished[player] or 0) + 1
	if matchesFinished[player] == 1 then
		onboarding(player, "First match finished")
	end
	Tracking.event(player, "MatchScrap", scrap)
	local bracket = match and Brackets.of(match.power)
	local since = launchedAt[player]
	if since then
		launchedAt[player] = nil
		Tracking.event(player, "SecondsInMatch", math.floor(os.clock() - since), bracket)
	end
	if not match then
		return
	end
	local weapon = build and BuildSummary.main(build, "Weapon")
	local tier = build and weapon and BuildSummary.mainGrade(build, weapon)
	local armed = if weapon and tier then TrackingPlan.weaponTiers(weapon, tier) else nil
	Tracking.event(player, "MatchDamage", math.floor(match.damage), armed)
	if outlived then
		Tracking.event(player, "WeaponOutlived", outlived, armed)
		Tracking.event(player, "PowerOutlived", outlived, bracket)
	end
	Tracking.event(player, "MatchKills", #match.kills)
	if match.damage > 0 then
		Tracking.step(player, "Match", "Dealt damage", round)
		if #match.kills > 0 then
			Tracking.step(player, "Match", "Destroyed a mech", round)
		end
	end
	local save = PlayerData.get(player)
	if not save then
		return
	end
	local day = os.time() // Contracts.DAY
	local played = MatchRewards.played(save.daily, day)
	if played > 0 then
		Tracking.step(player, "Daily", "First match today", today())
	end
	local done = 0
	local list = Contracts.on(day)
	for _, item in list do
		if Contracts.progress(save.daily, day, item) >= item.goal then
			done += 1
		end
	end
	if done > 0 then
		Tracking.step(player, "Daily", "First contract done", today())
	end
	if done == #list then
		Tracking.step(player, "Daily", "All contracts done", today())
	end
	if played > 0 and MatchRewards.isRowDone(played) and ladderDone[player] ~= today() then
		ladderDone[player] = today()
		Tracking.event(player, "MatchRewardsDone")
	end
end

-- Call when a player leaves the game during a match.
function Funnels.leftMatch(player: Player, phase: string)
	Tracking.event(player, "LeftMidMatch", 1, phase)
end

-- What an item is counted as: its kind and grade, never the part itself, because there are too many. Nothing if the game
-- has no such part, crate or look.
local function labelOf(id: string): string?
	local part = Parts.list[id]
	if part then
		return `{part.kind} grade {part.grade}`
	elseif Crates.list[id] then
		return id
	end
	for _, look in Looks.list do
		if look.id == id then
			return "Look"
		end
	end
	return nil
end

-- The same for a Robux product. The kinds without a page of their own count as their kind.
local function labelOfProduct(kind: string, id: string): string
	return if kind == "Part" or kind == "Crate" or kind == "Look" then labelOf(id) or kind else kind
end

local function reach(visit: Visit, stage: string, tab: string)
	local rank = table.find(TrackingPlan.shopStages, stage) or 1
	if rank >= visit.furthest then
		visit.furthest, visit.at = rank, tab
	end
end

-- The player looks at one kind of item on the open tab. Returns that kind's session.
local function look(player: Player, visit: Visit, label: string): string
	Tracking.step(player, "Shop", "Looked at an item", visit.tabs[visit.tab], visit.tab)
	local session = visit.items[label] or Tracking.newSession()
	visit.items[label] = session
	Tracking.step(player, "ShopItem", "Looked at it", session, label)
	reach(visit, "Looked", visit.tab)
	return session
end

-- The player pressed BUY. A card without a page is looked at and pressed in one go.
local function press(player: Player, visit: Visit, label: string): string
	local session = look(player, visit, label)
	Tracking.step(player, "Shop", "Asked to buy", visit.tabs[visit.tab], visit.tab)
	Tracking.step(player, "ShopItem", "Pressed buy", session, label)
	return session
end

local function bought(player: Player, visit: Visit, tab: string, label: string, session: string)
	Tracking.step(player, "Shop", "Bought", visit.tabs[tab], tab)
	Tracking.step(player, "ShopItem", "Bought it", session, label)
	reach(visit, "Bought", tab)
end

-- Call when a client says the player opened one of the screens in TrackingPlan.screens. With `quiet`, the player has
-- opened so many that only the shop's visit follows along.
function Funnels.screen(player: Player, name: string, quiet: boolean?)
	if not quiet then
		Tracking.event(player, "ScreenOpened", 1, name)
		Tracking.visit(player, name)
	end
	if TrackingPlan.isShopScreen(name) then
		local visit = shopVisit[player]
		if not visit then
			visit = { tab = name, tabs = {}, items = {}, furthest = 1, at = name }
			shopVisit[player] = visit
			Tracking.event(player, "ShopFrom", 1, shopFrom[player] or "Other")
		end
		shopFrom[player] = nil
		visit.tab = name
		-- Going back to a tab in the same visit is the same run through the funnel.
		local session = visit.tabs[name] or Tracking.newSession()
		visit.tabs[name] = session
		Tracking.step(player, "Shop", "Opened the shop", session, name)
		reach(visit, "Tab only", name)
	elseif name == "Builder" then
		local visit = Tracking.newSession()
		builderVisit[player] = visit
		Tracking.step(player, "Builder", "Opened the builder", visit)
	elseif name == "Invite" then
		local visit = Tracking.newSession()
		inviteVisit[player] = visit
		Tracking.step(player, "Social", "Opened invite", visit)
	end
end

-- Call with what is about to open the shop, from TrackingPlan.shopSources.
function Funnels.shopOpener(player: Player, source: string)
	shopFrom[player] = source
end

-- Call when a client says the player opened the page of a part, crate or look in the shop.
function Funnels.item(player: Player, id: string)
	local visit, label = shopVisit[player], labelOf(id)
	if visit and label then
		look(player, visit, label)
	end
end

-- Call when the player asked to buy a part or crate with Scrap, with whether it worked and what it costs.
function Funnels.shopping(player: Player, id: string, worked: boolean, price: number?)
	local visit, label = shopVisit[player], labelOf(id)
	if not visit or not label then
		return
	end
	local session = press(player, visit, label)
	if worked then
		bought(player, visit, visit.tab, label, session)
		return
	end
	local save = PlayerData.get(player)
	local isShort = price ~= nil and save ~= nil and save.scrap < price
	reach(visit, if isShort then "Too little Scrap" else "Refused", visit.tab)
end

-- Call when a client says the player pressed a buy button that is grey for lack of Scrap.
function Funnels.short(player: Player, id: string)
	local visit, label = shopVisit[player], labelOf(id)
	if visit and label then
		press(player, visit, label)
		reach(visit, "Too little Scrap", visit.tab)
	end
end

-- Call when the server won't open Roblox's purchase window for a product.
function Funnels.refused(player: Player, kind: string, id: string)
	local visit = shopVisit[player]
	if visit then
		press(player, visit, labelOfProduct(kind, id))
		reach(visit, "Refused", visit.tab)
	end
end

-- Call when Roblox's purchase window opens for a product. `id` is what the product gives.
function Funnels.prompted(player: Player, product: number, kind: string, id: string)
	local session = Tracking.newSession()
	local prompt: Prompt = { session = session, tab = "" }
	local visit = shopVisit[player]
	if visit then
		local label = labelOfProduct(kind, id)
		press(player, visit, label)
		reach(visit, "Pressed buy", visit.tab)
		prompt.visit, prompt.tab, prompt.label = visit, visit.tab, label
	end
	local open = prompts[player] or {}
	prompts[player] = open
	open[product] = prompt
	Tracking.step(player, "RobuxPurchase", "Purchase window opened", session, kind)
end

-- Call when Roblox's purchase window closed without a purchase. It only counts: nothing may ever be granted from this.
function Funnels.closedWindow(player: Player, product: number)
	local open = prompts[player]
	local prompt = open and open[product]
	if prompt and prompt.visit then
		reach(prompt.visit, "Window closed", prompt.tab)
		-- Whatever is paid for this product later wasn't bought from this visit.
		prompt.visit = nil
	end
end

-- Call when a player paid Robux for a product. Only a window this server opened counts for the shop: a purchase can
-- arrive on another server, or long after.
function Funnels.paid(player: Player, product: number, kind: string, robux: number?)
	local open = prompts[player]
	local prompt = open and open[product]
	if open and prompt then
		open[product] = nil
		Tracking.step(player, "RobuxPurchase", "Paid", prompt.session)
		local visit, label = prompt.visit, prompt.label
		if visit and label then
			bought(player, visit, prompt.tab, label, visit.items[label])
		end
	end
	if robux then
		Tracking.event(player, "RobuxSpent", robux, kind)
	end
end

-- Call when the player closed the shop, and when they leave the game.
function Funnels.closedShop(player: Player)
	local visit = shopVisit[player]
	shopFrom[player] = nil
	if visit then
		shopVisit[player] = nil
		Tracking.event(player, "ShopEnd", 1, `{visit.at}: {TrackingPlan.shopStages[visit.furthest]}`)
	end
end

function Funnels.giftSent(player: Player, kind: string)
	Tracking.event(player, "GiftSent", 1, kind)
end

-- Call when the player picked what to do while the match goes on without them.
function Funnels.afterDeath(player: Player, what: "Watch" | "Practice" | "Hangar")
	oncePerRound(player, "AfterDeath", what)
end

function Funnels.clan(player: Player, step: "Founded" | "Invited" | "Joined" | "Left")
	oncePerRound(player, "ClanStep", step)
end

function Funnels.squad(player: Player, step: "Sign up" | "Invited" | "Teamed up")
	oncePerRound(player, "SquadStep", step)
end

-- Call with each way of playing a client reports, such as a gamepad. The caller sends each one once a visit.
function Funnels.input(player: Player, input: string)
	Tracking.event(player, "InputUsed", 1, input)
end

-- Call when the player tried to save a build that breaks a rule. Only the first problem counts.
function Funnels.refusedBuild(player: Player, problems: { string })
	oncePerRound(player, "BuildRefused", TrackingPlan.buildProblem(problems[1]))
end

-- Call when the player saved a build that works.
function Funnels.savedBuild(player: Player)
	local visit = builderVisit[player]
	if visit then
		Tracking.step(player, "Builder", "Saved a build", visit)
		savedIn[player] = visit
	end
end

-- Call when a mech goes somewhere the journey tracks, such as a practice arena.
function Funnels.went(player: Player, place: string)
	Tracking.visit(player, place)
end

function Funnels.start(place: string)
	PlayerData.setPlace(place)
	Tracking.start()
	local function join(player: Player)
		joinedAt[player] = os.clock()
		Tracking.visit(player, "Hangar")
		-- The squad is picked once Roblox says whether they are friends, which takes a moment.
		Squads.of(player)
		local host = Squads.cameFor(player)
		if host then
			Tracking.event(host, "FriendJoined", 1, if inviteVisit[host] then "Invite" else "Followed")
			local visit = inviteVisit[host]
			if visit then
				Tracking.step(host, "Social", "Friend joined", visit)
			end
		end
	end
	Players.PlayerAdded:Connect(join)
	for _, player in Players:GetPlayers() do
		task.spawn(join, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		Funnels.closedShop(player)
		sessionEnd(player)
		didSteps[player] = nil
		joinedAt[player], builderVisit[player], savedIn[player] = nil, nil, nil
		prompts[player], inviteVisit[player], matchesFinished[player] = nil, nil, nil
		launchedOnce[player], ladderDone[player] = nil, nil
		readySince[player], launchedAt[player], saidThisRound[player] = nil, nil, nil
	end)
end

return Funnels

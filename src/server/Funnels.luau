--!strict
-- This game's funnels: turns what happens in the game into the steps of TrackingPlan and sends them through Tracking.
-- The design doc's "Tracking" section says what each step means.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Achievements = require(ReplicatedStorage.Shared.Achievements)
local BuildRules = require(ReplicatedStorage.Shared.BuildRules)
local BuildSummary = require(ReplicatedStorage.Shared.BuildSummary)
local Contracts = require(ReplicatedStorage.Shared.Contracts)
local FirstFightSteps = require(ReplicatedStorage.Shared.FirstFight)
local MatchRewards = require(ReplicatedStorage.Shared.MatchRewards)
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
	Repair = "Destroyed the target",
	Crate = "Repaired",
	Airlock = "Opened the Rustbox",
}

local joinedAt: { [Player]: number } = {}
-- The match each player is in or getting ready for, as a funnel session.
local round = Tracking.newSession()
-- The shop window each player looked at last, and the builder visit they are in.
local shopVisit: { [Player]: string } = {}
local builderVisit: { [Player]: string } = {}
-- Builder visits whose build was saved, waiting to be taken into a match.
local savedIn: { [Player]: string } = {}
-- Each Robux product a player opened the purchase window for, with its session.
local prompts: { [Player]: { [number]: string } } = {}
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
-- they fought at all, and `build` what they launched with.
function Funnels.finished(player: Player, match: Achievements.Match?, scrap: number, build: BuildRules.Build?)
	Tracking.step(player, "Match", "Finished", round)
	matchesFinished[player] = (matchesFinished[player] or 0) + 1
	if matchesFinished[player] == 1 then
		onboarding(player, "First match finished")
	end
	Tracking.event(player, "MatchScrap", scrap)
	local since = launchedAt[player]
	if since then
		launchedAt[player] = nil
		Tracking.event(player, "SecondsInMatch", math.floor(os.clock() - since))
	end
	if not match then
		return
	end
	Tracking.event(player, "MatchDamage", math.floor(match.damage), build and BuildSummary.main(build, "Weapon"))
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

-- Call when a client says the player opened one of the screens in TrackingPlan.screens.
function Funnels.screen(player: Player, name: string)
	Tracking.event(player, "ScreenOpened", 1, name)
	Tracking.visit(player, name)
	if TrackingPlan.isShopScreen(name) then
		local visit = Tracking.newSession()
		shopVisit[player] = visit
		Tracking.step(player, "Shop", "Opened the shop", visit, name)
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

-- Call when the player asks to buy something in the shop, for Scrap or Robux, and again if it worked.
function Funnels.shopping(player: Player, bought: boolean)
	local visit = shopVisit[player]
	if visit then
		Tracking.step(player, "Shop", "Asked to buy", visit)
		if bought then
			Tracking.step(player, "Shop", "Bought", visit)
		end
	end
end

-- Call when Roblox's purchase window opens for a product.
function Funnels.prompted(player: Player, product: number, kind: string)
	local visit = Tracking.newSession()
	local open = prompts[player] or {}
	prompts[player] = open
	open[product] = visit
	Tracking.step(player, "RobuxPurchase", "Purchase window opened", visit, kind)
	Funnels.shopping(player, false)
end

-- Call when a player paid Robux for a product.
function Funnels.paid(player: Player, product: number, kind: string, robux: number?)
	local open = prompts[player]
	local visit = open and open[product]
	if open and visit then
		open[product] = nil
		Tracking.step(player, "RobuxPurchase", "Paid", visit)
	end
	Funnels.shopping(player, true)
	if robux then
		Tracking.event(player, "RobuxSpent", robux, kind)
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
		sessionEnd(player)
		didSteps[player] = nil
		joinedAt[player], shopVisit[player], builderVisit[player], savedIn[player] = nil, nil, nil, nil
		prompts[player], inviteVisit[player], matchesFinished[player] = nil, nil, nil
		launchedOnce[player], ladderDone[player] = nil, nil
		readySince[player], launchedAt[player], saidThisRound[player] = nil, nil, nil
	end)
end

return Funnels

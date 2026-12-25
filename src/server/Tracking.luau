--!strict
-- Sends funnel steps, economy, progression, journey and custom events to Roblox's analytics, checked against
-- TrackingPlan. Nothing here knows about this game, so another game can copy this file and write its own plan.
-- Roblox only takes these from the server in a published game. In Studio, set the Workspace attribute PrintTracking
-- to true to see each one in the output instead.
local AnalyticsService = game:GetService("AnalyticsService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Plan = require(ReplicatedStorage.Shared.TrackingPlan)
local TestGame = require(script.Parent.TestGame)

local Tracking = {}

export type Flow = "Source" | "Sink"

local isStudio = RunService:IsStudio()
-- The first two custom fields of each player, which every event carries. The third is the event's own detail.
local fieldsOf: { [Player]: { string } } = {}
-- Steps already sent, so a step that comes up again on every tick goes out once.
local sent: { [Player]: { [string]: boolean } } = {}
-- The last place each player's journey reached.
local lastNode: { [Player]: string } = {}
local journeyOf: { [Player]: string } = {}

local function fieldsFor(player: Player, detail: string?): { [string]: string }
	local values = fieldsOf[player] or {}
	local keys = Enum.AnalyticsCustomFieldKeys
	local fields: { [string]: string } = {}
	if values[1] then
		fields[keys.CustomField01.Name] = values[1]
	end
	if values[2] then
		fields[keys.CustomField02.Name] = values[2]
	end
	if detail then
		fields[keys.CustomField03.Name] = detail
	end
	return fields
end

-- Runs one call to Roblox. A failure is only a warning, because analytics must never break the game.
local function send(what: string, call: () -> ())
	if isStudio then
		if workspace:GetAttribute("PrintTracking") == true then
			print(`[Tracking] {what}`)
		end
		return
	end
	local ok, problem = pcall(call)
	if not ok then
		warn(`[Tracking] {what} failed: {problem}`)
	end
end

-- A wrong name is a bug, which tests/tracking.luau looks for. It never stops the game.
local function complain(problem: string)
	warn(`[Tracking] {problem}`)
end

-- Sets the two fields every event of this player carries, such as their level and the place they are in.
function Tracking.setFields(player: Player, first: string, second: string)
	fieldsOf[player] = { first, second }
end

-- A new ID for one run through a recurring funnel, such as one match or one visit to the shop.
function Tracking.newSession(): string
	return HttpService:GenerateGUID(false)
end

-- Reports that the player reached a step of a funnel. A recurring funnel needs the session it belongs to. A step only
-- goes out once for each session, so callers can report it every time they see it.
function Tracking.step(player: Player, funnel: string, step: string, session: string?, detail: string?)
	local found = Plan.funnels[funnel]
	local number = Plan.stepOf(funnel, step)
	if not found or not number then
		complain(`"{step}" isn't a step of the funnel "{funnel}"`)
		return
	end
	if found.recurring and not session then
		complain(`The funnel "{funnel}" needs a session`)
		return
	end
	local key = `{funnel}|{session or ""}|{number}`
	local done = sent[player]
	if not done then
		done = {}
		sent[player] = done
	end
	if done[key] then
		return
	end
	done[key] = true
	local fields = fieldsFor(player, detail)
	send(`{player.UserId} {funnel} {number} {step}`, function()
		if funnel == Plan.ONBOARDING then
			AnalyticsService:LogOnboardingFunnelStepEvent(player, number, step, fields)
		else
			AnalyticsService:LogFunnelStepEvent(player, funnel, session, number, step, fields)
		end
	end)
end

-- Reports Scrap, crates or anything else in the plan's currencies coming in or going out. `amount` is always above 0,
-- and `balance` is what the player holds afterwards.
function Tracking.economy(
	player: Player,
	flow: Flow,
	currency: string,
	amount: number,
	balance: number,
	transaction: string,
	item: string?
)
	if not table.find(Plan.currencies, currency) or not table.find(Plan.transactionTypes, transaction) then
		complain(`"{currency}" or "{transaction}" isn't in the tracking plan`)
		return
	end
	if amount <= 0 then
		return
	end
	local fields = fieldsFor(player, nil)
	send(`{player.UserId} {flow} {amount} {currency} ({transaction} {item or ""}), now {balance}`, function()
		AnalyticsService:LogEconomyEvent(
			player,
			if flow == "Source" then Enum.AnalyticsEconomyFlowType.Source else Enum.AnalyticsEconomyFlowType.Sink,
			currency,
			amount,
			math.max(balance, 0),
			transaction,
			item,
			fields
		)
	end)
end

-- Reports that the player finished a level of a progression path, such as their account level.
function Tracking.level(player: Player, path: string, level: number)
	local fields = fieldsFor(player, nil)
	send(`{player.UserId} {path} {level}`, function()
		AnalyticsService:LogProgressionCompleteEvent(player, path, level, `{path} {level}`, fields)
	end)
end

-- Reports a custom event from the plan, with a value or as a count, and a detail to split it by.
function Tracking.event(player: Player, name: string, value: number?, detail: string?)
	if not Plan.events[name] then
		complain(`The event "{name}" isn't in the tracking plan`)
		return
	end
	TestGame.event(player, name, value, detail)
	local fields = fieldsFor(player, detail)
	send(`{player.UserId} {name} {value or 1} {detail or ""}`, function()
		AnalyticsService:LogCustomEvent(player, name, value or 1, fields)
	end)
end

-- Reports where the player went next, such as a screen or a part of the map. Staying in the same place sends nothing.
function Tracking.visit(player: Player, node: string)
	if lastNode[player] == node or not Plan.isSafeName(node) then
		return
	end
	lastNode[player] = node
	local journey = journeyOf[player]
	if not journey then
		journey = Tracking.newSession()
		journeyOf[player] = journey
	end
	local fields = fieldsFor(player, nil)
	send(`{player.UserId} went to {node}`, function()
		AnalyticsService:LogJourneyEvent(player, Plan.JOURNEY, node, journey, fields)
	end)
end

-- The last place the player's journey reached, also while they are leaving.
function Tracking.placeOf(player: Player): string?
	return lastNode[player]
end

function Tracking.start()
	Players.PlayerRemoving:Connect(function(player)
		-- Other scripts send their last events while the player leaves, so this waits until they are done.
		task.defer(function()
			Tracking.visit(player, "Left the game")
			fieldsOf[player], sent[player], lastNode[player], journeyOf[player] = nil, nil, nil, nil
		end)
	end)
end

return Tracking

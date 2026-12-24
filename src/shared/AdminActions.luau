--!strict
-- What the admin panel can ask the server to do, and the rules for reading such a request from a client.
-- The server also checks that the sender is an admin. This module only checks the shape and the ranges.
local Crates = require("./Crates")
local Parts = require("./Parts")

local AdminActions = {}

export type GiveKind = "Part" | "Crate" | "Scrap" | "XP"
export type MatchStep = "start" | "skip" | "end"
export type MoveStep = "out" | "back" | "arena"
export type Request =
	{ action: "give", target: number, kind: GiveKind, id: string, count: number }
	| { action: "heal", target: number }
	| { action: "goto", target: number }
	| { action: "bring", target: number }
	| { action: "wipe", target: number }
	| { action: "unban", target: number }
	| { action: "god", target: number, on: boolean }
	| { action: "freeze", target: number, on: boolean }
	| { action: "kick", target: number, reason: string }
	| { action: "ban", target: number | string, days: number, reason: string }
	| { action: "announce", text: string, everywhere: boolean }
	| { action: "match", step: MatchStep }
	| { action: "move", step: MoveStep }
	| { action: "bots", squads: number }
	| { action: "hide", on: boolean }
	| { action: "refill" }
	| { action: "newPlayer" }
	| { action: "shutdown" }
	| { action: "bans" }
	| { action: "players" }

-- The most of each kind one press can give.
local most: { [string]: number } = { Part = 100, Crate = 100, Scrap = 10000000, XP = 1000000 }
AdminActions.MOST = most
-- How long a ban lasts, in days. -1 is forever.
AdminActions.BAN_DAYS = { 1, 7, -1 }
AdminActions.MOST_BOT_SQUADS = 8
AdminActions.LONGEST_TEXT = 200

local function isWhole(value: unknown, low: number, high: number): boolean
	return type(value) == "number" and value == math.floor(value) and value >= low and value <= high
end

-- User IDs are whole and positive. Studio test players have negative ones, so those count too, but never 0.
local function isUser(value: unknown): boolean
	return type(value) == "number" and value == math.floor(value) and value ~= 0 and math.abs(value) < 2 ^ 53
end

local function readText(value: unknown): string?
	if type(value) ~= "string" then
		return nil
	end
	local text = string.gsub(value, "^%s+", "")
	text = string.gsub(text, "%s+$", "")
	if #text == 0 or utf8.len(text) == nil or #text > AdminActions.LONGEST_TEXT then
		return nil
	end
	return text
end

-- Returns the request, or nothing if it isn't one the panel can send.
function AdminActions.read(raw: unknown): Request?
	if type(raw) ~= "table" then
		return nil
	end
	local data = raw :: { [string]: unknown }
	local action, target = data.action, data.target
	if action == "give" then
		local kind, id, count = data.kind, data.id, data.count
		local limit = if type(kind) == "string" then most[kind] else nil
		if not isUser(target) or not limit or not isWhole(count, 1, limit) then
			return nil
		end
		local name = if type(id) == "string" then id else ""
		if kind == "Part" and not Parts.list[name] or kind == "Crate" and not Crates.list[name] then
			return nil
		end
		return {
			action = "give",
			target = target :: number,
			kind = kind :: GiveKind,
			id = name,
			count = count :: number,
		}
	elseif action == "heal" then
		return if isUser(target) then { action = "heal", target = target :: number } else nil
	elseif action == "goto" then
		return if isUser(target) then { action = "goto", target = target :: number } else nil
	elseif action == "bring" then
		return if isUser(target) then { action = "bring", target = target :: number } else nil
	elseif action == "wipe" then
		return if isUser(target) then { action = "wipe", target = target :: number } else nil
	elseif action == "unban" then
		return if isUser(target) then { action = "unban", target = target :: number } else nil
	elseif action == "god" then
		local on = data.on
		return if isUser(target) and type(on) == "boolean"
			then { action = "god", target = target :: number, on = on }
			else nil
	elseif action == "freeze" then
		local on = data.on
		return if isUser(target) and type(on) == "boolean"
			then { action = "freeze", target = target :: number, on = on }
			else nil
	elseif action == "kick" then
		local reason = readText(data.reason)
		return if isUser(target) and reason
			then { action = "kick", target = target :: number, reason = reason }
			else nil
	elseif action == "ban" then
		-- Someone who isn't in the server is banned by their Roblox username.
		local reason = readText(data.reason)
		local name = if type(target) == "string"
				and string.match(target, "^[%w_]+$")
				and #target >= 3
				and #target <= 20
			then target
			else nil
		local who: (number | string)? = if isUser(target) then target :: number else name
		if not who or not reason or not table.find(AdminActions.BAN_DAYS, data.days :: number) then
			return nil
		end
		return { action = "ban", target = who, days = data.days :: number, reason = reason }
	elseif action == "announce" then
		local text = readText(data.text)
		if not text or type(data.everywhere) ~= "boolean" then
			return nil
		end
		return { action = "announce", text = text, everywhere = data.everywhere :: boolean }
	elseif action == "match" then
		local step = data.step
		if step == "start" or step == "skip" or step == "end" then
			return { action = "match", step = step }
		end
		return nil
	elseif action == "move" then
		local step = data.step
		if step == "out" or step == "back" or step == "arena" then
			return { action = "move", step = step }
		end
		return nil
	elseif action == "bots" then
		local squads = data.squads
		return if isWhole(squads, 0, AdminActions.MOST_BOT_SQUADS)
			then { action = "bots", squads = squads :: number }
			else nil
	elseif action == "hide" then
		return if type(data.on) == "boolean" then { action = "hide", on = data.on :: boolean } else nil
	elseif action == "refill" then
		return { action = "refill" }
	elseif action == "newPlayer" then
		return { action = "newPlayer" }
	elseif action == "shutdown" then
		return { action = "shutdown" }
	elseif action == "bans" then
		return { action = "bans" }
	elseif action == "players" then
		return { action = "players" }
	end
	return nil
end

-- How long a ban lasts in seconds, as Roblox takes it. -1 is forever.
function AdminActions.banSeconds(days: number): number
	return if days < 0 then -1 else days * 86400
end

-- What the panel says about bots. `squads` is what an admin picked, or nothing while the bracket decides.
function AdminActions.botsLine(squads: number?): string
	if not squads then
		return "Bots follow the bracket until you change them."
	elseif squads == 0 then
		return "No bots join the next matches."
	end
	return `{squads} {if squads == 1 then "squad" else "squads"} of bots join each match.`
end

return AdminActions

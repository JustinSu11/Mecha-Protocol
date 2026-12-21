--!strict
-- Clan rules: the name and tag a player may pick, and who in a clan may do what. No Roblox objects, so Lune can test it.
-- A clan is a record shared by every server. Its roles are keyed by user ID as text, because data stores keep tables
-- with text keys only.
local Clans = {}

-- How many players a clan holds, leader included, and how many of them can be officers.
Clans.MAX_MEMBERS = 30
Clans.MAX_OFFICERS = 3
Clans.TAG_LENGTH = { min = 2, max = 4 }
Clans.NAME_LENGTH = { min = 3, max = 20 }
-- Seconds an invite stays open.
Clans.INVITE_SECONDS = 120

export type Role = "Leader" | "Officer" | "Member"

export type Clan = {
	id: string,
	name: string,
	tag: string,
	-- os.time when it was started.
	founded: number,
	roles: { [string]: Role },
}

-- The tag in capitals, or nothing if it isn't 2 to 4 letters and digits.
function Clans.cleanTag(raw: string): string?
	local tag = string.upper(raw)
	local length = #tag
	if length < Clans.TAG_LENGTH.min or length > Clans.TAG_LENGTH.max or string.find(tag, "[^A-Z0-9]") then
		return nil
	end
	return tag
end

-- The name with its spaces tidied, or nothing if it is too short, too long or has other signs than letters, digits,
-- spaces, dashes, dots and apostrophes.
function Clans.cleanName(raw: string): string?
	local name = string.gsub(string.gsub(raw, "^%s+", ""), "%s+$", "")
	name = string.gsub(name, "%s+", " ")
	local length = #name
	if length < Clans.NAME_LENGTH.min or length > Clans.NAME_LENGTH.max or string.find(name, "[^%w %-%.']") then
		return nil
	end
	return name
end

function Clans.new(id: string, name: string, tag: string, founder: number, now: number): Clan
	return { id = id, name = name, tag = tag, founded = now, roles = { [tostring(founder)] = "Leader" } }
end

function Clans.roleOf(clan: Clan, user: number): Role?
	return clan.roles[tostring(user)]
end

local function countOf(clan: Clan, role: Role?): number
	local count = 0
	for _, has in clan.roles do
		if role == nil or has == role then
			count += 1
		end
	end
	return count
end

function Clans.size(clan: Clan): number
	return countOf(clan, nil)
end

-- The leader's user ID.
function Clans.leader(clan: Clan): number?
	for user, role in clan.roles do
		if role == "Leader" then
			return tonumber(user)
		end
	end
	return nil
end

local function isStaff(role: Role?): boolean
	return role == "Leader" or role == "Officer"
end

-- Why `by` can't invite someone now, or nothing if they can.
function Clans.inviteProblem(clan: Clan, by: number): string?
	if not isStaff(Clans.roleOf(clan, by)) then
		return "Only the leader and officers can invite"
	elseif Clans.size(clan) >= Clans.MAX_MEMBERS then
		return `The clan is full ({Clans.MAX_MEMBERS} pilots)`
	end
	return nil
end

-- Adds a player who accepted an invite. Returns a problem, or nothing if they joined.
function Clans.join(clan: Clan, user: number): string?
	if Clans.roleOf(clan, user) then
		return "Already in this clan"
	elseif Clans.size(clan) >= Clans.MAX_MEMBERS then
		return `The clan is full ({Clans.MAX_MEMBERS} pilots)`
	end
	clan.roles[tostring(user)] = "Member"
	return nil
end

-- A player leaves. The leader has to hand the clan over first, unless they are its last pilot.
-- Returns a problem, or nothing if they left. A clan left with nobody in it should be removed.
function Clans.leave(clan: Clan, user: number): string?
	local role = Clans.roleOf(clan, user)
	if not role then
		return "Not in this clan"
	elseif role == "Leader" and Clans.size(clan) > 1 then
		return "Hand the clan to someone else first"
	end
	clan.roles[tostring(user)] = nil
	return nil
end

-- The leader can remove anyone else, an officer only members.
function Clans.kick(clan: Clan, by: number, user: number): string?
	local mine, theirs = Clans.roleOf(clan, by), Clans.roleOf(clan, user)
	if not theirs then
		return "Not in this clan"
	elseif by == user then
		return "Use Leave instead"
	elseif not (mine == "Leader" or (mine == "Officer" and theirs == "Member")) then
		return "You can't remove this pilot"
	end
	clan.roles[tostring(user)] = nil
	return nil
end

-- The leader makes a member an officer or an officer a member again.
function Clans.setRole(clan: Clan, by: number, user: number, role: "Officer" | "Member"): string?
	local theirs = Clans.roleOf(clan, user)
	if Clans.roleOf(clan, by) ~= "Leader" then
		return "Only the leader can change roles"
	elseif not theirs or theirs == "Leader" then
		return "You can't change this pilot's role"
	elseif role == "Officer" and theirs ~= "Officer" and countOf(clan, "Officer") >= Clans.MAX_OFFICERS then
		return `A clan has at most {Clans.MAX_OFFICERS} officers`
	end
	clan.roles[tostring(user)] = role
	return nil
end

-- The leader hands the clan to another pilot in it, and becomes an officer. If that would make one officer too many,
-- the old leader becomes a member instead.
function Clans.handOver(clan: Clan, by: number, user: number): string?
	local theirs = Clans.roleOf(clan, user)
	if Clans.roleOf(clan, by) ~= "Leader" then
		return "Only the leader can hand the clan over"
	elseif not theirs or by == user then
		return "Pick another pilot in the clan"
	end
	clan.roles[tostring(user)] = "Leader"
	local officers = countOf(clan, "Officer")
	clan.roles[tostring(by)] = if officers < Clans.MAX_OFFICERS then "Officer" else "Member"
	return nil
end

-- Only the leader can close the clan for good.
function Clans.disbandProblem(clan: Clan, by: number): string?
	return if Clans.roleOf(clan, by) == "Leader" then nil else "Only the leader can close the clan"
end

-- Whether a value read from a data store is a clan record.
function Clans.isClan(value: unknown): boolean
	if type(value) ~= "table" then
		return false
	end
	local record = value :: { [unknown]: unknown }
	local roles = record.roles
	if type(record.id) ~= "string" or type(record.name) ~= "string" or type(record.tag) ~= "string" then
		return false
	elseif type(record.founded) ~= "number" or type(roles) ~= "table" then
		return false
	end
	for user, role in roles :: { [unknown]: unknown } do
		if type(user) ~= "string" or not (role == "Leader" or role == "Officer" or role == "Member") then
			return false
		end
	end
	return true
end

return Clans

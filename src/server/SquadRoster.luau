--!strict
-- Pure rules for who is in which squad. Players fill open squads and stay together until they leave.
local SquadRoster = {}

-- Friends who travel together load at different speeds. Their places in a squad are held this long, in seconds.
SquadRoster.HOLD_TIME = 60

-- Reads who sent an invite from what the invite carried, which is their user ID. Players can fake it.
function SquadRoster.inviter(launchData: unknown): number?
	-- Longer numbers than this lose digits.
	if type(launchData) ~= "string" or #launchData > 15 or not string.match(launchData, "^%d+$") then
		return nil
	end
	return tonumber(launchData)
end

type Hold = { seats: number, ends: number }
-- `squadOf` maps each player to the number of their squad. `held` has the places kept for friends on their way. With
-- `closed`, nobody new joins the squad of a stranger, and it is the highest number a squad has had.
export type Roster<Player> = {
	size: number,
	squadOf: { [Player]: number },
	held: { [number]: Hold },
	closed: number?,
}

local function counts<Player>(roster: Roster<Player>): { [number]: number }
	local members: { [number]: number } = {}
	for _, squad in roster.squadOf do
		members[squad] = (members[squad] or 0) + 1
	end
	return members
end

-- Puts a player in the fullest squad with room, or in a new one. Returns the squad's number.
-- `seats` is how many travel here together, and `partners` are those of them who are here already. The first to arrive
-- looks for a squad with room for all of them, and the others join that squad. `now` is in seconds.
function SquadRoster.join<Player>(
	roster: Roster<Player>,
	player: Player,
	now: number,
	seats: number?,
	partners: { Player }?
): number
	local current = roster.squadOf[player]
	if current then
		return current
	end
	local members = counts(roster)
	for squad, hold in roster.held do
		if now >= hold.ends or not members[squad] then
			roster.held[squad] = nil
		end
	end
	local missing = (seats or 1) - 1
	for _, partner in partners or {} do
		missing -= if partner == player then 0 else 1
		local squad = roster.squadOf[partner]
		if squad and members[squad] < roster.size then
			roster.squadOf[player] = squad
			local hold = roster.held[squad]
			if hold then
				hold.seats -= 1
			end
			return squad
		end
	end
	local needed = math.clamp(seats or 1, 1, roster.size)
	local best, most = 0, 0
	local closed = roster.closed
	if closed then
		-- A number nobody in the match has had, so they never count for a squad that is out.
		best = closed + 1
		roster.closed = best
	end
	for squad, count in if closed then {} else members do
		local hold = roster.held[squad]
		count += if hold then math.max(hold.seats, 0) else 0
		if count + needed <= roster.size and (count > most or (count == most and squad < best)) then
			best, most = squad, count
		end
	end
	if best == 0 then
		best = 1
		while members[best] do
			best += 1
		end
	end
	roster.squadOf[player] = best
	local kept = math.min(needed - 1, missing)
	if kept > 0 then
		roster.held[best] = { seats = kept, ends = now + SquadRoster.HOLD_TIME }
	end
	return best
end

-- Call when a match starts. Squads stay as they are, and whoever arrives from now on only gets together with those they
-- came with.
function SquadRoster.close<Player>(roster: Roster<Player>)
	local highest = 0
	for _, squad in roster.squadOf do
		highest = math.max(highest, squad)
	end
	roster.closed = highest
end

-- Splits players who travel together into parties of at most `size`, for a level with that squad size.
-- Squads stay whole if they fit.
function SquadRoster.parties<Player>(roster: Roster<Player>, riders: { Player }, size: number): { { Player } }
	local groups: { { Player } } = {}
	local open: { [number]: { Player } } = {}
	for _, rider in riders do
		local squad = roster.squadOf[rider] or 0
		local group = open[squad]
		if not group or #group >= size then
			group = {}
			open[squad] = group
			table.insert(groups, group)
		end
		table.insert(group, rider)
	end
	table.sort(groups, function(a: { Player }, b: { Player })
		return #a > #b
	end)
	local parties: { { Player } } = {}
	for _, group in groups do
		local home: { Player }? = nil
		for _, party in parties do
			if not home and #party + #group <= size then
				home = party
			end
		end
		if home then
			table.move(group, 1, #group, #home + 1, home)
		else
			table.insert(parties, group)
		end
	end
	return parties
end

-- Moves players who want to fight together into one squad with room for all of them, a new one if need be.
-- Whoever stays behind keeps their squad. Returns the squad's number. Only call it between matches.
function SquadRoster.regroup<Player>(roster: Roster<Player>, group: { Player }, now: number): number
	for _, member in group do
		roster.squadOf[member] = nil
	end
	local squad = SquadRoster.join(roster, group[1], now, #group)
	for index = 2, #group do
		SquadRoster.join(roster, group[index], now, #group, { group[1] })
	end
	return squad
end

-- Places held in a squad for friends who are still loading.
local function heldSeats<Player>(roster: Roster<Player>, squad: number, now: number): number
	local hold = roster.held[squad]
	return if hold and now < hold.ends then math.max(hold.seats, 0) else 0
end

-- Whether a host still has a place to give away. `company` is who the host fights together with by choice. Strangers
-- in the squad don't count, because the host can leave them behind. Friends who are still loading do.
function SquadRoster.canHost<Player>(roster: Roster<Player>, host: Player, company: { Player }, now: number): boolean
	local squad = roster.squadOf[host]
	return squad ~= nil and 1 + #company + heldSeats(roster, squad, now) < roster.size
end

-- Brings a guest to their host: into the host's squad if it has room, or else both move to a squad with room, along
-- with as many of the host's `company` as fit. Returns everyone who changed squads. Only call it between matches.
function SquadRoster.bring<Player>(
	roster: Roster<Player>,
	host: Player,
	guest: Player,
	company: { Player },
	now: number
): { Player }
	local squad = roster.squadOf[host]
	if not squad or not roster.squadOf[guest] or squad == roster.squadOf[guest] then
		return {}
	end
	if counts(roster)[squad] + heldSeats(roster, squad, now) < roster.size then
		roster.squadOf[guest] = squad
		return { guest }
	end
	local group = { host, guest }
	for _, member in company do
		if member ~= guest and roster.squadOf[member] == squad and #group < roster.size then
			table.insert(group, member)
		end
	end
	SquadRoster.regroup(roster, group, now)
	return group
end

function SquadRoster.leave<Player>(roster: Roster<Player>, player: Player)
	roster.squadOf[player] = nil
end

function SquadRoster.count<Player>(roster: Roster<Player>): number
	local total = 0
	for _ in counts(roster) do
		total += 1
	end
	return total
end

return SquadRoster

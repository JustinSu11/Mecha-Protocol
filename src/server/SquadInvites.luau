--!strict
-- Who invited whom into their squad, and until when it can be answered. Times are in seconds.
local SquadInvites = {}

-- An invite can be answered this long. A pilot who said no can't be asked again by the same one for the longer time.
SquadInvites.OPEN_FOR = 60
SquadInvites.QUIET_FOR = 300

export type Book<Player> = {
	-- By guest, then by host: when the invite ends.
	open: { [Player]: { [Player]: number } },
	-- By guest, then by host: until when the host can't ask again.
	quiet: { [Player]: { [Player]: number } },
}

-- Notes an invite. Returns when it ends, or nothing and why the host can't ask now.
function SquadInvites.ask<Player>(book: Book<Player>, host: Player, guest: Player, now: number): (number?, string?)
	local open, quiet = book.open[guest] or {}, book.quiet[guest] or {}
	if (open[host] or 0) > now then
		return nil, "They have your invite already"
	elseif (quiet[host] or 0) > now then
		return nil, "They said no. Try again later"
	end
	open[host] = now + SquadInvites.OPEN_FOR
	book.open[guest] = open
	return open[host], nil
end

-- Takes the invite off the book. Returns whether there was one that hadn't run out.
function SquadInvites.answer<Player>(book: Book<Player>, host: Player, guest: Player, accept: boolean, now: number): boolean
	local open = book.open[guest]
	local ends = open and open[host]
	if not open or not ends then
		return false
	end
	open[host] = nil
	if ends <= now then
		return false
	elseif not accept then
		local quiet = book.quiet[guest] or {}
		quiet[host] = now + SquadInvites.QUIET_FOR
		book.quiet[guest] = quiet
	end
	return true
end

-- Forgets a player who left.
function SquadInvites.forget<Player>(book: Book<Player>, player: Player)
	for _, list in { book.open, book.quiet } do
		list[player] = nil
		for _, hosts in list do
			hosts[player] = nil
		end
	end
end

return SquadInvites

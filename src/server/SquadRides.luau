--!strict
-- Pure rules for two Solo pilots who teamed up and ride to Duo together. Either one can stay until the time is up.
-- Times are in seconds.
local SquadRides = {}

-- How long they have to change their mind, as long as the elevator waits.
SquadRides.WAIT = 10

export type Ride<Player> = { host: Player, guest: Player, ends: number }

function SquadRides.of<Player>(rides: { Ride<Player> }, player: Player): Ride<Player>?
	for _, ride in rides do
		if ride.host == player or ride.guest == player then
			return ride
		end
	end
	return nil
end

-- Starts a ride, unless one of the two is on another one.
function SquadRides.start<Player>(rides: { Ride<Player> }, host: Player, guest: Player, now: number): Ride<Player>?
	if host == guest or SquadRides.of(rides, host) or SquadRides.of(rides, guest) then
		return nil
	end
	local ride = { host = host, guest = guest, ends = now + SquadRides.WAIT }
	table.insert(rides, ride)
	return ride
end

-- Calls off the player's ride and returns it.
function SquadRides.stop<Player>(rides: { Ride<Player> }, player: Player): Ride<Player>?
	for index, ride in rides do
		if ride.host == player or ride.guest == player then
			return table.remove(rides, index)
		end
	end
	return nil
end

-- Takes out the rides whose time is up and returns them.
function SquadRides.due<Player>(rides: { Ride<Player> }, now: number): { Ride<Player> }
	local due: { Ride<Player> } = {}
	for index = #rides, 1, -1 do
		if now >= rides[index].ends then
			table.insert(due, table.remove(rides, index) :: Ride<Player>)
		end
	end
	return due
end

return SquadRides

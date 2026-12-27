-- For tests of the match loop: matches run on this server, as they do while the attribute MatchServers is false.
-- tests/matchServer.luau has the real modules for matches on their own servers.
local function noop() end

-- Adds what Match and Queue ask about match servers to the modules of a test.
return function(modules: any)
	modules.MatchMaker = require("../../src/server/MatchMaker")
	modules.MatchServers = {
		stop = noop,
		match = noop,
		isOn = function()
			return false
		end,
		expected = function()
			return {}
		end,
	}
	modules.MatchTravel = {
		isMoving = function()
			return false
		end,
	}
	modules.MatchFinder, modules.Arrivals, modules.TicketStore = {}, {}, {}
end

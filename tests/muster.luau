-- Whoever pressed FIGHT gets into their mech from wherever they are (Justin asked for that button on 2026-12-24). Runs the real
-- src/server/Muster.luau. The docks and the seats are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")

-- Seconds until Roblox lets someone out of a seat, and how long Muster may take at most.
local function seat(pilot: { sits: boolean?, watches: boolean?, isIn: boolean?, hasMech: boolean?, leaves: number? })
	local now, leftAt, boarded = 0, nil :: number?, 0
	local humanoid: any = { Sit = true, SeatPart = if pilot.sits then "Seat" else nil }
	local watching: string? = if pilot.watches then "" else nil
	local isIn = pilot.isIn == true
	local player: any = {
		Character = {
			FindFirstChildOfClass = function()
				return humanoid
			end,
		},
		GetAttribute = function()
			return watching
		end,
	}
	local modules = {
		Docks = {
			piloted = function()
				return if isIn then "Mech" else nil
			end,
			-- The rule of the real one: nobody boards out of a seat.
			board = function()
				boarded += 1
				isIn = pilot.hasMech ~= false and humanoid.SeatPart == nil and watching == nil
				return isIn
			end,
		},
		Spectators = {
			leave = function()
				if pilot.watches then
					leftAt = now
				end
			end,
		},
	}
	local Muster = luau.load(fs.readFile("src/server/Muster.luau"), {
		environment = {
			script = { Parent = modules },
			require = function(module)
				return module
			end,
			task = {
				wait = function()
					now += 0.05
					if humanoid.Sit == false and not leftAt then
						leftAt = 0
					end
					if leftAt and now - leftAt >= (pilot.leaves or 0.2) then
						humanoid.SeatPart, watching = nil, nil
					end
					return 0.05
				end,
			},
		},
	})()
	local worked = Muster.seat(player)
	return worked, now, boarded, isIn
end

local worked, took, boarded = seat({})
assert(worked and took == 0 and boarded == 1, "A pilot on foot isn't in the mech at once")
worked, took, boarded = seat({ isIn = true })
assert(worked and took == 0 and boarded == 0, "Someone who already drives gets seated again")
worked, took = seat({ sits = true, watches = true })
assert(worked and took < 0.5, "A spectator stays in the seat")
worked, took = seat({ sits = true })
assert(worked and took < 0.5, "A pilot in another seat stays there")
worked, took = seat({ sits = true, watches = true, leaves = 60 })
assert(not worked and took < 1.2, `A seat that holds on to its pilot held up the match for {took} seconds`)
worked = seat({ hasMech = false })
assert(not worked, "Someone without a mech counts as in it")
print("ok: a player gets into the mech from the floor or a seat, and never holds up the match")

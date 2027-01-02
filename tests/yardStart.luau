-- The start of a match from the hangar with a yard, with the real queue, match loop, Muster and lift ride. Justin decided on
-- 2026-12-24: "what if we removed the ready up thing and just have a fight button that will queue players up for a match".
-- Roblox and the world are stand-ins. The sizes are from docs/maps/giant-bay.md: the yard reaches 3,202 studs
-- from the hangar's middle, the lifts go 352 deep, and the biggest mech is 330 studs in every direction.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local localMatches = require("./lib/localMatches")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local StarterKit = require("../src/shared/StarterKit")

local MIDDLE, YARD, DEPTH = Vector3.new(0, 0, 7500), 3202, 352
-- Seconds between two updates of the stand-in world.
local FRAME = 0.25

local function noop() end
local nothing = setmetatable({}, {
	__index = function()
		return noop
	end,
})

local function object(extra: any?): any
	local values: { [string]: any } = {}
	local value = extra or {}
	value.SetAttribute = function(_, key, new)
		values[key] = new
	end
	value.GetAttribute = function(_, key)
		return values[key]
	end
	return value
end

local function part(name: string, position: any, size: any): any
	return object({
		Name = name,
		CFrame = CFrame.new(position),
		Size = size,
		Anchored = true,
		IsA = function()
			return true
		end,
		GetChildren = function()
			return {}
		end,
	})
end

-- A model with these children.
local function model(name: string, children: { any }): any
	local made = object({
		Name = name,
		IsA = function()
			return true
		end,
		FindFirstChild = function(_, wanted)
			for _, child in children do
				if child.Name == wanted then
					return child
				end
			end
			return nil
		end,
		GetChildren = function()
			return children
		end,
	})
	for _, child in children do
		child.Parent = made
	end
	return made
end

-- A mech this big. Its middle is `off` its pivot, as in a lopsided build. It stands 2 studs above the floor, as in the game.
local function newMech(size: any, off: any): any
	local mech = object({ frame = CFrame.new(), size = size, off = off })
	mech.Parent = "Mechs"
	mech.PrimaryPart = { Parent = mech, Anchored = false, CFrame = CFrame.new(), FindFirstChild = noop }
	mech.GetPivot = function()
		return mech.frame
	end
	mech.PivotTo = function(_, frame)
		mech.frame = frame
	end
	mech.GetBoundingBox = function()
		return mech.frame * CFrame.new(off), size
	end
	mech.GetExtentsSize = function()
		return size
	end
	mech:SetAttribute("Height", size.Y / 2 - off.Y)
	mech:SetAttribute("Power", 2000)
	return mech
end

-- How high the top and the bottom of a mech are, however it is turned.
local function ends(mech: any): (number, number)
	local low, high = math.huge, -math.huge
	for _, x in { -1, 1 } do
		for _, y in { -1, 1 } do
			for _, z in { -1, 1 } do
				local corner = mech.frame * CFrame.new(mech.off) * (mech.size / 2 * Vector3.new(x, y, z))
				low, high = math.min(low, corner.Y), math.max(high, corner.Y)
			end
		end
	end
	return high, low
end

local function world(count: number, needed: number?)
	local places = {}
	for index = 1, 32 do
		local frame = CFrame.new(MIDDLE) * CFrame.Angles(0, index * math.pi / 16, 0) * CFrame.new(0, -3, 2300)
		local platform = part("Platform", Vector3.zero, Vector3.new(136, 6, 136))
		platform.CFrame = frame
		places[index] = model(`Airlock{index}`, { platform })
	end
	local ring = model("HangarRing", { model("Airlocks", places) })
	local yard = model("SoloYard", { ring })
	yard:SetAttribute("LiftDepth", DEPTH)
	yard:SetAttribute("HangarMiddle", MIDDLE)
	yard.GetPivot = function()
		return CFrame.new()
	end

	local players: { any } = {}
	local mechs: { [any]: any } = {}
	local docked: { [any]: boolean } = {}
	local squadOf: { [number]: number } = {}
	local published: any = nil
	local lifts: { any } = {}
	-- What runs beside the match loop. Each waits on every frame, so the test can look at things meanwhile.
	local threads: { thread } = {}
	local made: any = {
		breaks = false,
		bots = {},
		cantBoard = {},
		slow = {},
		asked = {},
		placed = 0,
		ready = 0,
		boards = 0,
		stopped = 0,
		walls = {},
	}
	made.save = {
		xp = 0,
		feats = {},
		firstFightDone = true,
		owned = StarterKit.owned,
		builds = { StarterKit.build },
		selected = 1,
	}

	local modules: any = {}
	local services = {
		ReplicatedStorage = {
			Shared = {
				Achievements = require("../src/shared/Achievements"),
				Arenas = require("../src/shared/Arenas"),
				Brackets = require("../src/shared/Brackets"),
				BuildRules = require("../src/shared/BuildRules"),
				MechLayout = require("../src/shared/MechLayout"),
				DockPlan = require("../src/shared/DockPlan"),
				FriendBonus = require("../src/shared/FriendBonus"),
				Levels = require("../src/shared/Levels"),
				MechSize = require("../src/shared/MechSize"),
				Rewards = require("../src/shared/Rewards"),
				Scoreboard = require("../src/shared/Scoreboard"),
				Teams = require("../src/shared/Teams"),
				GameConfig = require("../src/shared/GameConfig"),
			},
		},
		Players = {
			GetPlayers = function()
				return table.clone(players)
			end,
			PlayerRemoving = { Connect = noop },
		},
		RunService = {
			Heartbeat = {
				Wait = function()
					coroutine.yield()
					return FRAME
				end,
			},
		},
	}
	local environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		workspace = object({
			StreamingEnabled = true,
			FindFirstChild = function(_, name)
				return if name == "Mechs" then "Mechs" else nil
			end,
		}),
		CFrame = CFrame,
		Vector3 = Vector3,
		script = { Parent = modules },
		require = function(module)
			return module
		end,
		warn = function(problem)
			assert(made.breaks, problem)
		end,
		typeof = function(value)
			local kind = typeof(value)
			return if kind == "userdata" then roblox.typeof(value) else kind
		end,
		task = {
			wait = function(seconds)
				local waited = 0
				repeat
					coroutine.yield()
					waited += FRAME
				until waited >= (seconds or 0)
				return waited
			end,
			spawn = function(run, ...)
				local thread = coroutine.create(run)
				assert(coroutine.resume(thread, ...))
				table.insert(threads, thread)
			end,
		},
		Instance = {
			new = function()
				published = object()
				return published
			end,
		},
	}
	local function load(name: string): any
		return luau.load(fs.readFile(`src/server/{name}.luau`), { environment = environment })()
	end

	-- The arena prepared 32 places in a ring, but something lies on one of them, unless all of them are needed. The random
	-- places are nearer to the middle.
	local PREPARED, ringMiddle, ring = math.max(31, count), CFrame.new(-8100, 20, -4000), 5000
	modules.LiftSites = {
		find = function()
			local sites = {}
			for index = 1, PREPARED + 80 do
				sites[index] = ringMiddle
					* CFrame.Angles(0, index * math.pi / 16, 0)
					* CFrame.new(0, 0, if index <= PREPARED then ring else 1000 + index * 20)
			end
			return sites, PREPARED
		end,
	}
	modules.Lifts = {
		take = function()
			for index = 1, 32 do
				lifts[index] = {
					platform = part("Platform", Vector3.zero, Vector3.new(360, 6, 360)),
					hatch = part("Hatch", Vector3.zero, Vector3.new(360, 2, 360)),
					half = Vector3.new(180, 3, 180),
				}
			end
			return lifts
		end,
		remove = function(lift)
			if lift.hole then
				lift.hole = nil
				made.placed -= 1
			end
		end,
		place = function(_, lift, site)
			made.placed += 1
			lift.hole = {}
			assert(
				math.abs((site.Position - ringMiddle.Position).Magnitude - ring) < 1,
				"One blocked place brings lifts up beside those that the arena prepared"
			)
			if made.breaks and made.placed == 2 then
				error("The second lift broke")
			end
			lift.platform.CFrame, lift.hatch.CFrame = site, site
			lift.platform:SetAttribute("Home", site)
			lift.hatch:SetAttribute("Home", site)
		end,
	}
	modules.ArenaStorm = { start = noop, step = noop, stop = noop }
	-- The walls around the lifts, each with how far it is out of the ground.
	modules.BlastWalls = {
		build = function()
			local ring = { out = 0 }
			table.insert(made.walls, ring)
			return ring
		end,
		move = function(ring, out)
			ring.out = out
		end,
		drop = function(rings)
			made.dropped = #rings
		end,
		clear = function(rings)
			made.cleared = #rings
		end,
	}
	-- DESIGN.md: nothing flies higher than 1,800 studs over the arena.
	modules.Dome = {
		ceiling = function()
			return MIDDLE.Y + 1800
		end,
	}
	modules.BotSquads = setmetatable({
		list = function()
			return {}
		end,
		-- Bots wait outside of the world. What the test puts into `bots` goes along.
		board = function(count, _, teams)
			made.botsAsked = count
			local squads = {}
			for index, mech in made.bots do
				mech.frame, mech.Parent = CFrame.new(MIDDLE + Vector3.new(0, -300, 2300)), nil
				squads[index] =
					{ airlock = places[1], mechs = { mech }, side = if teams then 2000 + index else 1000 + index }
			end
			return squads
		end,
		ready = function()
			return made.ready
		end,
	}, { __index = nothing })
	modules.Docks = setmetatable({
		piloted = function(player)
			return mechs[player]
		end,
		dock = function(player)
			docked[player] = true
		end,
		-- Gets a player into their mech from anywhere. It doesn't if there is no body to plug in.
		board = function(player)
			made.boards += 1
			if made.cantBoard[player] then
				return false
			end
			if not mechs[player] then
				local mech = newMech(Vector3.new(100, 100, 100), Vector3.zero)
				mech.frame = CFrame.new(MIDDLE + Vector3.new(0, mech:GetAttribute("Height"), 4170))
				mechs[player] = mech
			end
			return true
		end,
	}, { __index = nothing })
	modules.PlayerData = setmetatable({
		get = function()
			return made.save
		end,
	}, { __index = nothing })
	modules.TryDrive = {
		isOn = function(player: any)
			return player:GetAttribute("Trying") ~= nil
		end,
		stop = function(player: any)
			if player:GetAttribute("Testing") == nil and player:GetAttribute("Trying") == nil then
				return false
			end
			made.stopped += 1
			-- The mech goes back to its dock, so its pilot is out of it.
			mechs[player] = nil
			player:SetAttribute("Testing", nil)
			player:SetAttribute("Trying", nil)
			return true
		end,
	}
	modules.Squads = {
		of = function(player)
			return squadOf[player.UserId] or player.UserId
		end,
		count = function()
			return #players
		end,
		mates = function()
			return ""
		end,
		company = function(player)
			local mates = {}
			for _, other in players do
				local of = modules.Squads.of
				if other ~= player and of(other) == of(player) then
					table.insert(mates, other)
				end
			end
			return mates
		end,
		regroup = function()
			return {}
		end,
	}
	modules.MechHealth = setmetatable({ YARD = "Yard" }, { __index = nothing })
	for _, name in { "ArenaRotation", "Funnels", "MoveGuard", "ClanHall", "Showcase", "ServerBoosts" } do
		modules[name] = nothing
	end
	modules.FriendsHere = nothing
	modules.Spectators = nothing
	localMatches(modules)
	for _, name in
		{ "Muster", "ReadyCheck", "SpawnPlan", "ArenaLaunch", "BotPlan", "Standings", "MatchClock", "Fights", "Queue" }
	do
		modules[name] = load(name)
	end
	modules.MatchPay, modules.Match = load("MatchPay"), nil
	modules.Match = load("Match")
	modules.ArenaLaunch.reset(yard)
	modules.ArenaLaunch.survey(yard)

	for index = 1, count do
		players[index] = object({
			UserId = index,
			DisplayName = `Player{index}`,
			GetJoinData = function()
				return {}
			end,
			Parent = true,
			-- This player's device takes `made.slow[index]` seconds to load a place, and Roblox gives up after `most`.
			RequestStreamAroundAsync = function(_, at, most)
				made.asked[index] = at
				for _ = FRAME, math.min(made.slow[index] or 0, most), FRAME do
					coroutine.yield()
				end
			end,
		})
	end
	local server = coroutine.create(function()
		modules.Match.run(yard, needed or 40, "Solo")
	end)
	-- One update of the server, a quarter of a second.
	function made.tick(times: number?)
		for _ = 1, times or 1 do
			local ok, problem = coroutine.resume(server)
			assert(ok, problem)
		end
	end
	modules.Match.setBots(0)
	made.tick()

	-- Seats a player in a mech at this place, seen from the hangar's middle. What `Practice` says is up to src/server/Practice.luau:
	-- "Yard" is the yard, and nothing is the docks.
	function made.drive(player: number, at: any, size: any?, off: any?): any
		local mech = mechs[players[player]] or newMech(size or Vector3.new(100, 100, 100), off or Vector3.zero)
		mechs[players[player]] = mech
		local height = mech:GetAttribute("Height")
		mech.frame = CFrame.new(MIDDLE + at + Vector3.yAxis * height)
		mech:SetAttribute("Practice", if Vector3.new(at.X, 0, at.Z).Magnitude < YARD then "Yard" else nil)
		return mech
	end
	function made.queue(player: number): (boolean, string?)
		return modules.Queue.join(players[player])
	end
	function made.pick(player: number, mode: string)
		assert(modules.Queue.pick(players[player], mode))
	end
	function made.leave(player: number)
		modules.Queue.leave(players[player])
	end
	function made.isQueued(player: number): boolean
		return players[player]:GetAttribute("Queued") == true
	end
	made.setBots = modules.Match.setBots
	made.command = modules.Match.command
	-- One frame of the launch. Returns false once all of it is done.
	function made.frame(): boolean
		local busy = false
		for _, thread in threads do
			if coroutine.status(thread) == "suspended" then
				busy = true
				local ok, problem = coroutine.resume(thread)
				assert(ok, problem)
			end
		end
		return busy
	end
	-- An admin's Start leaves the last 3 seconds, in which the queued players get into their mechs.
	function made.skip()
		modules.Match.command("start")
		made.tick(13)
	end
	function made.piloted(player: number): boolean
		return mechs[players[player]] ~= nil
	end
	function made.mech(player: number): any
		return mechs[players[player]]
	end
	-- Their character was reset: the mech went with it, see Docks.
	function made.reset(player: number)
		mechs[players[player]] = nil
	end
	function made.launch()
		modules.Match.command("start")
		for _ = 1, 13 do
			made.tick()
			if published:GetAttribute("Phase") == "Launch" then
				return
			end
		end
		error("The match didn't launch")
	end
	made.airlocks, made.arena = places, modules.ArenaLaunch
	made.players, made.docked, made.squadOf, made.lifts = players, docked, squadOf, lifts
	made.yard, made.state = yard, published
	return made
end

local DOCK, OUT = Vector3.new(0, 0, 4170), Vector3.new(0, 0, 3000)

-- Being out in the yard doesn't put anyone into a match. FIGHT does, from anywhere.
local w = world(7)
assert(w.state:GetAttribute("HasYard") == true, "The screens can't tell that there is a yard")
w.drive(1, OUT)
w.tick()
assert(not w.isQueued(1) and w.state:GetAttribute("Players") == 0, "Driving into the yard queued a player")
assert(w.state:GetAttribute("TimeLeft") == 0, "The break has a clock with nobody queued")
assert(w.queue(3), "A pilot on foot can't queue")
w.drive(2, DOCK)
assert(w.queue(2), "A mech in its dock can't queue")
w.tick()
assert(w.isQueued(2) and w.isQueued(3) and w.state:GetAttribute("Players") == 2)
assert(w.state:GetAttribute("TimeLeft") == 20)
w.leave(2)
w.leave(3)
w.tick()
assert(not w.isQueued(2) and w.state:GetAttribute("TimeLeft") == 0, "The clock goes on with an empty queue")

-- One press queues the squad, and pressing again takes only that player out. Whoever can't come stays out, and the line
-- under FIGHT that says who comes along doesn't name them.
w.squadOf[2], w.squadOf[3] = 1, 1
w.tick()
assert(w.players[2]:GetAttribute("Coming") == "Player1, Player3", w.players[2]:GetAttribute("Coming"))
assert(w.players[4]:GetAttribute("Coming") == "", "Someone from another squad comes along")
w.players[3]:SetAttribute("Guide", "Break")
w.tick()
assert(w.players[2]:GetAttribute("Coming") == "Player1", "A squadmate in the first fight is named")
assert(w.queue(2))
assert(w.isQueued(1) and w.isQueued(2), "The squad didn't queue with them")
assert(not w.isQueued(3), "Someone in their first fight was queued")
assert(not w.isQueued(4), "Another squad was queued")
w.leave(2)
assert(w.isQueued(1) and not w.isQueued(2))
local ok, why = w.queue(3)
assert(not ok and why and string.find(why, "first fight", 1, true), "A new player can queue out of the first fight")
w.players[3]:SetAttribute("Guide", "Airlock")
assert(w.queue(3), "The last step of the first fight is to queue")

-- Refusals.
local function refused(what: string)
	local can, reason = w.queue(4)
	assert(not can and reason and string.find(reason, what, 1, true), `Not refused with {what}: {reason}`)
	assert(not w.isQueued(4))
end
local save = w.save
w.save = nil
refused("save is still loading")
w.save = save
save.builds = { { StarterKit.build[1] } }
refused("isn't ready")
save.builds = { StarterKit.build }
save.firstFightDone = false
refused("first fight")
save.firstFightDone = true
w.drive(4, OUT):SetAttribute("InMatch", true)
refused("in a match")

-- A queued player whom the launch can't get into a mech stays queued and hears why. With no player to take along, bots
-- don't start a match by themselves.
w = world(2, 2)
w.setBots(nil)
w.cantBoard[w.players[1]] = true
w.queue(1)
w.tick()
w.skip()
assert(w.state:GetAttribute("Phase") == "Break" and w.botsAsked == nil, "Bots started a match alone")
assert(w.isQueued(1) and w.players[1]:GetAttribute("QueueProblem") ~= nil)
-- The next try gets them in, on foot. A match has 16 mechs, and only a few bots are built at once at the launch.
w.cantBoard[w.players[1]] = nil
w.ready = 2
w.skip()
assert(w.state:GetAttribute("Phase") == "Launch")
while w.frame() do
end
assert(not w.isQueued(1) and w.players[1]:GetAttribute("QueueProblem") == nil, "Still queued after going up")
assert(w.botsAsked == 2, `The launch asked for {w.botsAsked} bots with 2 built`)

-- Justin decided on 2026-12-24 to take the players into the match from wherever they are. They get into their mechs about
-- 2 seconds before the countdown ends, and their screens hear of it a moment earlier, to save and close what is open.
w = world(2, 1)
w.queue(1)
w.tick(4 * 16)
assert(not w.piloted(1) and w.players[1]:GetAttribute("Mustering") == nil, "Pulled away long before the match")
local left = 20
repeat
	w.tick()
	left = w.state:GetAttribute("TimeLeft")
until w.players[1]:GetAttribute("Mustering") == true
assert(left == 3 and not w.piloted(1), `Told with {left} seconds left`)
assert(w.players[2]:GetAttribute("Mustering") == nil, "Someone who isn't queued is pulled away")
repeat
	w.tick()
until w.piloted(1) or w.state:GetAttribute("Phase") == "Launch"
assert(w.piloted(1) and w.state:GetAttribute("TimeLeft") == 2, "Not in the mech 2 seconds before the launch")
w.tick(8)
assert(w.state:GetAttribute("Phase") == "Launch" and w.boards == 1, `Seated {w.boards} times`)
assert(w.players[1]:GetAttribute("Mustering") == nil)
while w.frame() do
end
assert(not w.isQueued(1))
assert(w.mech(1):GetAttribute("Ceiling") == MIDDLE.Y + 1800, "A mech in the match can fly as high as it likes")

-- Leaving the queue in that moment calls it off.
w = world(2, 1)
w.queue(1)
w.tick(4 * 17 + 1)
assert(w.players[1]:GetAttribute("Mustering") == true)
w.leave(1)
w.tick()
assert(w.players[1]:GetAttribute("Mustering") == nil and not w.piloted(1))

-- Queueing during a test drive or a trial is allowed. It ends before they are seated, so that mech never goes into a match.
for mark, value in { Testing = true, Trying = "SalvageLeg" } do
	w = world(2, 1)
	local tried = w.drive(1, OUT)
	w.players[1]:SetAttribute(mark, value)
	w.queue(1)
	w.tick(4 * 18 + 1)
	assert(w.piloted(1) and w.piloted(1) ~= tried, `A mech that is {mark} goes into the match`)
	assert(w.players[1]:GetAttribute(mark) == nil and tried:GetAttribute("InMatch") ~= true)
end

-- After a long wait, the bots are built and fill the match up to 16 mechs.
w = world(2, 2)
w.setBots(nil)
w.ready = 15
w.queue(1)
w.tick()
assert(w.state:GetAttribute("Players") == 1 and w.state:GetAttribute("Bots") == 15)
w.skip()
assert(w.botsAsked == 15, `{w.botsAsked} bots`)
while w.frame() do
end

-- The results end at once when everyone of the match is queued again.
w.tick()
w.command("end")
w.tick()
assert(w.state:GetAttribute("Phase") == "End")
w.tick(8)
assert(w.state:GetAttribute("Phase") == "End", "The results closed before anyone queued again")
w.drive(1, DOCK):SetAttribute("InMatch", nil)
assert(w.queue(1))
w.tick()
assert(w.state:GetAttribute("Phase") == "Break", "The results stay although everyone is queued again")

-- The ride. Justin decided on 2026-12-24: "instead of the floor opening up they just get a loading screen and then spawn into a lift
-- bringing them up into the arena". Player 1 has the biggest mech, lopsided, high up in the air and tilted. Player 2 is still in
-- the dock, but goes along: "FIGHT" can be pressed anywhere, and who is ready is up to the queue. Players 4 and 5 are one squad on
-- both sides of the yard. Player 6 isn't out of the first fight.
local BIG = Vector3.new(330, 330, 330)
-- Runs the launch and returns how long the loading screen stayed, in seconds, and how long the ride up took. The screens read the
-- state of the lifts: "Loading" is the loading screen.
local function ride(w: any, riders: { any }): (number, number)
	local covered, up = 0, 0
	-- Each second the countdown showed on the way up.
	local shown: { number } = {}
	local from: { [any]: any } = {}
	for _, mech in riders do
		from[mech] = mech.frame
	end
	local lowest: { [any]: number } = {}
	local came, dug = 0, 0
	repeat
		local state = w.yard:GetAttribute("LiftState")
		if state == "Loading" then
			covered += FRAME
		elseif state == "Launching" then
			up += FRAME
			w.tick()
			local left = w.state:GetAttribute("TimeLeft")
			if up > 1 and shown[#shown] ~= left then
				table.insert(shown, left)
			end
		end
		-- The lifts get dug into the arena one after the other. Sixteen at once stopped the game for a second in Studio, right before
		-- the loading screen came. Each lift brings its bots into the world.
		assert(w.placed == 0 or covered > 1, "A lift was dug before the loading screen covered it")
		assert(w.placed - dug <= 1, "Several lifts were dug at once")
		dug = w.placed
		local there = 0
		for _, bot in w.bots do
			there += if bot.Parent then 1 else 0
		end
		assert(there == 0 or covered > 1, "A bot came into the world before the loading screen covered it")
		assert(there - came <= 1, "Several bots came into the world at once")
		assert(there == #w.bots or state ~= "Launching", "The screen went away before all bots were there")
		-- The pilot of a mech as high as the shaft looks out from right under the lid (Studio, 2026-12-24).
		for index = 1, if state == "Launching" then dug else 0 do
			local lift = w.lifts[index]
			local lid = lift.platform.CFrame:PointToObjectSpace(lift.hatch.CFrame.Position)
			assert(lid.Y < 0, "The loading screen went away while a lid was still over its lift")
			-- DESIGN.md: "four steel walls stand around each lift before anyone comes up".
			assert(w.walls[index].out == 1, "The loading screen went away before the walls were up")
		end
		came = there
		for _, mech in riders do
			local isGone = mech.frame ~= from[mech]
			if covered <= 1 then
				-- Until every device shows the screen, nobody may see a mech vanish.
				assert(not isGone, "A mech left before the loading screen covered it")
			elseif state == "Launching" then
				assert(isGone, "The screen went away while a mech was still in the hangar")
				local high = ends(mech)
				lowest[mech] = math.min(lowest[mech] or math.huge, high)
			end
		end
	until not w.frame()
	for _, mech in riders do
		assert(lowest[mech] < 20, "A mech didn't come up from under the ground of the arena")
	end
	assert(w.dropped == #w.walls, "Not all walls sink after everyone is up")
	-- The players read "Reaching the arena in 0:05" there, so it has to be over when they are up.
	assert(
		shown[1] and shown[1] <= 6 and shown[#shown] <= 1,
		`The countdown went {table.concat(shown, ", ")} on the way up`
	)
	return covered, up
end
local function standsOn(mech: any, lift: any, what: string)
	local _, low = ends(mech)
	assert(math.abs(low - (lift.CFrame.Position.Y + 3)) < 0.01, `{what} doesn't stand on its lift`)
	assert(mech.frame.UpVector.Y > 0.9999, `{what} leans on its lift`)
	local at = lift.CFrame:PointToObjectSpace((mech.frame * CFrame.new(mech.off)).Position)
	assert(
		math.abs(at.X) + mech.size.X / 2 <= 180.01 and math.abs(at.Z) + mech.size.Z / 2 <= 180.01,
		`{what} sticks out over its lift`
	)
	assert(not mech.PrimaryPart.Anchored, `{what} can't move after the ride`)
end

w = world(7)
w.yard:SetAttribute("LaneSpacing", 180)
local giant = w.drive(1, Vector3.new(1500, 1100, 0), BIG, Vector3.new(60, -40, -90))
giant.frame *= CFrame.Angles(0.5, 1, -0.7)
local over = w.drive(2, Vector3.new(20, 700, -30), Vector3.new(200, 90, 200))
local home = w.drive(3, DOCK)
w.squadOf[5] = 4
local mates = { w.drive(4, Vector3.new(-2500, 0, 0)), w.drive(5, Vector3.new(2500, 0, 300)) }
local pupil = w.drive(6, Vector3.new(0, 0, 2600))
w.players[6]:SetAttribute("Guide", "Aim")
for _, player in { 1, 2, 4, 6 } do
	w.pick(player, "Teams")
	w.queue(player)
end
w.tick()
-- Two bots go along, one of them big.
w.bots = { newMech(Vector3.new(100, 100, 100), Vector3.zero), newMech(BIG, Vector3.new(0, 30, 0)) }
w.launch()
-- Player 7 drives out too late.
local late = w.drive(7, OUT)
local stayed = { [home] = home.frame, [pupil] = pupil.frame, [late] = late.frame }
local riders = { giant, over, mates[1], mates[2] }
-- The loading screen lists the squad and the other pilots who come. A device may not have their mechs, so the server says
-- it on each of them, from the moment the screen comes up.
assert(w.yard:GetAttribute("LiftState") == "Loading")
w.tick()
for index = 1, 7 do
	local goes = index == 1 or index == 2 or index == 4 or index == 5
	assert(
		(w.players[index]:GetAttribute("Riding") == true) == goes,
		`The loading screen can't tell whether player {index} comes`
	)
end
local covered, up = ride(w, riders)
assert(covered >= 4 and covered < 5, `The loading screen stayed {covered} seconds with everything loaded`)
assert(up >= 4.5 and up < 6, `The ride up took {up} seconds`)
for index, mech in riders do
	local lift = w.lifts[index].platform
	standsOn(mech, lift, `Rider {index}`)
	assert(mech:GetAttribute("InMatch") == true)
	assert(mech:GetAttribute("Ceiling") == MIDDLE.Y + 1800, "A mech doesn't know how high it can fly")
	assert(
		(w.asked[index + (if index > 2 then 1 else 0)] - lift.CFrame.Position).Magnitude < 1,
		"The wrong place loads"
	)
end
for index, bot in w.bots do
	standsOn(bot, w.lifts[4 + index].platform, `Bot {index}`)
end
for index = 1, 6 do
	-- The ground beside a lift is as thin as 2 studs over its open lid, and from far away the lid showed through it.
	local lift = w.lifts[index]
	local lid = lift.platform.CFrame:PointToObjectSpace(lift.hatch.CFrame.Position)
	assert(math.abs(lid.X) < 1 and math.abs(lid.Z) < 1 and lid.Y < -DEPTH, "An open lid lies beside its lift")
end
assert(mates[1]:GetAttribute("Squad") == mates[2]:GetAttribute("Squad"), "Squadmates are enemies")
assert(giant:GetAttribute("Squad") ~= mates[1]:GetAttribute("Squad"), "The teams are uneven")
assert(giant:GetAttribute("Squad") == over:GetAttribute("Squad"), "The teams are uneven")
for mech, frame in stayed do
	assert(mech.frame == frame and not mech.PrimaryPart.Anchored, "The launch moved a mech that isn't going")
	assert(mech:GetAttribute("InMatch") == nil)
end
assert(next(w.docked) == nil, "Someone was sent home from the yard")
-- The next break starts with nobody on the way.
w.command("end")
w.tick()
w.command("end")
w.tick(4 * 11)
assert(w.state:GetAttribute("Phase") == "Break")
for index = 1, 7 do
	assert(w.players[index]:GetAttribute("Riding") == nil, `Player {index} still counts as on the way up`)
end

-- A slow device gets more time, and all lifts still come up together. One that never gets there holds nobody up for long.
for _, slow in { { 6, 7, 8 }, { 500, 9, 9.6 } } do
	w = world(2)
	w.slow = { slow[1] }
	local both = { w.drive(1, OUT), w.drive(2, Vector3.new(0, 0, -3000)) }
	w.queue(1)
	w.queue(2)
	w.tick()
	w.launch()
	covered, up = ride(w, both)
	assert(covered >= slow[2] - 1 and covered <= slow[3], `The loading screen stayed {covered} seconds`)
	assert(up < 6 and w.yard:GetAttribute("LiftState") == "Raised")
end

-- A mech that is still parked in its dock goes too. Justin's FIGHT button can be pressed anywhere.
w = world(2)
local parked = w.drive(1, DOCK, BIG, Vector3.new(-20, 10, 50))
local far = w.drive(2, OUT)
local run = coroutine.create(function()
	w.arena.launch(w.yard, {
		{ airlock = w.airlocks[1], riders = { { model = parked } } },
		{ airlock = w.airlocks[1], riders = { { model = far } } },
	}, noop)
end)
repeat
	local ok, problem = coroutine.resume(run)
	assert(ok, problem)
until coroutine.status(run) == "dead"
standsOn(parked, w.lifts[1].platform, "A mech from its dock")
standsOn(far, w.lifts[2].platform, "A mech from the yard")

-- Someone leaves the game right after the launch starts. Their mech stays gone, and the others still come up.
w = world(2)
local gone, stays = w.drive(1, OUT), w.drive(2, Vector3.new(0, 0, -3000))
w.bots = { newMech(Vector3.new(100, 100, 100), Vector3.zero) }
w.queue(1)
w.queue(2)
w.tick()
w.launch()
gone.Parent = nil
ride(w, { stays })
assert(gone.Parent == nil, "The mech of a player who left came back")
assert(w.bots[1].Parent == "Mechs" and w.yard:GetAttribute("LiftState") == "Raised")

-- Every player on a full server at once, side by side.
w = world(32, 2)
local all = {}
for index = 1, 32 do
	all[index] = w.drive(index, Vector3.new(-3000 + index * 180, 0, 900), Vector3.new(170, 330, 170))
	w.queue(index)
end
w.tick()
assert(w.state:GetAttribute("Players") == 32)
w.launch()
ride(w, all)
for index, mech in all do
	standsOn(mech, w.lifts[index].platform, `Player {index} of 32`)
end

-- After the match, the ground gets put back one lift at a time as well.
assert(w.placed == 32)
run = coroutine.create(w.arena.reset)
repeat
	local before = w.placed
	local ok, problem = coroutine.resume(run, w.yard)
	assert(ok, problem)
	assert(before - w.placed <= 1, "Several lifts left the arena at once")
until coroutine.status(run) == "dead"
assert(w.placed == 0 and w.yard:GetAttribute("LiftState") == "Ready")

-- A launch that breaks sends the mechs home, so the next break can start.
w = world(2)
w.breaks = true
local mech = w.drive(1, OUT)
w.drive(2, Vector3.new(0, 0, -3000))
w.queue(1)
w.queue(2)
w.tick()
w.launch()
while w.frame() do
end
w.tick()
assert(w.docked[w.players[1]] and not mech.PrimaryPart.Anchored)
assert(w.yard:GetAttribute("LiftState") == "Ready", "The loading screen stays after a launch that broke")
assert(w.cleared == #w.walls, "Walls stay in the arena after a launch that broke")
-- A rider resets on the lift ride, takes the queue out and presses FIGHT again. That press is for the next match, so the
-- end of the ride must not take it back. DESIGN.md: one press on FIGHT queues, and nobody is queued again without a press.
w = world(2)
w.squadOf[2], w.squadOf[1] = 1, 1
w.drive(1, DOCK)
w.drive(2, DOCK)
w.queue(1)
w.tick()
w.launch()
w.reset(1)
w.leave(1)
assert(w.queue(1), "A pilot who reset on the lift can't queue again")
while w.frame() do
end
assert(w.isQueued(1), "The end of the ride dropped a new press on FIGHT without a word")
assert(not w.isQueued(2), "A rider is still queued after going up")

-- Without servers of their own, matches of both modes take turns on one server, and whoever waited longest goes first.
w = world(3)
for player = 1, 3 do
	w.drive(player, DOCK)
end
w.pick(1, "Solo")
w.pick(2, "Teams")
w.pick(3, "Solo")
w.queue(1)
w.queue(2)
w.queue(3)
w.tick()
assert(w.state:GetAttribute("Mode") == "Solo" and w.state:GetAttribute("Players") == 2)
w.launch()
w.tick()
assert(w.players[1]:GetAttribute("Side") ~= w.players[3]:GetAttribute("Side"), "Two share a side in Solo")
assert(w.players[2]:GetAttribute("Riding") == nil and w.isQueued(2), "A Teams player went into a Solo match")
assert(w.players[2]:GetAttribute("QueueProblem") == "A Solo match goes first")

print(
	"ok: FIGHT queues, whoever is queued is seated just before the launch and rides up on a lift, and bots fill the match"
)

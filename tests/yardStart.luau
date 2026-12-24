-- The start of a match from the hangar with a yard, with the real queue, match loop and lift ride. Justin decided on
-- 2026-12-24: "what if we removed the ready up thing and just have a fight button that will queue players up for a match".
-- Roblox and the world are stand-ins. The sizes are from docs/maps/giant-bay.md: the yard reaches 3,202 studs
-- from the hangar's middle, its stage 330, the lifts go 352 deep, and the biggest mech is 330 studs in every direction.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local StarterKit = require("../src/shared/StarterKit")

local MIDDLE, YARD, STAGE, DEPTH = Vector3.new(0, 0, 7500), 3202, 330, 352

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
	ring:SetAttribute("StageRadius", STAGE)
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
	local hatches: { any } = {}
	local lifts: { any } = {}
	-- What runs beside the match loop. Each waits on every frame, so the test can look at things meanwhile.
	local threads: { thread } = {}
	local made: any = { breaks = false, bots = {}, cantBoard = {} }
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
				Brackets = require("../src/shared/Brackets"),
				BuildRules = require("../src/shared/BuildRules"),
				MechLayout = require("../src/shared/MechLayout"),
				DockPlan = require("../src/shared/DockPlan"),
				FriendBonus = require("../src/shared/FriendBonus"),
				Levels = require("../src/shared/Levels"),
				MechSize = require("../src/shared/MechSize"),
				Rewards = require("../src/shared/Rewards"),
				Scoreboard = require("../src/shared/Scoreboard"),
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
					return 0.25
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
		workspace = object(),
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
				coroutine.yield()
				return seconds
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

	modules.Hatch = {
		open = function(floor, wide)
			if made.breaks and #hatches == 1 then
				error("The second hatch broke")
			end
			local hatch = { floor = floor, wide = wide, isOpen = true }
			table.insert(hatches, hatch)
			return hatch
		end,
		close = function(hatch)
			hatch.isOpen = false
		end,
	}
	modules.LiftSites = {
		find = function()
			local sites = {}
			for index = 1, 32 do
				sites[index] = CFrame.new(-8100, 20, -4000)
					* CFrame.Angles(0, index * math.pi / 16, 0)
					* CFrame.new(0, 0, 5000)
			end
			return sites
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
		remove = noop,
		place = function(_, lift, site)
			lift.platform.CFrame, lift.hatch.CFrame = site, site
			lift.platform:SetAttribute("Home", site)
			lift.hatch:SetAttribute("Home", site)
		end,
	}
	modules.BotSquads = setmetatable({
		list = function()
			return {}
		end,
		-- Bots wait out of sight, 300 studs under one of the places. What the test puts into `bots` goes along.
		board = function(count)
			made.asked = count
			local squads = {}
			for index, mech in made.bots do
				mech.frame = CFrame.new(MIDDLE + Vector3.new(0, -300, 2300))
				squads[index] = { airlock = places[1], mechs = { mech } }
			end
			return squads
		end,
		arrived = function()
			return 0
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
			if made.cantBoard[player] then
				return false
			end
			if not mechs[player] then
				local mech = newMech(Vector3.new(100, 100, 100), Vector3.zero)
				mech.frame = CFrame.new(MIDDLE + Vector3.new(0, mech:GetAttribute("Height") + 2, 4170))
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
		regroup = function()
			return {}
		end,
	}
	modules.MechHealth = setmetatable({ YARD = "Yard" }, { __index = nothing })
	for _, name in { "ArenaRotation", "Funnels", "MoveGuard", "ClanHall", "Showcase", "Scavenging", "ServerBoosts" } do
		modules[name] = nothing
	end
	modules.FriendsHere = nothing
	for _, name in { "ReadyCheck", "SpawnPlan", "ArenaLaunch", "BotPlan", "Standings", "MatchClock", "Fights", "Queue" } do
		modules[name] = load(name)
	end
	modules.MatchPay, modules.Match = load("MatchPay"), nil
	modules.Match = load("Match")
	modules.ArenaLaunch.reset(yard)
	modules.ArenaLaunch.survey(yard)

	for index = 1, count do
		players[index] = object({ UserId = index, DisplayName = `Player{index}`, Parent = true })
	end
	local server = coroutine.create(function()
		modules.Match.run(yard, needed or 40, 1)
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
		local height = mech:GetAttribute("Height") + 2
		mech.frame = CFrame.new(MIDDLE + at + Vector3.yAxis * height)
		mech:SetAttribute("Practice", if Vector3.new(at.X, 0, at.Z).Magnitude < YARD then "Yard" else nil)
		return mech
	end
	function made.queue(player: number): (boolean, string?)
		return modules.Queue.join(players[player])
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
	function made.launch()
		modules.Match.command("start")
		made.tick()
		assert(published:GetAttribute("Phase") == "Launch", "The match didn't launch")
	end
	made.players, made.docked, made.squadOf, made.hatches, made.lifts = players, docked, squadOf, hatches, lifts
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

-- One press queues the squad, and pressing again takes only that player out. Whoever can't come stays out.
w.squadOf[2], w.squadOf[3] = 1, 1
w.players[3]:SetAttribute("Guide", "Break")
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
w.command("skip")
w.tick()
assert(w.state:GetAttribute("Phase") == "Break" and w.asked == nil, "Bots started a match alone")
assert(w.isQueued(1) and w.players[1]:GetAttribute("QueueProblem") ~= nil)
-- The next try gets them in, on foot. A match has 16 mechs, and only a few bots are built at once at the launch.
w.cantBoard[w.players[1]] = nil
w.command("skip")
w.tick()
assert(w.state:GetAttribute("Phase") == "Launch")
while w.frame() do
end
assert(not w.isQueued(1) and w.players[1]:GetAttribute("QueueProblem") == nil, "Still queued after going up")
assert(w.asked >= 1 and w.asked <= 2, `The launch asked for {w.asked} bots that weren't built yet`)

-- After a long wait, the bots are built and fill the match up to 16 mechs.
w = world(2, 2)
w.setBots(nil)
w.tick(400)
w.queue(1)
w.tick()
assert(w.state:GetAttribute("Players") == 1 and w.state:GetAttribute("Bots") == 15)
w.command("skip")
w.tick()
assert(w.asked == 15, `{w.asked} bots`)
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

-- The ride. Player 1 has the biggest mech, lopsided, high up in the air and tilted. Player 2 hovers over the stage. Player 3 is in
-- the dock. Players 4 and 5 are one squad on both sides of the yard. Player 6 isn't out of the first fight.
w = world(7)
w.yard:SetAttribute("LaneSpacing", 180)
local BIG = Vector3.new(330, 330, 330)
local giant = w.drive(1, Vector3.new(1500, 1100, 0), BIG, Vector3.new(60, -40, -90))
giant.frame *= CFrame.Angles(0.5, 1, -0.7)
local over = w.drive(2, Vector3.new(20, 700, -30), Vector3.new(200, 90, 200))
local home = w.drive(3, DOCK)
w.squadOf[5] = 4
local mates = { w.drive(4, Vector3.new(-2500, 0, 0)), w.drive(5, Vector3.new(2500, 0, 300)) }
local pupil = w.drive(6, Vector3.new(0, 0, 2600))
w.players[6]:SetAttribute("Guide", "Aim")
for _, player in { 1, 2, 4, 6 } do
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

assert(#w.hatches == #riders, `{#w.hatches} hatches for {#riders} mechs`)
-- All of them go down through the floor where they are, upright, and nobody jumps to the arena while others could see it.
local stood: { [any]: any } = {}
local last: { [any]: any } = {}
local arrived: { [any]: boolean } = {}
while w.frame() do
	for _, bot in w.bots do
		local above = bot.frame.Position - MIDDLE
		assert(Vector3.new(above.X, 0, above.Z).Magnitude > YARD, "A bot is under the yard while the mechs sink")
	end
	for _, mech in riders do
		local high, low = ends(mech)
		local before = last[mech]
		local moved = if before then (mech.frame.Position - before).Magnitude else 0
		last[mech] = mech.frame.Position
		if not arrived[mech] and moved > 2000 then
			arrived[mech] = true
			assert(stood[mech] and stood[mech].wasUnder, "A mech left for the arena before it was under the floor")
		elseif not arrived[mech] and math.abs(low - 2) < 0.01 and mech.frame.UpVector.Y > 0.9999 then
			local middle = (mech.frame * CFrame.new(mech.off)).Position
			stood[mech] = stood[mech] or { at = mech.frame.Position, middle = middle, wasUnder = false }
		elseif not arrived[mech] and high < 0 then
			stood[mech].wasUnder = true
			local aside = (mech.frame.Position - stood[mech].at) * Vector3.new(1, 0, 1)
			assert(aside.Magnitude < 0.01, "A mech slides aside while it sinks")
		end
	end
end
for index, mech in riders do
	assert(arrived[mech], `Rider {index} never got to the arena`)
	assert(not mech.PrimaryPart.Anchored, `Rider {index} can't move after the ride`)
	assert(mech:GetAttribute("InMatch") == true)
	-- It stands on its lift, all of it.
	local lift = w.lifts[if index > 3 then 3 else index].platform
	local _, low = ends(mech)
	assert(math.abs(low - (lift.CFrame.Position.Y + 3 + 2)) < 0.01, `Rider {index} doesn't stand on its lift`)
	local at = lift.CFrame:PointToObjectSpace((mech.frame * CFrame.new(mech.off)).Position)
	assert(math.abs(at.X) + mech.size.X / 2 <= 180.01 and math.abs(at.Z) + mech.size.Z / 2 <= 180.01)
	-- Each hatch was under the middle of its mech and wide enough for it at any turn, and is gone.
	local hatch = w.hatches[index]
	assert(
		math.abs(hatch.floor.Y) < 0.01 and not hatch.isOpen,
		`The hatch of rider {index} isn't on the floor or stayed open`
	)
	local beside = (hatch.floor - stood[mech].middle) * Vector3.new(1, 0, 1)
	assert(beside.Magnitude < 0.01, `The hatch of rider {index} isn't under its middle`)
	assert(hatch.wide >= math.sqrt(mech.size.X ^ 2 + mech.size.Z ^ 2), `Rider {index} doesn't fit through its hatch`)
end
assert(
	(stood[giant].at - MIDDLE - Vector3.new(1500, 0, 0)).Magnitude < 210,
	"The biggest mech didn't go down where it was"
)
for index, bot in w.bots do
	local lift = w.lifts[3 + index].platform
	local high, low = ends(bot)
	assert(
		math.abs(low - (lift.CFrame.Position.Y + 3 + 2)) < 0.01 and high > low,
		`Bot {index} doesn't stand on its lift`
	)
end
local fromStage = (w.hatches[2].floor - MIDDLE).Magnitude - w.hatches[2].wide / 2
assert(fromStage >= STAGE - 0.01, `A hatch opened {fromStage} studs from the middle, on the stage`)
assert((mates[1].frame.Position - mates[2].frame.Position).Magnitude < 181, "Squadmates came up apart")
for mech, frame in stayed do
	assert(mech.frame == frame and not mech.PrimaryPart.Anchored, "The launch moved a mech that isn't going")
	assert(mech:GetAttribute("InMatch") == nil)
end
assert(next(w.docked) == nil, "Someone was sent home from the yard")

-- Every player on a full server at once, side by side.
w = world(32, 2)
for index = 1, 32 do
	w.drive(index, Vector3.new(-3000 + index * 180, 0, 900), Vector3.new(170, 330, 170))
	w.queue(index)
end
w.tick()
assert(w.state:GetAttribute("Players") == 32)
w.launch()
while w.frame() do
end
assert(w.yard:GetAttribute("LiftState") == "Raised" and #w.hatches == 32)

-- A launch that breaks leaves no hatch open, and sends the mechs home so the next break can start.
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
assert(#w.hatches == 1)
for _, hatch in w.hatches do
	assert(not hatch.isOpen, "A hatch stayed open")
end
print(
	"ok: FIGHT queues, whoever is queued rides down from where their mech is onto a lift, and bots fill the match unseen"
)

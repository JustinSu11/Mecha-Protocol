-- A server with stand-ins for Roblox, to run the game's real modules in Lune. Time only passes when a test says so.
-- `lune run check` also runs this file on its own, which does nothing.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local StandIns = {}

-- What a DataStore hands back: the same data as JSON.
function StandIns.copy(value: any): any
	return if value == nil then nil else serde.decode("json", serde.encode("json", value))
end

local function nothing() end

-- A module that a test doesn't care about: every function of it does nothing.
function StandIns.silent(): any
	return setmetatable({}, {
		__index = function()
			return nothing
		end,
	})
end

local function signal(): any
	local handlers: { (...any) -> () } = {}
	local function connect(_: any, handler: (...any) -> ())
		table.insert(handlers, handler)
		return { Disconnect = nothing }
	end
	return { Connect = connect, Once = connect, handlers = handlers }
end

-- `stubs` maps a module path, such as "server/Docks", to what stands in for it. Every other module is the real one.
function StandIns.server(stubs: { [string]: any }): any
	local world: any = {
		-- What Instance.new made and put in ReplicatedStorage, by name.
		made = {},
		warnings = {},
		-- Errors in threads the game started by itself.
		errors = {},
		stored = {},
		prompts = {},
		now = 1800000000,
	}
	local sleepers: { { at: number, thread: thread } } = {}

	local function resume(thread: thread, ...: any)
		local ok, problem = coroutine.resume(thread, ...)
		if not ok then
			table.insert(world.errors, `{problem}\n{debug.traceback(thread)}`)
		end
	end
	local function spawn(run: any, ...: any)
		resume(coroutine.create(run), ...)
	end
	local function sleep(seconds: number?): number
		local since = world.now
		table.insert(sleepers, { at = since + math.max(seconds or 0, 0.03), thread = coroutine.running() })
		coroutine.yield()
		return world.now - since
	end
	local function delay(seconds: number, run: any, ...: any)
		local args = table.pack(...)
		local thread = coroutine.create(function()
			run(table.unpack(args, 1, args.n))
		end)
		table.insert(sleepers, { at = world.now + seconds, thread = thread })
	end
	function world.pass(seconds: number)
		local goal = world.now + seconds
		while true do
			local first: number? = nil
			for index, sleeper in sleepers do
				if sleeper.at <= goal and (not first or sleeper.at < sleepers[first].at) then
					first = index
				end
			end
			if not first then
				break
			end
			local sleeper = table.remove(sleepers, first) :: any
			world.now = math.max(world.now, sleeper.at)
			resume(sleeper.thread)
		end
		world.now = goal
	end

	-- Stops everything that waits, such as the autosave, so that moving the clock stays cheap.
	function world.stopLoops()
		table.clear(sleepers)
	end

	-- Stand-ins for the instances the server makes itself, such as remotes.
	local replicated: any
	local function instance(class: string): any
		local own: any = { ClassName = class, Name = class, attributes = {}, sent = {} }
		own.OnServerEvent, own.Event = signal(), signal()
		function own:SetAttribute(name: string, value: any)
			self.attributes[name] = value
		end
		function own:GetAttribute(name: string): any
			return self.attributes[name]
		end
		function own:IsA(asked: string): boolean
			return asked == class
		end
		function own:FireClient(...)
			table.insert(self.sent, table.pack(...))
		end
		own.FireAllClients = own.FireClient
		function own:SetTeleportData(data: any)
			self.teleportData = StandIns.copy(data)
		end
		-- Parent is kept apart, so that putting it somewhere is noticed.
		return setmetatable({}, {
			__index = own,
			__newindex = function(_, key: string, value: any)
				if key == "Parent" and value == replicated then
					world.made[own.Name] = own
				end
				own[key] = value
			end,
		})
	end

	local players: { [number]: any } = {}
	local Players: any = { PlayerAdded = signal(), PlayerRemoving = signal() }
	function Players:GetPlayers(): { any }
		local list = {}
		for _, player in players do
			table.insert(list, player)
		end
		table.sort(list, function(a, b)
			return a.UserId < b.UserId
		end)
		return list
	end
	function Players:GetPlayerByUserId(id: number): any
		return players[id]
	end
	-- `data` is what GetJoinData returns, for a player who comes from another server. Its `follows` is the friend they
	-- joined after.
	function world.join(userId: number, data: any?): any
		local attributes: { [string]: any } = {}
		local player: any = { UserId = userId, Name = `Pilot{userId}`, DisplayName = `Pilot{userId}`, Parent = Players }
		player.isInstance = true
		player.FollowUserId = if data then data.follows or 0 else 0
		function player:GetJoinData(): any
			return data or {}
		end
		function player:GetAttribute(name: string): any
			return attributes[name]
		end
		function player:SetAttribute(name: string, value: any)
			attributes[name] = value
		end
		function player:IsA(class: string): boolean
			return class == "Player"
		end
		function player:Kick(message: string?)
			self.kicked = message or true
		end
		function player:IsFriendsWithAsync(): boolean
			return true
		end
		function player:FindFirstChild(): any
			return nil
		end
		players[userId] = player
		for _, handler in Players.PlayerAdded.handlers do
			spawn(handler, player)
		end
		return player
	end
	function world.leave(player: any)
		player.Parent = nil
		players[player.UserId] = nil
		for _, handler in Players.PlayerRemoving.handlers do
			spawn(handler, player)
		end
	end

	local stores: { [string]: any } = {}
	local function store(name: string): any
		if stores[name] then
			return stores[name]
		end
		local data: { [string]: any } = {}
		world.stored[name] = data
		stores[name] = {
			GetAsync = function(_, key: string)
				return StandIns.copy(data[key])
			end,
			SetAsync = function(_, key: string, value: any)
				data[key] = StandIns.copy(value)
			end,
			RemoveAsync = function(_, key: string)
				data[key] = nil
			end,
			UpdateAsync = function(_, key: string, change: (any) -> any)
				local value = change(StandIns.copy(data[key]))
				if value ~= nil then
					data[key] = StandIns.copy(value)
				end
				return value
			end,
		}
		return stores[name]
	end

	local looks = {
		FindFirstChild = function(_, name: string)
			return name
		end,
	}
	-- Attributes of ReplicatedStorage.
	local shared: { [string]: any } = {}
	replicated = {
		Shared = setmetatable({ path = "shared" }, {
			__index = function(_, name: string)
				return { path = `shared/{name}` }
			end,
		}),
		FindFirstChild = function(_, name: string)
			return if name == "LookModels" then looks else world.made[name]
		end,
		SetAttribute = function(_, name: string, value: any)
			shared[name] = value
		end,
		GetAttribute = function(_, name: string): any
			return shared[name]
		end,
	}
	local services: { [string]: any } = {
		Players = Players,
		ReplicatedStorage = replicated,
		RunService = {
			IsStudio = function()
				return false
			end,
			Heartbeat = signal(),
			Stepped = signal(),
		},
		DataStoreService = {
			GetDataStore = function(_, name: string)
				return store(name)
			end,
		},
		MarketplaceService = {
			PromptProductPurchaseFinished = signal(),
			PromptProductPurchase = function(_, player: any, id: number)
				table.insert(world.prompts, { player = player, id = id })
			end,
		},
		PolicyService = {
			GetPolicyInfoForPlayerAsync = function()
				return { ArePaidRandomItemsRestricted = false }
			end,
		},
		ProximityPromptService = { PromptTriggered = signal() },
		Debris = { AddItem = nothing },
	}
	world.services = services

	local environment: any
	local loaded: { [string]: any } = {}
	-- A module path, for `script.Parent.Name`.
	local function place(path: string): any
		return setmetatable({ path = path }, {
			__index = function(_, name: string)
				if name == "Parent" then
					return place(string.match(path, "^(.*)/[^/]+$") or "")
				end
				return place(`{path}/{name}`)
			end,
		})
	end
	function world.load(path: string): any
		if stubs[path] ~= nil then
			return stubs[path]
		end
		if loaded[path] == nil then
			local file = `src/{path}.luau`
			local own = table.clone(environment)
			own.script = place(path)
			own.require = function(asked: any): any
				if type(asked) ~= "string" then
					return world.load(asked.path)
				end
				local folder = string.match(path, "^(.*)/") :: string
				return world.load(`{folder}/{string.sub(asked, 3)}`)
			end
			local run = luau.load(fs.readFile(file), { debugName = file, environment = own, injectGlobals = true })
			loaded[path] = run()
		end
		return loaded[path]
	end

	local seeds = 0
	environment = {
		game = {
			JobId = "one",
			GetService = function(_, name: string)
				return assert(services[name], `No stand-in for {name}`)
			end,
			BindToClose = nothing,
		},
		workspace = {
			GetAttribute = nothing,
			SetAttribute = nothing,
			GetServerTimeNow = function()
				return world.now
			end,
			Gravity = 196.2,
		},
		task = {
			spawn = spawn,
			delay = delay,
			defer = function(run: any, ...: any)
				delay(0, run, ...)
			end,
			wait = sleep,
		},
		os = {
			time = function(t: any)
				return if t then os.time(t) else math.floor(world.now)
			end,
			clock = function()
				return world.now
			end,
			date = os.date,
		},
		time = function()
			return world.now
		end,
		warn = function(...)
			local words = {}
			for index, word in { ... } do
				words[index] = tostring(word)
			end
			table.insert(world.warnings, table.concat(words, " "))
		end,
		typeof = function(value: any): string
			if type(value) == "table" and rawget(value, "isInstance") then
				return "Instance"
			end
			return typeof(value)
		end,
		Instance = { new = instance },
		Random = {
			new = function(seed: number?)
				seeds += 1
				local state = (seed or seeds) % 2147483646 + 1
				local function number(): number
					state = state * 48271 % 2147483647
					return (state - 1) / 2147483646
				end
				return {
					NextNumber = number,
					NextInteger = function(_, low: number, high: number)
						return low + math.floor(number() * (high - low + 1))
					end,
				}
			end,
		},
		Enum = setmetatable({}, {
			__index = function(_, kind: string)
				return setmetatable({}, {
					__index = function(_, name: string)
						return `{kind}.{name}`
					end,
				})
			end,
		}),
		Vector3 = roblox.Vector3,
		CFrame = roblox.CFrame,
		Color3 = roblox.Color3,
	}
	-- For tests of several servers, which differ in these.
	world.game, world.workspace, world.wait = environment.game, environment.workspace, sleep
	return world
end

return StandIns

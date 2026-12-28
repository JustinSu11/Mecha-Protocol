-- With streaming on, a mech that goes far away leaves this device's world, and later the same instance comes back, with
-- whatever was connected to it. It looks and reacts the same after the tenth time as after the first. Runs the real
-- client modules that watch each mech.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- Every listener that is connected to anything right now.
local connected = 0
local function signal()
	local list: { (...any) -> () } = {}
	return {
		Connect = function(_, run)
			table.insert(list, run)
			connected += 1
			local on = true
			return {
				Disconnect = function()
					if on then
						on = false
						connected -= 1
						table.remove(list, table.find(list, run))
					end
				end,
			}
		end,
		fire = function(...)
			for _, run in table.clone(list) do
				run(...)
			end
		end,
	}
end
local function folder()
	local kids: { any } = {}
	return {
		kids = kids,
		FindFirstChild = function() end,
		ChildAdded = signal(),
		ChildRemoved = signal(),
		GetChildren = function()
			return table.clone(kids)
		end,
	}
end
local mechs, leaving = folder(), folder()

-- Another player's mech in a fight.
local attributes: { [string]: any } = { Shield = 100, Armed = true }
local changes: { [string]: any } = {}
local function changed(name: string)
	changes[name] = changes[name] or signal()
	return changes[name]
end
local mech: any = {
	Name = "222",
	PrimaryPart = { CFrame = CFrame.new() },
	ChildAdded = signal(),
	GetChildren = function()
		return {}
	end,
	ChildRemoved = signal(),
	DescendantAdded = signal(),
	AncestryChanged = signal(),
	IsA = function()
		return true
	end,
	GetAttribute = function(_, name: string)
		return attributes[name]
	end,
	GetAttributeChangedSignal = function(_, name: string)
		return changed(name)
	end,
	GetPropertyChangedSignal = function(_, name: string)
		return changed(`property {name}`)
	end,
	GetBoundingBox = function()
		return CFrame.new(), Vector3.new(100, 100, 100)
	end,
	GetDescendants = function()
		return {}
	end,
	FindFirstChild = function() end,
}

local bubbles: { [any]: boolean } = {}
local arrivals = 0
local modules: { [string]: any } = {
	Barrel = {},
	Bubble = {
		width = function()
			return 150
		end,
	},
	Parts = { list = {} },
	Round = { keep = function() end },
	BlueprintShow = {},
	Bursts = {},
	EffectMeshes = { start = function() end, copy = function() end },
	Honeycombs = {
		shatter = function(_, bubble)
			bubble:Destroy()
		end,
	},
	MechLooks = {
		-- Asked once for each arrival show.
		piecesOf = function()
			arrivals += 1
			return nil
		end,
	},
}
local player = {
	UserId = 1,
	GetAttribute = function() end,
	GetAttributeChangedSignal = function()
		return signal()
	end,
}
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	ReplicatedStorage = {
		WaitForChild = function()
			return {
				WaitForChild = function(_, name: string)
					return name
				end,
			}
		end,
	},
	GuiService = { ReducedMotionEnabled = false },
	RunService = { PreRender = signal() },
	UserInputService = {},
}
local function load(name: string): any
	return luau.load(fs.readFile(`src/client/{name}.luau`), {
		debugName = name,
		environment = setmetatable({
			game = {
				GetService = function(_, service: string)
					return services[service]
				end,
			},
			workspace = {
				WaitForChild = function(_, child: string)
					return if child == "Mechs" then mechs else leaving
				end,
			},
			script = {
				Parent = {
					WaitForChild = function(_, module: string)
						return module
					end,
				},
			},
			require = function(module: string)
				if not modules[module] then
					modules[module] = if fs.isFile(`src/client/{module}.luau`)
						then load(module)
						else require(`../src/shared/{module}`) :: any
				end
				return modules[module]
			end,
			task = {
				defer = function(run)
					run()
				end,
			},
			Instance = {
				new = function(class: string)
					local item: any = {}
					function item.Destroy()
						bubbles[item] = nil
					end
					if class == "Part" then
						bubbles[item] = true
					end
					return item
				end,
			},
			Random = {
				new = function()
					return {}
				end,
			},
			CFrame = CFrame,
			Vector3 = Vector3,
			Color3 = roblox.Color3,
			Enum = roblox.Enum,
		}, { __index = getfenv() }),
	})()
end

for _, name in { "Shields", "Cloaks", "LookShows" } do
	load(name).start()
end

local function arrive()
	table.insert(mechs.kids, mech)
	mech.Parent = mechs
	mech.ChildAdded.fire()
	mechs.ChildAdded.fire(mech)
end
-- Gone without a word from the mech itself: Roblox drops what is still queued for a listener that is disconnected.
local function leave()
	table.clear(mechs.kids)
	mech.Parent = nil
	mechs.ChildRemoved.fire(mech)
end
local function count(): number
	local found = 0
	for _ in bubbles do
		found += 1
	end
	return found
end

arrive()
local first = connected
assert(count() == 1, `{count()} shield bubbles on a mech that arrived`)
for turn = 1, 10 do
	leave()
	assert(count() == 0, "a shield bubble stays behind without its mech")
	arrive()
	assert(count() == 1, `{count()} shield bubbles after the mech came back {turn} times`)
	assert(connected == first, `{connected} listeners after the mech came back {turn} times, and {first} at first`)
end

attributes.RisesTo, attributes.Height = Vector3.new(0, 100, 0), 40
arrivals = 0
changed("RisesTo").fire()
assert(arrivals == 1, `the arrival show plays {arrivals} times`)

-- It reacts to what happens to it as before.
attributes.Shield = 0
changed("Shield").fire()
assert(count() == 0, "a broken shield still shows its bubble")

print("ok: a mech that streams out and back is watched once")

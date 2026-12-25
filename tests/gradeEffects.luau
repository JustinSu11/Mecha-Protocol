--!strict
-- Fires whole volleys at the client's code for the hits that a part has of its own and for the rings on the dome.
-- Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local ShotFx = require("../src/shared/ShotFx")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- Fast guns would fill the screen otherwise.
local MOST = 12

local function nothing() end
-- What waits for its time, and everything that was made and not destroyed yet.
local waiting: { { at: number, run: () -> () } } = {}
local now = 0
local there: { [any]: string } = {}
local function new(class: string): any
	local made: any = { Name = class }
	there[made] = class
	function made:Destroy()
		there[self] = nil
	end
	return made
end
local function count(class: string): number
	local total = 0
	for _, each in there do
		total += if each == class then 1 else 0
	end
	return total
end

-- A gun's own hit effect, as it is in Studio.
local own = {
	Name = "Impact",
	FindFirstChildWhichIsA = nothing,
	Clone = function()
		local made = new("Impact")
		function made.IsA(_, class)
			return class == "Attachment"
		end
		function made.GetDescendants()
			return {}
		end
		return made
	end,
}
local function folder(children: { [string]: any }): any
	return {
		WaitForChild = function(_, name)
			return children[name]
		end,
		FindFirstChild = function(_, name)
			return children[name]
		end,
	}
end
local signal = { Connect = nothing }
local shots: ((any) -> ())? = nil
local services: { [string]: any } = {
	GuiService = { ReducedMotionEnabled = false },
	UserInputService = {},
	RunService = { PreRender = signal },
	TweenService = {
		Create = function()
			return { Play = nothing }
		end,
	},
	ReplicatedStorage = folder({
		Shared = {
			WaitForChild = function(_, name)
				return name
			end,
		},
		GradeEffects = folder({ Parts = folder({ JunkCannon = folder({ Impact = own }) }) }),
		Shots = {
			IsA = function()
				return true
			end,
			OnClientEvent = {
				Connect = function(_, run)
					shots = run
				end,
			},
		},
	}),
}
local surface: any = nil
local stubs: { [string]: any } = {
	Barrel = {},
	Bursts = {
		isOwn = function(gun)
			return gun.isOwn == true
		end,
	},
	LightningDragon = {},
	Missiles = { listen = nothing },
	Shells = {},
	Shields = {
		struck = function()
			return nil, true
		end,
	},
	Showpieces = {},
	Stomp = { listen = nothing },
	WakeMotion = {},
	WorkingParts = {},
}
local constructor = { new = nothing, fromRGB = nothing, fromScale = nothing }
local GradeEffects = luau.load(fs.readFile("src/client/GradeEffects.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name)
			return stubs[name] or (require)(`../src/shared/{name}`)
		end,
		workspace = {
			CurrentCamera = { CFrame = CFrame.new(0, 50, 0) },
			WaitForChild = function()
				return {
					ChildAdded = signal,
					ChildRemoved = signal,
					GetChildren = function()
						return {}
					end,
				}
			end,
			Raycast = function()
				return surface
			end,
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Instance = { new = new },
		Enum = roblox.Enum,
		CFrame = CFrame,
		Vector3 = Vector3,
		Vector2 = constructor,
		UDim = constructor,
		UDim2 = constructor,
		Color3 = constructor,
		TweenInfo = constructor,
		NumberSequence = constructor,
		os = {
			clock = function()
				return now
			end,
		},
		task = {
			spawn = function(run)
				coroutine.wrap(run)()
			end,
			delay = function(seconds, run, ...)
				local given = { ... }
				table.insert(waiting, {
					at = now + seconds,
					run = function()
						run(table.unpack(given))
					end,
				})
			end,
			wait = function(seconds)
				local thread = coroutine.running()
				table.insert(waiting, {
					at = now + seconds,
					run = function()
						local ok, problem = coroutine.resume(thread)
						assert(ok, problem)
					end,
				})
				coroutine.yield()
			end,
		},
	},
})()
coroutine.wrap(GradeEffects.start)()
assert(shots, "It doesn't listen for shots")

-- Lets this many seconds go by, and returns the most things of `class` that were there at once.
local function pass(seconds: number, class: string): number
	local most, till = 0, now + seconds
	while now < till do
		now += 0.01
		for index = #waiting, 1, -1 do
			if waiting[index].at <= now then
				table.remove(waiting, index).run()
			end
		end
		most = math.max(most, count(class))
	end
	return most
end

local FROM, TO = Vector3.zero, Vector3.new(0, 0, -300)
local function volley(id: string, times: number)
	local message = {}
	for _ = 1, times do
		local gun = { Name = id, Position = FROM, GetAttribute = nothing }
		table.insert(message, { gun = gun, from = FROM, to = TO })
	end
	assert(shots)(message)
end
assert(ShotFx.flight("JunkCannon", 300) > 0)

-- All shots of a volley are fired before the first one lands. On 2026-12-24 each of them got an effect of its own then.
surface = {
	Instance = { Name = "Panel", Parent = { Name = "Dome" } },
	Position = TO,
	Normal = Vector3.zAxis,
}
for _ = 1, 3 do
	volley("JunkMachineGun", 40)
	local rings = pass(3, "Part")
	assert(rings == MOST, `{rings} rings on the dome at once`)
	assert(count("Part") == 0, "A ring stays")
end
surface = { Instance = { Name = "Wall", Parent = { Name = "Map" } }, Position = TO, Normal = Vector3.zAxis }
for _ = 1, 3 do
	volley("JunkCannon", 40)
	local hits = pass(3, "Impact")
	assert(hits == MOST, `{hits} hits with an effect of their own at once`)
	assert(count("Impact") == 0, "A hit stays")
end
-- One shot alone shows, too.
volley("JunkCannon", 1)
assert(pass(3, "Impact") == 1)

-- Guns reach up to 3,000 studs. A player sees their own hits there, and those of others only up to 1,500.
for _, isOwn in { true, false } do
	local far = Vector3.new(0, 0, -2800)
	surface = { Instance = { Name = "Wall", Parent = { Name = "Map" } }, Position = far, Normal = Vector3.zAxis }
	local gun = { Name = "JunkCannon", Position = FROM, GetAttribute = nothing, isOwn = isOwn }
	assert(shots)({ { gun = gun, from = FROM, to = far } })
	assert(pass(3, "Impact") == if isOwn then 1 else 0, `A hit 2,800 studs away, own: {isOwn}`)
end
print("ok: a volley shows at most 12 rings or hits of a gun's own at once")

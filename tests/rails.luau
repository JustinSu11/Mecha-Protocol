-- Shows the beam of a railgun with the real client code: it reaches from the gun to where it hit, it fades at both ends, and
-- nothing of it stays behind. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local EffectColor = require("../src/shared/EffectColor")
local RailFx = require("../src/shared/RailFx")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local world: { [any]: true } = {}
local now = 0
-- What waits for the next picture.
local waiting: { thread } = {}
local function folder(items: { [string]: any }): any
	return {
		WaitForChild = function(_, name)
			return items[name]
		end,
	}
end
local services: { [string]: any } = {
	GuiService = { ReducedMotionEnabled = false },
	ReplicatedStorage = folder({
		Shared = folder({
			Barrel = {
				sections = function(length: number): number
					return math.ceil(length / 2000)
				end,
			},
			Detail = {
				wake = function()
					return "Full"
				end,
			},
			EffectColor = EffectColor,
			RailFx = RailFx,
			Vfx = {},
		}),
	}),
	RunService = {
		PreRender = {
			Wait = function()
				table.insert(waiting, coroutine.running())
				coroutine.yield()
			end,
		},
	},
	UserInputService = { PreferredInput = "Mouse" },
}
local function pair(...)
	return { ... }
end
local Rails = luau.load(fs.readFile("src/client/Rails.luau"), {
	environment = {
		require = function(module)
			return module
		end,
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = folder({ Bursts = { show = function() end }, WorkingParts = {} }) },
		workspace = { Terrain = "Terrain", CurrentCamera = { CFrame = CFrame.new(0, 0, 0) } },
		Instance = {
			new = function(class)
				local made: any = { class = class }
				world[made] = true
				function made:Destroy()
					world[self] = nil
					for item in table.clone(world) do
						if item.Parent == self then
							world[item] = nil
						end
					end
				end
				return made
			end,
		},
		os = {
			clock = function()
				return now
			end,
		},
		task = {
			spawn = function(run, ...)
				coroutine.wrap(run)(...)
			end,
		},
		Random = { new = pair },
		Enum = { PreferredInput = { Touch = "Touch" } },
		CFrame = CFrame,
		Vector3 = Vector3,
		Color3 = { new = pair, fromRGB = pair },
		ColorSequence = {
			new = function(color)
				return color
			end,
		},
		NumberSequence = {
			new = function(value)
				return if type(value) == "table" then value else { { 0, value }, { 1, value } }
			end,
		},
		NumberSequenceKeypoint = { new = pair },
	},
})()

local function picture(seconds: number)
	now += seconds
	local ready = waiting
	waiting = {}
	for _, thread in ready do
		coroutine.resume(thread)
	end
end
local function beams(): { any }
	local found = {}
	for item in world do
		if item.class == "Beam" then
			table.insert(found, item)
		end
	end
	return found
end

for _, distance in { 5, 60, 700, 5000 } do
	local from, to = Vector3.new(10, 50, 0), Vector3.new(10, 50, -distance)
	local gun = {
		Name = "JunkRailgun",
		GetAttribute = function() end,
	}
	assert(Rails.fire(gun, from, to), "A railgun shoots without a beam")
	picture(0.016)
	-- How much of it there is along the way, and whether both ends fade.
	local reached, widest = 0, 0
	for _, beam in beams() do
		local start, finish, clear = beam.Attachment0.Position, beam.Attachment1.Position, beam.Transparency
		for index = 2, #clear do
			assert(clear[index][1] > clear[index - 1][1], "Roblox wants the points of a fade in order")
		end
		assert(clear[1][1] == 0 and clear[#clear][1] == 1, "A fade starts at 0 and ends at 1")
		-- The beam was a flat bar with a straight end (2026-12-24).
		if (start - from).Magnitude < 0.01 then
			assert(clear[1][2] == 1, "The beam starts in a straight line")
		end
		if (finish - to).Magnitude < 0.01 then
			assert(clear[#clear][2] == 1, "The beam ends in a straight line")
			reached += 1
		end
		widest = math.max(widest, beam.Width0)
	end
	assert(reached > 0, "The beam doesn't reach what it hit")
	assert(widest >= RailFx.looks.JunkRailgun.wide, "The beam is thinner than its glow")
	for _ = 1, 60 do
		picture(1 / 60)
	end
	assert(next(world) == nil, "The beam leaves something behind")
end
print("ok: the beam of a railgun reaches its target, fades at both ends and goes away")

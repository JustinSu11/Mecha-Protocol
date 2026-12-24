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
			FxImages = { Glow = "glow" },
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
				function made:SetTextureOffset(offset: number)
					self.offset = offset
				end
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
		Enum = { PreferredInput = { Touch = "Touch" }, TextureMode = { Stretch = "Stretch" } },
		CFrame = CFrame,
		Vector3 = Vector3,
		Color3 = { new = pair, fromRGB = pair },
		ColorSequence = {
			new = function(color)
				return color
			end,
		},
		NumberSequence = {
			new = function(first, last)
				return if type(first) == "table" then first else { { 0, first }, { 1, last or first } }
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

-- How solid a strip is at a share of its length, as Roblox draws it: it reads how see-through a beam is only at the ends of
-- its segments, and goes straight from one to the next.
local function solid(beam: any, share: number): number
	local function at(place: number): number
		local points = beam.Transparency
		for index = 2, #points do
			local first, last = points[index - 1], points[index]
			if place <= last[1] then
				return first[2] + (last[2] - first[2]) * (place - first[1]) / (last[1] - first[1])
			end
		end
		return points[#points][2]
	end
	local segment = math.min(math.floor(share * beam.Segments), beam.Segments - 1)
	local first, last = at(segment / beam.Segments), at((segment + 1) / beam.Segments)
	return 1 - (first + (last - first) * (share * beam.Segments - segment))
end

-- Whether a strip fades to both of its sides: it shows a thin slice out of the middle of the picture of a round glow.
local function isSoft(beam: any): boolean
	return beam.Texture == "glow"
		and beam.TextureMode == "Stretch"
		and beam.TextureSpeed == 0
		and math.abs(beam.offset - 0.5) + beam.TextureLength <= 0.05
end

-- How solid the shot is `along` studs from the gun, for each strip there from the widest to the thinnest.
local function across(from: any, along: number): { { wide: number, solid: number, isSoft: boolean } }
	local found = {}
	for _, beam in beams() do
		local first = (beam.Attachment0.Position - from).Magnitude
		local last = (beam.Attachment1.Position - from).Magnitude
		if along >= first and along < last then
			table.insert(found, {
				wide = beam.Width0,
				solid = solid(beam, (along - first) / (last - first)),
				isSoft = isSoft(beam),
			})
		end
	end
	table.sort(found, function(a, b)
		return a.wide > b.wide
	end)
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
	-- It couldn't be seen at all in Studio (2026-12-24).
	for share = 0.35, 0.65, 0.05 do
		local strips = across(from, distance * share)
		assert(#strips > 0, "The beam has a gap")
		assert(strips[#strips].solid > 0.9, "The middle of the beam is see-through")
		assert(strips[1].wide >= RailFx.looks.JunkRailgun.wide, "The beam is thinner than its glow")
		-- Its glow ended in straight lines along the beam, and after that in stripes (2026-12-24).
		for index = 1, #strips - 1 do
			assert(strips[index].isSoft, "The glow of the beam has a hard edge")
		end
	end
	-- It was a flat bar with straight ends (2026-12-24).
	for _, along in { 0, distance - 0.001 } do
		local strips = across(from, along)
		assert(#strips > 0, "The beam doesn't reach from the gun to what it hit")
		for _, strip in strips do
			assert(strip.solid < 0.01, "The beam ends in a straight line")
		end
	end
	for _ = 1, 60 do
		picture(1 / 60)
	end
	assert(next(world) == nil, "The beam leaves something behind")
end
print("ok: the beam of a railgun shows from the gun to its target, has soft edges and goes away")

-- Plays effects with the real client code: which way their pictures lie, that the surface they hit doesn't hide them, and
-- that a long fight leaves nothing behind. Roblox is a stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local EffectColor = require("../src/shared/EffectColor")
local FxImages = require("../src/shared/FxImages")
local MechSize = require("../src/shared/MechSize")
local Settings = require("../src/shared/Settings")
local ShotFx = require("../src/shared/ShotFx")
local Vfx = require("../src/shared/Vfx")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

-- A clock that only this test moves, and what waits for it.
local now = 0
local waiting: { { at: number, run: () -> () } } = {}
local function delay(seconds: number, run: (...any) -> (), ...: any)
	local values = table.pack(...)
	table.insert(waiting, {
		at = now + seconds,
		run = function()
			run(table.unpack(values, 1, values.n))
		end,
	})
end
local function pass(seconds: number)
	local finish = now + seconds
	while true do
		table.sort(waiting, function(a, b)
			return a.at < b.at
		end)
		if not waiting[1] or waiting[1].at > finish then
			break
		end
		local first = table.remove(waiting, 1) :: any
		now = first.at
		first.run()
	end
	now = finish
end

-- Everything the code makes and hasn't destroyed.
local world: { [any]: true } = {}
local emitted: { any } = {}
local function new(class: string): any
	local made: any = { ClassName = class }
	world[made] = true
	function made:Destroy()
		world[self] = nil
		for item in table.clone(world) do
			if item.Parent == self then
				item:Destroy()
			end
		end
	end
	function made:IsDescendantOf()
		return world[self] ~= nil
	end
	function made:Emit(count: number)
		table.insert(emitted, { emitter = self, count = count })
	end
	return made
end
local function count(class: string): number
	local found = 0
	for item in world do
		found += if item.ClassName == class then 1 else 0
	end
	return found
end

local function folder(items: { [string]: any }): any
	return {
		WaitForChild = function(_, name)
			return items[name]
		end,
	}
end
-- Any name in it is its own value, such as `Enum.NormalId.Front`.
local function names(): any
	return setmetatable({}, {
		__index = function(self, key)
			local value = names()
			rawset(self, key, value)
			return value
		end,
	})
end
local images = setmetatable({}, {
	__index = function(_, name)
		return name
	end,
	__iter = function()
		return next, FxImages
	end,
})
local nothing = function() end
local loaded: { [string]: true } = {}
local services: { [string]: any } = {
	ContentProvider = {
		PreloadAsync = function(_, items)
			for _, item in items do
				loaded[item.Texture] = true
			end
		end,
	},
	Debris = {
		AddItem = function(_, item, seconds)
			delay(seconds, item.Destroy, item)
		end,
	},
	GuiService = { ReducedMotionEnabled = false },
	Players = { LocalPlayer = { UserId = 7 } },
	ReplicatedStorage = folder({
		Shared = folder({
			Bubble = {},
			EffectColor = EffectColor,
			FxImages = images,
			MechSize = MechSize,
			ShotFx = ShotFx,
			Vfx = Vfx,
		}),
	}),
	RunService = {},
	TweenService = {
		Create = function()
			return { Play = nothing }
		end,
	},
	UserInputService = { PreferredInput = "Mouse" },
}
local function pair(...)
	return { ... }
end
local hasFewerFlashes = false
local PlayerSettings = {
	flash = function(strength)
		return Settings.flash(strength, hasFewerFlashes)
	end,
}
local camera: any = { CFrame = CFrame.new(0, 0, 100) }
local Bursts = luau.load(fs.readFile("src/client/Bursts.luau"), {
	environment = {
		require = function(module)
			return module
		end,
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = folder({ PlayerSettings = PlayerSettings, Round = { keep = nothing } }) },
		workspace = { Terrain = "Terrain", CurrentCamera = camera },
		Instance = { new = new },
		os = {
			clock = function()
				return now
			end,
		},
		task = { delay = delay, spawn = nothing, defer = nothing },
		Random = {
			new = function()
				return {
					NextInteger = function(_, from, to)
						return math.random(from, to)
					end,
					NextNumber = function(_, from, to)
						return from + (to - from) * math.random()
					end,
				}
			end,
		},
		Enum = names(),
		CFrame = CFrame,
		Vector3 = Vector3,
		Vector2 = { new = pair },
		UDim = { new = pair },
		UDim2 = { fromScale = pair },
		Color3 = { fromRGB = pair },
		ColorSequence = { new = pair },
		NumberRange = { new = pair },
		NumberSequence = { new = pair },
		NumberSequenceKeypoint = { new = pair },
		TweenInfo = { new = pair },
	},
})()

-- The camera of a 330-stud mech hangs 560 studs farther back, so its pilot sees as far past the mech as any other.
do
	local ahead = Vector3.new(0, 0, -1600)
	assert(not Bursts.seen(ahead), "An effect 1,700 studs from a usual camera shows")
	-- Guns reach up to 3,000 studs, and a player sees their own hits there, as light as anything beyond 500.
	local isSeen, isLight = Bursts.seen(Vector3.new(0, 0, -3000), true)
	assert(isSeen and isLight, "A player's own hit 3,100 studs away doesn't show in its light version")
	local far = CFrame.new(0, 0, -3000)
	assert(not Bursts.show(ShotFx.hits.Slug, far, 1), "The hit of another player shows 3,100 studs away")
	assert(Bursts.show(ShotFx.hits.Slug, far, 1, { always = true }), "A player's own hit doesn't show 3,100 studs away")
	assert(Bursts.isOwn({ Parent = { Name = "7" } }), "A gun on the player's mech isn't their own")
	assert(not Bursts.isOwn({ Parent = { Name = "8" } }) and not Bursts.isOwn({}) and not Bursts.isOwn(nil))
	camera.CameraSubject = {
		Parent = {
			GetAttribute = function()
				return 330
			end,
		},
	}
	assert(Bursts.seen(ahead), "A giant mech's pilot doesn't see what they hit far ahead")
	camera.CameraSubject = nil
end

local function play(effect: Vfx.Effect, scale: number, on: any): { any }
	table.clear(emitted)
	assert(Bursts.show(effect, CFrame.new(0, 0, 0), scale, { on = on }), "It doesn't show")
	pass(1)
	return table.clone(emitted)
end
local function puffs(effect: Vfx.Effect): { Vfx.Layer }
	local found = {}
	for _, layer in effect.layers do
		if layer.kind == "Puffs" then
			table.insert(found, layer)
		end
	end
	return found
end
-- The emitter of each layer, by the picture it shows and when it starts.
local function emitterOf(shown: { any }, layer: Vfx.Layer): any
	local picture = Vfx.pictures[layer.puff :: string]
	for _, one in shown do
		local isIts = table.find(picture.sheets, one.emitter.Texture) and one.emitter.Lifetime[2] == layer.lasts
		if isIts and one.count == layer.count then
			return one.emitter
		end
	end
	error(`The {layer.puff} of layer {layer.layer} doesn't show`)
end

for _, list in { ShotFx.muzzles, ShotFx.hits } do
	for name, effect in list do
		local shown = play(effect, 1, new("Part"))
		pass(10)
		assert(#shown == #puffs(effect), `{name}: {#shown} of its {#puffs(effect)} layers show`)
		for _, layer in puffs(effect) do
			local emitter = emitterOf(shown, layer)
			local puff, turn = layer.puff :: string, emitter.Rotation
			-- Roblox lays a picture sideways along its flight, and ours point up. On 2026-12-24 every spark and flame flew
			-- broadside.
			if puff == "Needle" or puff == "Jet" then
				assert(turn and #turn == 1 and turn[1] == -90, `{name}: its {puff} flies sideways`)
			end
			-- A blast is a ball. Drawn where it hit, all but its edges was inside the block (2026-12-24). Roblox also fades a
			-- picture that is closer to a surface than about its own size, so half of that still looked like a ghost.
			if list == ShotFx.hits and (puff == "Blaze" or puff == "Billow") then
				assert(emitter.ZOffset >= layer.to * 0.4, `{name}: what it hit hides its {puff}`)
				if name == "Slug" or name == "Missile" or name == "Burst" then
					local front = emitter.ZOffset + (layer.ahead or 0)
					assert(front >= layer.to * 0.65, `{name}: what it hit shows through its {puff}`)
				end
			end
			-- The flame comes out of the barrel. The picture has nothing in the lowest quarter of its height, and at first the
			-- flame covered the front of the barrel (2026-12-24).
			if puff == "Jet" then
				local back = (layer.ahead or 0) - layer.to / 4
				assert(back > -0.1 * layer.to and back < 0.1 * layer.to, `{name}: its flame starts {back} studs off`)
			elseif puff == "Star" then
				assert((layer.ahead or 0) >= layer.to / 5, `{name}: its flash covers the barrel`)
			end
			if puff == "Molten" then
				assert(emitter.ZOffset < 1, `{name}: its dent floats above the surface`)
			end
		end
	end
end

-- "Fewer flashes makes flashes softer and never removes them" (docs/DESIGN.md), also for one that was used before.
local function shine(): { number }
	local all = {}
	for _, one in play(ShotFx.hits.Slug, 1, new("Part")) do
		if one.emitter.LightInfluence == 0 then
			table.insert(all, one.emitter.Brightness)
		end
	end
	pass(10)
	table.sort(all)
	return all
end
local usual = shine()
hasFewerFlashes = true
local softer = shine()
hasFewerFlashes = false
assert(#usual > 0 and #softer == #usual, "Fewer flashes takes some away")
for at, bright in softer do
	assert(bright > 0 and bright < usual[at], "Fewer flashes doesn't make a hit softer")
end

-- A block that broke off left its glowing dent in the air.
for _, one in play(ShotFx.hits.Slug, 1) do
	assert(one.emitter.Texture ~= Vfx.pictures.Molten.sheets[1], "A dent hangs in the air")
end
assert(#emitted > 0)

-- The same effect uses the same emitters again.
local slug = ShotFx.hits.Slug
play(slug, 1)
pass(5)
local before = count("ParticleEmitter")
for _ = 1, 20 do
	play(slug, 1)
	pass(3)
end
assert(count("ParticleEmitter") <= before, "Every hit makes new emitters")

-- A fight has effects of many sizes and colors. On 2026-12-24 every one of them left its emitters behind, 775 after a few
-- minutes, and with 36 guns on two mechs 2,267, still there a minute after the last shot. What nothing used for a while
-- goes away by itself.
for step = 1, 200 do
	play(slug, 1 + step / 10)
end
assert(count("Attachment") < 700, `{count("Attachment")} attachments are left of a long fight`)
pass(30)
assert(count("Attachment") == 0, `{count("Attachment")} attachments are left half a minute after a fight`)
-- And the next fight is cleaned up as well.
play(slug, 1)
assert(count("Attachment") > 0)
pass(30)
assert(count("Attachment") == 0, "Only the first fight is cleaned up")

-- The first shot of a session had almost no flames, because its pictures were still loading (2026-12-24).
Bursts.preload()
for name, id in FxImages do
	assert(loaded[id], `{name} only loads once it shows`)
end

print("ok: sparks fly head first, blasts show in front of what they hit, and a long fight leaves nothing behind")

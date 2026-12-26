-- A 3D picture is never black or empty while Roblox downloads its meshes: it says it is loading until they are here.
-- The crates are fetched soon after joining, so the shop's crates show at once, and not in the middle of a fight. The
-- real Pictures runs here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local function signal()
	local handlers: { () -> () } = {}
	return {
		Connect = function(_, run)
			table.insert(handlers, run)
		end,
		Once = function(_, run)
			table.insert(handlers, run)
		end,
		fire = function()
			for _, run in table.clone(handlers) do
				run()
			end
		end,
	}
end

local function mesh(id: string)
	return {
		MeshId = id,
		IsA = function(_, class)
			return class == "MeshPart"
		end,
	}
end

local function holder(ids: { string }): any
	local items = {}
	for _, id in ids do
		table.insert(items, mesh(id))
	end
	return {
		GetDescendants = function()
			return items
		end,
	}
end

local function newView(): any
	local attributes, signals = {}, {}
	return {
		ImageTransparency = 0,
		Parent = {},
		Destroying = signal(),
		SetAttribute = function(_, name, value)
			attributes[name] = value
		end,
		GetAttribute = function(_, name)
			return attributes[name]
		end,
		GetPropertyChangedSignal = function(_, name)
			signals[name] = signals[name] or signal()
			return signals[name]
		end,
	}
end

-- A model that is in the view.
local function inside(view: any, ids: { string }): any
	local model = holder(ids)
	model.Parent = view
	return model
end

-- What Roblox was asked to download, and the downloads that are on their way.
local asked: { string } = {}
local underway: { thread } = {}
local function arrive()
	local now = underway
	underway = {}
	for _, thread in now do
		assert(coroutine.resume(thread))
	end
end

-- The words on the screen.
local words: { any } = {}
local waited = 0
local mech: any = nil
local crates = holder({ "rustbox", "kingpin" })
local Pictures = luau.load(luau.compile(fs.readFile("src/client/Pictures.luau")), {
	environment = setmetatable({
		game = {
			GetService = function(_, service)
				if service == "ContentProvider" then
					return {
						PreloadAsync = function(_, roots)
							for _, root in roots do
								for _, item in root:GetDescendants() do
									table.insert(asked, item.MeshId)
								end
							end
							table.insert(underway, coroutine.running())
							coroutine.yield()
						end,
					}
				elseif service == "Players" then
					return { LocalPlayer = { UserId = 1 } }
				end
				return {
					WaitForChild = function()
						return { WaitForChild = function() end }
					end,
					FindFirstChild = function(_, name)
						return if name == "CrateCases" then crates else nil
					end,
				}
			end,
			IsLoaded = function()
				return true
			end,
		},
		workspace = {
			FindFirstChild = function()
				return mech and {
					FindFirstChild = function()
						return mech
					end,
				}
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name): any
			if name == "TvScale" then
				return { limit = function() end }
			end
			return require("../src/shared/ScreenColors")
		end,
		Instance = {
			new = function(class)
				local made = {
					class = class,
					Destroy = function(self)
						self.isGone = true
					end,
				}
				if class == "TextLabel" then
					table.insert(words, made)
				end
				return made
			end,
		},
		Font = { fromEnum = function() end },
		Enum = roblox.Enum,
		Color3 = roblox.Color3,
		task = {
			wait = function(seconds)
				waited += seconds
				coroutine.yield()
			end,
			spawn = function(run)
				assert(coroutine.resume(coroutine.create(run)))
			end,
		},
	}, { __index = getfenv() }),
})()

local function says(): number
	local count = 0
	for _, word in words do
		if not word.isGone then
			assert(string.find(word.Text, "LOADING"), "the waiting card doesn't say that it is loading")
			count += 1
		end
	end
	return count
end

local function isLoading(view: any): boolean
	return view.ImageTransparency == 1 and view:GetAttribute("Loading") == true
end

-- A fight comes first: nothing is fetched while the player's mech is in a match.
mech = {
	GetAttribute = function(_, name)
		return name == "InMatch"
	end,
}
local starting = coroutine.create(Pictures.start)
assert(coroutine.resume(starting))
-- Joining comes first too.
assert(#asked == 0 and waited > 0, "the crates are fetched in the middle of joining")
assert(coroutine.resume(starting))
assert(coroutine.resume(starting))
assert(#asked == 0, "the crates are fetched in the middle of a fight")
mech = nil
assert(coroutine.resume(starting))
assert(table.find(asked, "rustbox") and table.find(asked, "kingpin"), "the crates aren't fetched after joining")
arrive()

-- So the shop's crates show at once.
local crate = newView()
Pictures.show(crate, inside(crate, { "kingpin" }))
assert(crate.ImageTransparency == 0 and says() == 0, "a fetched crate still waits")

-- A part that was never shown waits behind the word, and shows when it is here.
local card = newView()
Pictures.show(card, inside(card, { "gun" }))
assert(isLoading(card) and says() == 1, "a picture without its meshes is shown black or empty")
arrive()
assert(card.ImageTransparency == 0 and not card:GetAttribute("Loading") and says() == 0, "the picture stays hidden")

-- Roblox may keep the empty picture from before, as on a card in the builder on 2026-12-25. So the model goes in again
-- once its meshes are here, and that draws it anew.
local kept = newView()
local model, puts = holder({ "wing" }), 0
local parent: any = kept
setmetatable(model, {
	__index = function(_, name)
		return if name == "Parent" then parent else nil
	end,
	__newindex = function(_, name, value)
		assert(name == "Parent")
		puts += if value == kept and parent == nil then 1 else 0
		parent = value
	end,
})
Pictures.show(kept, model)
assert(puts == 0 and isLoading(kept))
arrive()
assert(puts == 1 and parent == kept and not isLoading(kept), "the picture isn't drawn again with its meshes")

-- A plain block has nothing to download.
local block = newView()
Pictures.show(block, inside(block, {}))
assert(not isLoading(block) and says() == 0, "a plain block waits")

-- A card that shows another part by now waits for that one, not for the first.
local changed = newView()
local first = inside(changed, { "leg" })
Pictures.show(changed, first)
first.Parent = nil
local late = underway
underway = {}
Pictures.show(changed, inside(changed, { "wheel" }))
assert(coroutine.resume(late[1]))
assert(isLoading(changed) and says() == 1, "the first part's download shows the second one too early")
arrive()
assert(not isLoading(changed) and says() == 0, "the second part stays hidden")

-- A card that goes takes its word along.
local gone = newView()
Pictures.show(gone, inside(gone, { "drone" }))
gone.Destroying.fire()
assert(says() == 0, "the word of a card that is gone stays on the screen")

print("A 3D picture says it is loading until its meshes are here")

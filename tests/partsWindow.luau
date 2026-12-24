-- Opening the parts window doesn't freeze the game, however many parts the player owns: the 3D pictures are built a few
-- each frame, the ones in view first, and no more of them once the window closes or shows something else.
-- The real InventoryScreen runs here against stand-ins for Roblox.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local InventoryLayout = require("../src/shared/InventoryLayout")
local Parts = require("../src/shared/Parts")

-- The builder's list builds eight a frame. More than a dozen in one frame is a hitch a player sees.
local FEW = 12

local function thing(fields: any?): any
	local values: any = fields or {}
	local listeners: { [string]: { (...any) -> () } } = {}
	local function signal(name: string)
		listeners[name] = listeners[name] or {}
		return {
			Connect = function(_, run)
				table.insert(listeners[name], run)
			end,
		}
	end
	local proxy: any = newproxy(true)
	local meta = getmetatable(proxy)
	function meta.__index(_, key)
		if key == "Activated" then
			return signal(key)
		elseif key == "GetPropertyChangedSignal" then
			return function(_, name)
				return signal(name)
			end
		elseif key == "fire" then
			return function(name)
				for _, run in listeners[name] or {} do
					run()
				end
			end
		elseif type(key) == "string" and string.sub(key, 1, 9) == "FindFirst" then
			return function() end
		end
		if values[key] == nil then
			values[key] = thing()
		end
		return values[key]
	end
	function meta.__newindex(_, key, value)
		values[key] = value
	end
	function meta.__call()
		return thing()
	end
	meta.__add, meta.__sub, meta.__mul, meta.__div = meta.__call, meta.__call, meta.__call, meta.__call
	return proxy
end

local owned: { [string]: number }, spares: { [string]: number } = {}, {}
local all = 0
for id in Parts.list do
	owned[id], spares[id] = 40, 40
	all += 1
end

-- The cards whose picture is built, in the order it happened.
local built: { string } = {}
local isBuilt: { [string]: boolean } = {}
local cards: { [string]: any } = {}
local PartCard = {
	create = function(_, id: string)
		local card = {
			button = thing(),
			setCount = function() end,
			pick = function() end,
			resize = function() end,
			draw = function()
				if not isBuilt[id] then
					isBuilt[id] = true
					table.insert(built, id)
				end
			end,
		}
		cards[id] = card
		return card
	end,
}
local shown = false
local toggle, close = thing(), thing()
local HangarMenu = {
	create = function()
		return {
			toggle = toggle,
			close = close,
			panel = thing(),
			window = { header = thing(), body = thing(), title = thing(), frame = thing(), close = close },
			isShown = function()
				return shown
			end,
			show = function()
				shown = true
			end,
			hide = function()
				shown = false
			end,
			update = function() end,
		}
	end,
}
local tabs: { [string]: any } = {}
local pickKind: ((string?) -> ())? = nil
local KindColumn = {
	create = function(_, picked)
		pickKind = picked
		return thing()
	end,
}
local backs: () -> () = function() end
local Pad = {
	onBack = function(_, run)
		backs = run
	end,
	tabs = function() end,
}
local shelf: any = nil
local SIZE = roblox.Vector2.new(844, 280)
local modules: { [string]: any } = {
	ShopUi = thing({
		tabs = function(_, names)
			for _, name in names do
				tabs[name] = thing()
			end
			return tabs
		end,
		pad = function(frame)
			-- The list of cards is padded first.
			if not shelf then
				shelf = frame
				frame.CanvasPosition = roblox.Vector2.zero
			end
		end,
	}),
	HangarMenu = HangarMenu,
	KindColumn = KindColumn,
	Pad = Pad,
	PartCard = PartCard,
	TvScale = {
		now = function()
			return 1
		end,
		size = function()
			return SIZE
		end,
	},
}
-- Every thread that waits for the next frame, and the main loop's own wait.
local waiting: { thread } = {}
local function frame()
	local now = waiting
	waiting = {}
	for _, thread in now do
		assert(coroutine.resume(thread))
	end
end
local replicated = thing({
	WaitForChild = function(_, name)
		if name == "Shared" then
			return {
				WaitForChild = function(_, module)
					return `shared:{module}`
				end,
			}
		end
		return thing({
			InvokeServer = function()
				return table.clone(spares), table.clone(owned)
			end,
			IsA = function()
				return true
			end,
		})
	end,
})
local InventoryScreen = luau.load(luau.compile(fs.readFile("src/client/InventoryScreen.luau")), {
	debugName = "InventoryScreen",
	environment = setmetatable({
		game = {
			GetService = function(_, service)
				if service == "ReplicatedStorage" then
					return replicated
				end
				return thing({
					Heartbeat = {
						Wait = function()
							table.insert(waiting, coroutine.running())
							coroutine.yield()
						end,
					},
				})
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name)
					return name
				end,
			},
		},
		require = function(name: string): any
			if string.sub(name, 1, 7) == "shared:" then
				return (require :: any)(`../src/shared/{string.sub(name, 8)}`)
			end
			modules[name] = modules[name] or thing()
			return modules[name]
		end,
		Instance = {
			new = function()
				return thing()
			end,
		},
		Enum = roblox.Enum,
		UDim = roblox.UDim,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		Color3 = roblox.Color3,
		task = {
			wait = function()
				coroutine.yield()
			end,
			spawn = function(run, ...)
				assert(coroutine.resume(coroutine.create(run), ...))
			end,
		},
	}, { __index = getfenv() }),
})()
assert(coroutine.resume(coroutine.create(InventoryScreen.start)))

-- Runs one frame and says how many pictures it built.
local function step(): number
	local before = #built
	frame()
	return #built - before
end
local function finish()
	while #waiting > 0 do
		assert(step() <= FEW, "too many pictures are built in one frame")
	end
end

-- The player has scrolled down, and the cards there are the first to get their pictures.
local layout = InventoryLayout.of(SIZE.X, SIZE.Y, true)
toggle.fire("Activated")
assert(#built > 0 and #built <= FEW, `opening the window builds {#built} pictures at once`)
shelf.CanvasPosition = roblox.Vector2.new(0, 20 * (layout.card.h + layout.gap))
local before = #built
assert(step() <= FEW, "too many pictures are built in one frame")
for at = before + 1, #built do
	local order = cards[built[at]].button.LayoutOrder
	assert(
		order > 20 * layout.columns and order <= 23 * layout.columns,
		`card {order} is built before the ones in view`
	)
end

-- Closing the window stops it.
backs()
for _ = 1, 5 do
	assert(step() == 0, "a closed window goes on building pictures")
end
-- So does the other tab.
toggle.fire("Activated")
tabs.Fuse.fire("Activated")
step()
assert(step() == 0, "the fusing page goes on building the list's pictures")

-- A filter halfway: only the kind that is asked for is built, and all of it.
tabs.Parts.fire("Activated")
local kind = "Weapon"
assert(pickKind, "there is no filter")(kind)
local from = #built
finish()
for at = from + 1, #built do
	assert(Parts.list[built[at]].kind == kind, `{built[at]} is built though the list doesn't show it`)
end
for id, part in Parts.list do
	assert(part.kind ~= kind or isBuilt[id], `{id} never gets its picture`)
end

-- And with every kind out again, every card gets its picture in the end.
assert(pickKind)(nil)
finish()
for id in cards do
	assert(isBuilt[id], `{id} never gets its picture`)
end
assert(#built > 500, `only {#built} of {all} parts are listed`)

print("The parts window draws its cards a few at a time")

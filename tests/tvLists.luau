--!strict
-- A TV draws the screens bigger, but a list still scrolls in real pixels: on 2026-12-24, in Studio at the size of a 1080p
-- TV, 100 of CanvasPosition moved a list by 100 real pixels. The screens took it for offsets, so the Season page opened at
-- about half of the player's level.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local TvFit = require("../src/shared/TvFit")
local Vector2 = roblox.Vector2

local function signal(): any
	return { Connect = function() end }
end
local isTv = false
local TvScale = luau.load(fs.readFile("src/client/TvScale.luau"), {
	debugName = "TvScale",
	environment = {
		game = {
			GetService = function(_, name)
				if name == "GuiService" then
					return setmetatable({ GetPropertyChangedSignal = signal }, {
						__index = function()
							return if isTv then "Large" else "Small"
						end,
					})
				end
				return {
					WaitForChild = function()
						return {
							WaitForChild = function()
								return "TvFit"
							end,
						}
					end,
				}
			end,
		},
		workspace = {
			CurrentCamera = { ViewportSize = Vector2.new(1920, 1080), GetPropertyChangedSignal = signal },
			GetPropertyChangedSignal = signal,
		},
		require = function()
			return TvFit
		end,
		Enum = { DisplaySize = { Large = "Large" } },
	},
})() :: any

-- A list with lines 200 apart, in a window that shows 500 of it.
local LINE, WINDOW, COLUMNS = 200, 500, 3

for _, tv in { false, true } do
	isTv = tv
	local name = if tv then "On a TV" else "On a PC"
	local bigger = TvFit.scale(tv, 1080)
	assert(if tv then bigger > 1.7 else bigger == 1, "The stand-in screen has the wrong size")
	local list: any = { CanvasPosition = Vector2.zero, AbsoluteSize = Vector2.new(400, WINDOW) * bigger }

	-- After a jump that puts line 21 at the top of the window, the cards in the window get their pictures.
	list.CanvasPosition = Vector2.new(0, 20 * LINE * bigger)
	local drawn: { [string]: boolean } = {}
	local thread: thread? = nil
	local CardPictures = luau.load(fs.readFile("src/client/CardPictures.luau"), {
		debugName = "CardPictures",
		environment = {
			game = {
				GetService = function()
					return {
						Heartbeat = {
							Wait = function()
								coroutine.yield()
							end,
						},
					}
				end,
			},
			script = {
				Parent = {
					WaitForChild = function() end,
				},
			},
			require = function()
				return TvScale
			end,
			task = {
				spawn = function(run)
					thread = coroutine.create(run)
				end,
			},
		},
	})() :: any
	local ids: { string } = {}
	for at = 1, 300 do
		ids[at] = tostring(at)
	end
	CardPictures.create(list, function(id)
		drawn[id] = true
	end, function()
		return COLUMNS, LINE
	end)(ids)
	for _ = 1, 20 do
		assert(coroutine.resume(assert(thread, "The pictures never start")))
	end
	for at = 20 * COLUMNS + 1, 23 * COLUMNS do
		assert(drawn[tostring(at)], `{name}, card {at} has no picture though it is in the window`)
	end
end

print("ok: lists scroll to the right place on a TV")

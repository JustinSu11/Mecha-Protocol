-- On an upright iPhone a rare part's card found no room and waited for ever, and the goal stayed hidden for it (Studio's
-- device emulator, 2026-12-25). A card without room goes away after a while. Runs the real src/client/AlertBanner.luau.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local NoticeLayout = require("../src/shared/NoticeLayout")

-- A stand-in for an instance, or for anything that is only set up.
local function thing(fields: any?): any
	local item: any = fields or {}
	return setmetatable(item, {
		__index = function(_, name)
			local made = thing()
			rawset(item, name, made)
			return made
		end,
		__call = function()
			return thing()
		end,
	})
end

local now = 0
local pull: (...any) -> ()
-- Whether there is room for the card, and how many cards are on the screen.
local hasRoom, cards = false, 0
local TopSlot: any = {
	hasCard = false,
	blockers = function()
		return {}
	end,
}
local modules: { [string]: any } = {
	TopSlot = TopSlot,
	HangarMenu = {
		foldEnds = function()
			return 0
		end,
	},
	LevelCard = {
		isShown = function()
			return false
		end,
	},
	TipEdge = {
		of = function()
			return 0
		end,
	},
	TouchButtons = {
		boxes = function()
			return {}
		end,
	},
	RareCard = {
		create = function()
			cards += 1
			local function gone()
				cards -= 1
			end
			return {
				frame = {},
				place = function()
					return if hasRoom then { left = 70, right = 360, top = 100, bottom = 160 } else nil
				end,
				leave = gone,
				destroy = gone,
			}
		end,
	},
	ShopUi = thing({
		pick = function(_, phone)
			return phone
		end,
	}),
}
for _, name in
	{
		"AlertLayout",
		"Crates",
		"EdgeColumn",
		"FirstSteps",
		"Grades",
		"MatchRewards",
		"NoticeLayout",
		"Parts",
		"ServerBoost",
		"TimeRewards",
		"UiText",
	}
do
	modules[name] = (require)(`../src/shared/{name}`)
end
local shared: any = thing({
	GetAttribute = function() end,
	WaitForChild = function(self, name: string): any
		if name == "Shared" then
			return self
		elseif name == "Alert" then
			return {
				IsA = function()
					return true
				end,
				OnClientEvent = {
					Connect = function(_, heard)
						pull = heard
					end,
				},
			}
		end
		return if modules[name]
			then name
			else thing({
				IsA = function()
					return false
				end,
			})
	end,
})
local AlertBanner = luau.load(luau.compile(fs.readFile("src/client/AlertBanner.luau")), {
	environment = setmetatable({
		game = {
			GetService = function(_, name: string)
				return if name == "Players"
					then {
						LocalPlayer = {
							GetAttribute = function() end,
							GetAttributeChangedSignal = function()
								return { Connect = function() end }
							end,
						},
					}
					elseif name == "ReplicatedStorage" then shared
					else thing()
			end,
		},
		script = { Parent = shared },
		require = function(name: string): any
			return modules[name] or thing()
		end,
		os = {
			clock = function()
				return now
			end,
			time = function()
				return 0
			end,
		},
		Instance = {
			new = function()
				return thing()
			end,
		},
		Color3 = roblox.Color3,
		UDim2 = roblox.UDim2,
		Vector2 = roblox.Vector2,
		Enum = thing(),
		TweenInfo = thing(),
		task = {
			spawn = function(run)
				run()
			end,
		},
	}, { __index = getfenv() }) :: any,
})() :: any

local update = AlertBanner.create(thing({
	AbsolutePosition = roblox.Vector2.zero,
	IsA = function()
		return true
	end,
}))
local screen = roblox.Vector2.new(375, 667 - 58)
local function pass(seconds: number)
	for _ = 1, seconds * 10 do
		now += 0.1
		update(false, false, screen, 0, 0)
	end
end
local partId: string
for id, part in modules.Parts.list do
	if part.grade == #modules.Grades.names then
		partId = id
		break
	end
end

pull("Tester", partId)
pass(1)
assert(TopSlot.hasCard and cards == 1, "the tip and the goal make way for a card first")
pass(NoticeLayout.MOST_WAIT + 1)
assert(not TopSlot.hasCard and cards == 0, "a card without room keeps the goal away")

-- With room it stays its time, also when there was none for a moment.
pull("Tester", partId)
pass(NoticeLayout.MOST_WAIT / 2)
hasRoom = true
pass(1)
hasRoom = false
pass(NoticeLayout.MOST_WAIT - 1)
assert(cards == 1, "the card gave up too early")
hasRoom = true
pass(1)
assert(cards == 1 and TopSlot.hasCard, "the card shows once there is room")
pass(30)
assert(cards == 0 and not TopSlot.hasCard, "the card stays for ever")
print("ok: a rare part's card without room goes away, and the goal comes back")

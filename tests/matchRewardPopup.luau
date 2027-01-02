--!strict
-- The card for a match reward has to come at the end of the match that earned it, once, and fit on the screen. In a
-- playtest on 2026-12-24 it was missing after 3 of 6 matches: a destroyed player is paid a moment before the match ends,
-- and the card only looked at that moment. On an upright phone it was wider than the screen.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local UDim2 = roblox.UDim2

type Signal = { Connect: (any, (...any) -> ()) -> (), fire: () -> () }
local function signal(): Signal
	local listeners: { () -> () } = {}
	return {
		Connect = function(_, listener)
			table.insert(listeners, listener)
		end,
		fire = function()
			for _, listener in listeners do
				listener()
			end
		end,
	}
end

-- Something with attributes that others can listen to.
local function holder(): any
	local values: { [string]: any }, signals: { [string]: Signal } = {}, {}
	local function changed(_, name: string): Signal
		signals[name] = signals[name] or signal()
		return signals[name]
	end
	return {
		GetAttribute = function(_, name)
			return values[name]
		end,
		SetAttribute = function(_, name, value)
			if values[name] ~= value then
				values[name] = value
				changed(nil, name).fire()
			end
		end,
		GetAttributeChangedSignal = changed,
		WaitForChild = function() end,
	}
end

local resized = signal()
local function thing(kind: string): any
	return {
		kind = kind,
		Activated = signal(),
		AbsoluteSize = nil,
		GetPropertyChangedSignal = function()
			return resized
		end,
	}
end
local screen = { X = 749, Y = 331 }
local gui: any, card: any, scale: any, nice: any = nil, nil, nil, nil
local texts: { any } = {}
local made: { [string]: any } = {}
local player, state = holder(), holder()
local wasOnDeathCard = false
local sparks: { any } = {}
local modules: { [string]: any } = {
	MatchRewards = require("../src/shared/MatchRewards"),
	AfterDeath = {
		wasShown = function()
			return wasOnDeathCard
		end,
	},
	GameSounds = {
		play = function()
			return true
		end,
	},
	-- What a controller does on the card is in tests/matchRewardPad.luau.
	Pad = { panel = function() end },
	TvScale = {
		fit = function() end,
		size = function()
			return screen
		end,
	},
	UiImages = {
		scrapReward = function(amount)
			return `{amount} Scrap`
		end,
	},
	UiSparks = {
		bed = function(parent)
			return parent
		end,
		burst = function(_, spot)
			table.insert(sparks, spot)
		end,
	},
	PartPreview = {
		crate = function(view, id)
			view.shows = id
		end,
	},
	ShopUi = {
		tint = function() end,
		fade = function() end,
		text = function(size)
			return size
		end,
		tall = function(size)
			return size
		end,
		colors = { steel = roblox.Color3.new(), meter = roblox.Color3.new(), scrap = roblox.Color3.new() },
		fonts = {},
		panel = function()
			card = thing("Frame")
			return card
		end,
		label = function()
			local made = thing("TextLabel")
			table.insert(texts, made)
			return made
		end,
		outline = function() end,
		fitText = function() end,
		stroke = function() end,
		corner = function()
			return {}
		end,
		bar = function()
			return { frame = {}, set = function() end }
		end,
		button = function()
			nice = thing("TextButton")
			return nice
		end,
	},
}
local services: { [string]: any } = {
	Players = { LocalPlayer = player },
	ReplicatedStorage = {
		WaitForChild = function(_, name)
			return if name == "MatchState"
				then state
				else {
					WaitForChild = function(_, module)
						return module
					end,
				}
		end,
		FindFirstChild = function()
			return state
		end,
	},
	TweenService = {
		Create = function(_, item, _, goal)
			return {
				Play = function()
					for name, value in goal do
						item[name] = value
					end
				end,
			}
		end,
	},
}
local mech: any = nil
local workspace = {
	WaitForChild = function()
		return {
			FindFirstChild = function()
				return mech
			end,
		}
	end,
}
local Popup = luau.load(luau.compile(fs.readFile("src/client/MatchRewardPopup.luau")), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		script = { Parent = {
			WaitForChild = function(_, name)
				return name
			end,
		} },
		require = function(name)
			return modules[name]
		end,
		Instance = {
			new = function(kind)
				local new = thing(kind)
				made[kind] = new
				if kind == "ScreenGui" then
					gui = new
				elseif kind == "UIScale" then
					scale = new
				end
				return new
			end,
		},
		Enum = roblox.Enum,
		Vector2 = roblox.Vector2,
		UDim2 = UDim2,
		UDim = roblox.UDim,
		Color3 = roblox.Color3,
		TweenInfo = { new = function() end },
		workspace = workspace,
		task = {
			wait = coroutine.yield,
			delay = function(_, run)
				run()
			end,
		},
	},
})()
local running = coroutine.create(Popup.start)
-- The card looks around a few times a second.
local function look()
	assert(coroutine.resume(running))
end
look()

local function phase(name: string)
	state:SetAttribute("Phase", name)
end
-- Roblox doesn't tell a screen that is off about its new size.
local function resize(size: any)
	if gui.Enabled ~= false then
		screen = size
		resized.fire()
	end
end
-- A match up to the moment the player's mech is destroyed.
local function fight()
	wasOnDeathCard = false
	phase("Launch")
	player:SetAttribute("EarnedMatchRewards", nil)
	phase("Fight")
end
local function pay(matches: string?)
	player:SetAttribute("EarnedMatchRewards", matches or "1")
end

-- Alone against bots, the match ends a moment after the player's mech is destroyed.
fight()
pay()
assert(not card.Visible, "The card covers the fight")
phase("End")
-- DESIGN.md: the card and the results table never lie over each other.
assert(not card.Visible and not Popup.isOpen(), "The card lies over the results table")
phase("Break")
assert(card.Visible and Popup.isOpen(), "The reward came a moment before the match ended, and its card never did")
-- Justin picked sparks for this card on 2027-01-02.
assert(#sparks == 1, `The card came with {#sparks} bursts of sparks`)
assert(texts[1].Text == "MATCH 1 REWARD!", `It says {texts[1].Text}`)
-- It shows what it gave: the 1st match gives 300 Scrap and the 2nd a Rustbox.
local picture, crate = made.ImageLabel, made.ViewportFrame
assert(picture.Visible and picture.Image == "300 Scrap" and not crate.Visible, "The Scrap has no picture of its own")
fight()
pay("2")
phase("Break")
assert(crate.Visible and crate.shows == "Rustbox" and not picture.Visible, "A crate has to show its own model")
nice.Activated.fire()
assert(not card.Visible and not Popup.isOpen(), "Nice! doesn't close it")
phase("Countdown")
assert(not card.Visible, "It comes back after it was closed")

-- The survivors get paid as the match ends.
fight()
phase("End")
pay()
assert(not card.Visible, "The card of a survivor lies over the results table")
phase("Break")
assert(card.Visible, "It doesn't come for a player who survived the match")
phase("Countdown")
assert(card.Visible, "It closes by itself before the next match")
fight()
assert(not card.Visible, "It is still there in the next match")

-- The card for a destroyed mech already said it, long before the match ended.
pay()
wasOnDeathCard = true
phase("End")
phase("Break")
assert(not card.Visible, "The reward gets a second card")

-- In the second Studio try on 2026-12-24 the card stayed open when the player got into the mech. The mouse is locked
-- there and turns the view, so nobody could press Nice!, and FIGHT stayed hidden behind the card.
local function climb(isIn: boolean)
	mech = holder()
	mech:SetAttribute("Piloted", isIn)
	look()
end
climb(false)
fight()
phase("End")
pay()
phase("Break")
assert(card.Visible)
climb(true)
assert(not card.Visible and not Popup.isOpen(), "The card stays in front of someone who drives")
climb(false)
assert(not card.Visible, "The card comes a second time")
-- Someone who is in the mech already gets it once they are out.
fight()
phase("End")
climb(true)
pay()
phase("Break")
assert(not card.Visible, "The card comes up in front of someone who drives")
climb(false)
assert(card.Visible, "The card never comes for someone who was in the mech")
nice.Activated.fire()

-- Its edges on an upright phone, a phone on its side and a computer, below Roblox's own bar.
for _, size in { { X = 389, Y = 704 }, { X = 360, Y = 582 }, { X = 844, Y = 332 }, { X = 1920, Y = 1022 } } do
	resize(size)
	fight()
	phase("End")
	pay()
	phase("Break")
	local wide, high = card.Size.X.Offset * scale.Scale, card.Size.Y.Offset * scale.Scale
	local top = card.Position.Y.Scale * size.Y - high / 2
	assert(wide <= size.X - 16, `It is {wide} wide on a screen of {size.X}`)
	assert(top >= 0 and top + high <= size.Y - 8, `It goes from {top} to {top + high} on a screen of {size.Y}`)
	assert(
		wide >= math.min(440, 0.7 * size.X, 0.7 * size.Y),
		`It is only {wide} wide on a screen of {size.X} by {size.Y}`
	)
	nice.Activated.fire()
end

print("matchRewardPopup: ok")

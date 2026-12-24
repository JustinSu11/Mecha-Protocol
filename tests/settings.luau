--!strict
-- A player's settings: the two volumes, the look speed and fewer flashes. The save keeps them, and their device applies
-- them without undoing what the game itself turns down.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local MouseAim = require("../src/shared/MouseAim")
local Settings = require("../src/shared/Settings")

-- What each one is, and where it starts. Guns, menus and look speed start as the game is, fewer flashes off.
for id, want in
	{
		GameVolume = { least = 0, most = 100, default = 100 },
		MenuVolume = { least = 0, most = 100, default = 100 },
		LookSpeed = { least = 20, most = 200, default = 100 },
		FewerFlashes = { least = 0, most = 1, default = 0 },
	}
do
	assert(Settings.get({}, id) == want.default, `{id} starts wrong`)
	assert(Settings.read({ [id] = want.least })[id] == want.least, `{id} can't go down to {want.least}`)
	assert(Settings.read({ [id] = want.most })[id] == want.most, `{id} can't go up to {want.most}`)
	local step = if id == "FewerFlashes" then 1 else 10
	for _, bad in { want.least - step, want.most + step, want.least + 0.5, 0 / 0, math.huge } do
		assert(Settings.read({ [id] = bad })[id] == nil, `{id} took {bad}`)
	end
end
assert(Settings.read({ LookSpeed = 55 }).LookSpeed == nil, "Steps are of 10")
assert(next(Settings.read({ MusicVolume = 50, LookSpeed = "fast" })) == nil, "Took an unknown or a wrong one")
assert(next(Settings.read("loud")) == nil and next(Settings.read(nil)) == nil)
assert(Settings.text("GameVolume", 80) == "80%" and Settings.text("FewerFlashes", 1) == "On")

-- Fewer flashes is softer, and never nothing.
assert(Settings.flash(0.7, false) == 0.7)
local soft = Settings.flash(0.7, true)
assert(soft > 0 and soft < 0.7, `A softer flash is {soft}`)

-- Twice the look speed turns twice as far, also across the back, and never over the top.
local pitch, yaw = MouseAim.paced(0, 0, 0.1, 0.2, 2)
assert(math.abs(pitch - 0.2) < 1e-9 and math.abs(yaw - 0.4) < 1e-9, "Twice as fast isn't twice as far")
local _, across = MouseAim.paced(0, math.pi - 0.1, 0, -math.pi + 0.1, 0.5)
assert(math.abs(across - math.pi) < 1e-9, `Turned the long way round, to {across}`)
assert(MouseAim.paced(1.2, 0, 1.35, 0, 2) <= math.rad(80), "Looked over the top")

-- The device: a player's volume multiplies what the game gave a group, also one that is only made later.
local function group(name: string, volume: number): any
	return {
		Name = name,
		Volume = volume,
		IsA = function(_, class)
			return class == "SoundGroup"
		end,
	}
end
local game_, screens = group("Game", 0.8), group("Screens", 0.5)
local rest = group("Rest", 1)
local groups = { game_, rest }
local added: (any) -> () = function() end
local attributes: { [string]: number } = {}
local changed: { [string]: () -> () } = {}
local sent: { any } = {}
local timers: { () -> () } = {}
local player = {
	GetAttribute = function(_, name)
		return attributes[name]
	end,
	GetAttributeChangedSignal = function(_, name)
		return {
			Connect = function(_, run)
				changed[name] = run
				return {
					Disconnect = function()
						changed[name] = nil
					end,
				}
			end,
		}
	end,
}
local services = {
	Players = { LocalPlayer = player },
	SoundService = {
		GetChildren = function()
			return groups
		end,
		ChildAdded = {
			Connect = function(_, run)
				added = run
			end,
		},
	},
	ReplicatedStorage = {
		WaitForChild = function(_, name)
			if name == "SaveSettings" then
				return {
					FireServer = function(_, values)
						table.insert(sent, table.clone(values))
					end,
				}
			end
			return {
				WaitForChild = function()
					return Settings
				end,
			}
		end,
	},
}
local PlayerSettings = luau.load(fs.readFile("src/client/PlayerSettings.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		task = {
			delay = function(_, run)
				table.insert(timers, run)
			end,
		},
		require = function(module)
			return module
		end,
	},
})()
local function near(value: number, want: number): boolean
	return math.abs(value - want) < 1e-9
end

PlayerSettings.start()
assert(near(game_.Volume, 0.8) and near(rest.Volume, 1), "Full volume changed what the game set")
PlayerSettings.set("GameVolume", 50)
assert(near(game_.Volume, 0.4) and near(rest.Volume, 1), `Half of 0.8 is {game_.Volume}`)
PlayerSettings.set("GameVolume", 100)
PlayerSettings.set("GameVolume", 50)
assert(near(game_.Volume, 0.4), "Changing it twice multiplied twice")
PlayerSettings.set("MenuVolume", 0)
table.insert(groups, screens)
added(screens)
assert(screens.Volume == 0, "A group made later ignores the setting")
PlayerSettings.set("MenuVolume", 100)
assert(near(screens.Volume, 0.5), "The menus don't come back to what they were")
PlayerSettings.set("LookSpeed", 1000)
assert(PlayerSettings.lookSpeed() == 1, "Took a look speed out of range")
-- Many changes in a row go to the server once, with the last values.
assert(#timers == 1, `{#timers} sends waiting`)
timers[1]()
assert(#sent == 1 and sent[1].GameVolume == 50 and sent[1].MenuVolume == 100)

-- The save arrives later: it fills in what wasn't changed here, and leaves the rest.
for name, value in { SettingGameVolume = 90, SettingLookSpeed = 140, SettingFewerFlashes = 1 } do
	attributes[name] = value
	if changed[name] then
		changed[name]()
	end
end
assert(PlayerSettings.get("GameVolume") == 50, "The save undid a change")
assert(near(PlayerSettings.lookSpeed(), 1.4) and PlayerSettings.hasFewerFlashes(), "The save was ignored")

-- The window's − and +, and left and right on a controller: one step, and they stop at both ends.
assert(Settings.step("GameVolume", 100, -1) == 90 and Settings.step("GameVolume", 100, 1) == 100)
assert(Settings.step("MenuVolume", 0, -1) == 0 and Settings.step("MenuVolume", 0, 1) == 10)
assert(Settings.step("LookSpeed", 20, -1) == 20 and Settings.step("LookSpeed", 120, 1) == 130)
assert(Settings.step("LookSpeed", 200, 1) == 200)

print("ok: settings are checked, kept and applied")

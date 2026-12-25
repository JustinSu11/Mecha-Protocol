--!strict
-- Menus make two sounds, hover and press. Justin chose this on 2026-12-25: a sound for a window that opens or closes,
-- or for what the server answered, would play at the same time as the press. The two sound different and never overlap.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local UiSound = require("../src/shared/UiSound")

local NAMES: { UiSound.Name } = { "Hover", "Press" }
for name in UiSound.list do
	assert(table.find(NAMES, name), `Menus only make hover and press, not {name}`)
end

-- Each kind has a file of its own, and no two share an upload.
local files: { [string]: string } = {}
local assets: { [number]: string } = {}
for _, name in NAMES do
	local entry = UiSound.list[name]
	assert(entry and entry.volume > 0 and entry.volume <= 1, `{name} needs a volume`)
	local file = fs.readFile(`sounds/{name}.ogg`)
	assert(not files[file], `{name} sounds the same as {files[file]}`)
	files[file] = name
	assert(entry.asset == 0 or not assets[entry.asset], `{name} uses the upload of {assets[entry.asset]}`)
	assets[entry.asset] = name
	assert(name == "Hover" or entry.volume > UiSound.list.Hover.volume, "the hover is the quieter one")
end

-- What several things in one frame sound like.
assert(UiSound.pick({ Hover = true, Press = true }, nil, 0) == "Press")
assert(UiSound.pick({ Hover = true }, nil, 0) == "Hover")
assert(UiSound.pick({}, nil, 0) == nil)
-- A press is always heard, whatever plays.
for _, name in NAMES do
	assert(UiSound.pick({ Press = true }, name, 0) == "Press")
end
-- Moving on to the next button doesn't cut a press off, and a sweep over a list doesn't rattle.
assert(UiSound.pick({ Hover = true }, "Press", 0.1) == nil and UiSound.pick({ Hover = true }, "Press", 0.5) == "Hover")
assert(UiSound.pick({ Hover = true }, "Hover", 0.01) == nil and UiSound.pick({ Hover = true }, "Hover", 0.2) == "Hover")

-- Play the client's part without Studio.
local function signal()
	local runs: { (...any) -> () } = {}
	local made = {}
	function made.Connect(_, run)
		table.insert(runs, run)
	end
	made.Once = made.Connect
	function made.fire(...)
		local now = runs
		if made.isOnce then
			runs = {}
		end
		for _, run in now do
			run(...)
		end
	end
	made.isOnce = false
	return made
end
local audible: { [any]: boolean } = {}
local heard: { string } = {}
local frame = signal()
frame.isOnce = true
local clock, pointer, input = 0, 0, "MouseMovement"
local added = signal()
local existing: { any } = {}
local function button(fields: { [string]: any })
	local made: { [string]: any } = { Active = true, AutoButtonColor = true, tag = false, inside = nil }
	for key, value in fields do
		made[key] = value
	end
	made.MouseEnter, made.SelectionGained, made.Activated = signal(), signal(), signal()
	function made.IsA(_, class)
		return class == "GuiButton"
	end
	function made.HasTag(_)
		return made.tag
	end
	function made.FindFirstAncestor(_, name)
		return if made.inside == name then {} else nil
	end
	return made
end
local services: { [string]: any } = {
	Players = {
		LocalPlayer = {
			WaitForChild = function()
				return {
					DescendantAdded = added,
					GetDescendants = function()
						return existing
					end,
				}
			end,
		},
	},
	ReplicatedStorage = {
		WaitForChild = function(self)
			return self
		end,
	},
	RunService = { Heartbeat = frame },
	SoundService = {
		FindFirstChild = function()
			return nil
		end,
	},
	UserInputService = {
		GetMouseLocation = function()
			return pointer
		end,
		GetLastInputType = function()
			return input
		end,
	},
}
local uploaded = table.clone(UiSound)
uploaded.list = table.clone(UiSound.list)
for at, name in NAMES do
	local entry = table.clone(UiSound.list[name])
	entry.asset = at
	uploaded.list[name] = entry
end
local UiSounds: any = luau.load(fs.readFile("src/client/UiSounds.luau"), {
	environment = {
		game = {
			GetService = function(_, name)
				return services[name]
			end,
		},
		require = function()
			return uploaded
		end,
		os = {
			clock = function()
				return clock
			end,
		},
		Vector2 = {
			new = function()
				return -1
			end,
		},
		Enum = { UserInputType = { Touch = "Touch" } },
		Random = {
			new = function()
				return {
					NextNumber = function()
						return 0
					end,
				}
			end,
		},
		Instance = {
			new = function()
				local made: { [string]: any } = {}
				function made.Play()
					audible[made] = true
					table.insert(heard, made.Name)
				end
				function made.Stop()
					audible[made] = nil
				end
				return made
			end,
		},
	},
})()

-- Runs one frame, checks what was heard in it, and that one sound plays at most.
local function expect(what: string, name: string?)
	table.clear(heard)
	clock += 1
	frame.fire()
	assert(
		#heard == (if name then 1 else 0) and heard[1] == (name and `Ui{name}`),
		`{what}: {table.concat(heard, " ")}`
	)
	local count = 0
	for _ in audible do
		count += 1
	end
	assert(count <= 1, `{what}: two sounds overlap`)
end
local early, late = button({}), button({})
existing = { early }
UiSounds.start()
added.fire(late)
for _, each in { early, late } do
	pointer += 1
	each.MouseEnter.fire()
	expect("a pointer on a button", "Hover")
	each.MouseEnter.fire()
	expect("a list scrolls under the pointer", nil)
	each.SelectionGained.fire()
	expect("a gamepad picks a button", "Hover")
	each.Activated.fire()
	expect("a press", "Press")
	each.SelectionGained.fire()
	each.Activated.fire()
	expect("a press on the button just picked", "Press")
end
input, pointer = "Touch", pointer + 1
early.MouseEnter.fire()
expect("a finger has no hover", nil)
for _, silent in { button({ AutoButtonColor = false }), button({ Active = false }), button({ inside = "TouchGui" }) } do
	added.fire(silent)
	silent.Activated.fire()
	expect("a plain row or the thumbstick", nil)
end
local tagged = button({ AutoButtonColor = false, tag = true })
added.fire(tagged)
tagged.Activated.fire()
expect("a button that doesn't light up", "Press")
print("uiSound ok")

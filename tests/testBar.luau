-- The bar of a test drive and of a tried part, and where the builder's TEST button goes.
local BuilderLayout = require("../src/shared/BuilderLayout")
local Parts = require("../src/shared/Parts")
local TestBarState = require("../src/shared/TestBarState")

-- A test drive.
local bar = TestBarState.of(true, nil, 1, nil, 100, false)
assert(bar and bar.kind == "Test", "a test drive shows the bar")
assert(bar.title == "TESTING MECH 1")
assert(bar.detail == "Nobody can hurt you in the yard")
assert(bar.back == "BACK TO BUILD")
assert(bar.clock == nil and bar.note == nil)
assert((assert(TestBarState.of(true, nil, nil, nil, 100, false))).title == "TESTING YOUR MECH")
assert((assert(TestBarState.of(true, nil, 2, nil, 100, true))).note == "Your test drive ends when your match starts")

-- A tried part: 42 seconds left of the 60.
local tried = assert(TestBarState.of(false, "SiegeMissile", 1, 142, 100, false))
assert(tried.kind == "Try" and tried.title == "TRYING " .. string.upper(Parts.list.SiegeMissile.name))
assert(tried.clock == "0:42" and tried.back == "BACK TO SHOP" and tried.detail == nil)
assert((assert(TestBarState.of(false, "SiegeMissile", nil, 160, 100, false))).clock == "1:00")
assert((assert(TestBarState.of(false, "SiegeMissile", nil, 100.2, 100, false))).clock == "0:01")
assert((assert(TestBarState.of(false, "SiegeMissile", nil, 99, 100, false))).clock == "0:00")
assert(TestBarState.of(false, nil, 1, nil, 100, true) == nil, "nothing shows in the hangar")

-- A part tried from the Black Market costs what its offer there says, and nothing once that is bought or gone.
local offers = { { id = "SiegeMissile", price = 600, normal = 1000 }, { id = "RustyCube", price = 5, normal = 10 } }
assert((assert(TestBarState.offer("SiegeMissile", offers, {}))).price == 600)
assert(TestBarState.offer("SiegeMissile", offers, { SiegeMissile = 1 }) == nil, "a bought offer is sold again")
assert(TestBarState.offer("SiegeMissile", {}, {}) == nil, "yesterday's offer is still sold")

-- Only a try that ran out goes back to the shop by itself.
assert(TestBarState.ranOut(100, 100))
assert(not TestBarState.ranOut(130, 100), "a try the player ended early")
assert(not TestBarState.ranOut(nil, 100))

-- The key and the button work only while they drive, and never while they type. The pilot menu has the same key and only
-- listens on foot.
assert(TestBarState.listens(true, nil, false))
assert(TestBarState.listens(false, "SiegeMissile", false))
assert(not TestBarState.listens(false, nil, false), "on foot the key is the pilot menu's")
assert(not TestBarState.listens(true, nil, true), "typing is not a press")

-- The bar stays above the place of the button below it, which starts at 110 on a PC and 74 on a phone, and beside
-- Roblox's buttons.
for _, width in { 1280, 1024, 1920 } do
	local spot = TestBarState.place(width, false, 58, 520, 124, 0)
	assert(spot.y + spot.h + 4 + 22 <= 110, "a PC's bar and its line end above 110")
	assert(spot.x >= 124 and spot.x + 520 <= width)
end
for _, width in { 800, 844, 874 } do
	local spot = TestBarState.place(width, true, 58, 440, 112, 0)
	assert(spot.y + spot.h + 4 + 18 <= 74, "a phone's bar and its line end above 74")
	assert(spot.x >= 112 and spot.x + 440 <= width)
end
local narrow = TestBarState.place(390, true, 58, 360, 120, 0)
assert(narrow.y >= 58 + 70, "where Roblox's buttons leave no room, the bar goes under them and the weapons")
assert(narrow.x >= 0 and narrow.x + 360 <= 390)

-- TEST, EXIT and SAVE never cover anything else on the builder's bar, with and without touch.
local function covers(a: BuilderLayout.Rect, b: BuilderLayout.Rect): boolean
	return a.x < b.x + b.w and b.x < a.x + a.w and a.y < b.y + b.h and b.y < a.y + a.h
end
local SCREENS = { { 640, 360 }, { 800, 360 }, { 844, 390 }, { 390, 844 }, { 360, 800 }, { 1024, 768 }, { 1280, 720 } }
for _, size in SCREENS do
	for _, onTouch in { false, true } do
		for _, taken in { { 0, 0 }, { 124, 0 } } do
			local width, height = size[1], size[2]
			local layout = BuilderLayout.of(width, height, nil, false, false, false, taken[1], taken[2], onTouch)
			local at = `{width}x{height} touch {onTouch} taken {taken[1]}`
			local pieces = { tools = layout.tools, power = layout.power, clock = layout.clock, ends = layout.ends }
			for name, rect in pieces do
				assert(rect.x >= 0 and rect.x + rect.w <= width, `{at}: {name} is off the screen`)
				for other, second in pieces do
					assert(name == other or not covers(rect, second), `{at}: {name} covers {other}`)
				end
			end
			-- Room for three buttons a finger can hit.
			assert(layout.ends.w >= 3 * 44, `{at}: no room for TEST`)
		end
	end
end

-- TEST pressed again while the server still answers asks only once, so no refusal of the second press sounds as the
-- first one drives out.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local asked, refusals = 0, 0
local answer: (() -> (boolean, string?))? = nil
local remote = {
	IsA = function()
		return true
	end,
	InvokeServer = function()
		if answer then
			return answer()
		end
		asked += 1
		if asked > 1 then
			return false, "Please try again in a moment"
		end
		coroutine.yield()
		return true, nil
	end,
}
-- What the player tries, how many checks the docked mech takes to arrive, and what opened.
local trying: string? = nil
local late, opened = 0, {}
local Builder = {
	leaveFor = function(go: () -> string?)
		if go() then
			refusals += 1
			return nil
		end
		return { place = "here" }
	end,
	refusal = function()
		late -= 1
		return if late >= 0 then "Your mech has to be in its dock" else nil
	end,
	open = function(_, _, visit)
		table.insert(opened, visit or "a new build")
	end,
}
local HangarMenu = {
	open = function(tab: string, id: string)
		table.insert(opened, `{tab} {id}`)
	end,
	isOpen = function()
		return true
	end,
}
local TestDrive = luau.load(fs.readFile("src/client/TestDrive.luau"), {
	environment = {
		game = {
			GetService = function()
				return {
					WaitForChild = function()
						return remote
					end,
					LocalPlayer = {
						GetAttribute = function()
							return trying
						end,
					},
				}
			end,
		},
		script = {
			Parent = {
				WaitForChild = function(_, name: string)
					return name
				end,
			},
		},
		task = {
			spawn = function(run: () -> ())
				run()
			end,
			wait = function() end,
		},
		require = function(name: string): any
			return if name == "Builder" then Builder else HangarMenu
		end,
	},
})()
local first = coroutine.create(TestDrive.start)
assert(coroutine.resume(first))
assert(coroutine.resume(coroutine.create(TestDrive.start)))
assert(asked == 1 and refusals == 0, "a second press of TEST went to the server")
assert(coroutine.resume(first))
assert(coroutine.status(first) == "dead")
-- Once it has answered, TEST works again.
asked = 0
assert(coroutine.resume(coroutine.create(TestDrive.start)))
assert(asked == 1, "TEST stayed dead after the first answer")

-- BACK TO BUILD opens the builder where it was, also when the docked mech reaches this device a moment later.
answer = function()
	return true, nil
end
TestDrive.start()
late = 3
assert(TestDrive.back())
assert(#opened == 1 and opened[1].place == "here" and late < 0, "The builder didn't wait for the mech")

-- BACK TO SHOP goes to the tab the part was tried from.
for _, tab in { "Black Market", false } do
	assert(TestDrive.try("SiegeMissile", tab or nil))
	trying, opened = "SiegeMissile", {}
	assert(TestDrive.back())
	assert(opened[1] == `{tab or "Parts"} SiegeMissile`, `Back to {opened[1]}`)
end

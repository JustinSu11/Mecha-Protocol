-- Justin approved a film for the railgun of a Kingpin crate on 2026-12-25, built in Roblox itself. It has to end by itself,
-- the player can skip it, it never keeps them from their mech, it gives everything back that it hid, and whoever can't
-- load it gets the short scene of 5 seconds.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local CrateFilms = require("../src/shared/CrateFilms")
local Crates = require("../src/shared/Crates")
local FilmClock = require("../src/client/FilmClock")
local KingpinPictures = require("../src/client/KingpinPictures")
local Parts = require("../src/shared/Parts")

local isUploaded = false
for id, films in CrateFilms.list do
	for part, film in films do
		local grade = Parts.list[part].grade
		assert(
			grade == 12 and (Crates.list[id].odds[grade] or 0) > 0,
			`{part} never comes out of a {id} as the top part`
		)
		isUploaded = isUploaded or film.isUploaded
	end
end

-- Every sheet of pictures that the film turns over needs its picture on Roblox before players see it.
local plates = serde.decode("json", fs.readFile("src/shared/KingpinFilm/Plates.txt"))
for name, plate in plates do
	for sheet = 1, math.ceil(#plate.t / (plate.cols * plate.rows)) do
		assert(KingpinPictures[`{name}-{sheet}`], `the film turns over {name}-{sheet}, which has no picture`)
	end
	-- Phones get the large ones at half the size.
	assert(plate.w < 600 or plate.light, `{name} is too large for a phone`)
	for sheet = 1, if plate.light then math.ceil(#plate.t / (plate.light.cols * plate.light.rows)) else 0 do
		assert(KingpinPictures[`{name}-light-{sheet}`], `phones turn over {name}-light-{sheet}, which has no picture`)
	end
end
-- The film brings its own skies, so that no other sky shows: eight steps from the bright day to the eclipse, because Justin
-- wants that change to look smooth, the night around the camera, and the clouds of the last picture.
for step = 1, 8 do
	for half = 1, 2 do
		assert(KingpinPictures[`sky-day{step}-{half}`], `the film has no picture of the day's sky {step}`)
	end
end
for name, pieces in { ["night-ahead"] = 2, ["night-aside"] = 2, ["night-top"] = 4, show = 2 } do
	for piece = 1, pieces do
		assert(KingpinPictures[`sky-{name}-{piece}`], `the film has no picture of the sky {name}`)
	end
end
assert(KingpinPictures.sun, "the falling crate has no black sun behind it")
-- The black disc slides over the sun in 32 small pictures. Roblox draws an uploaded picture at 1024 pixels at most, so four of
-- them fit on a sheet.
for sheet = 1, 32 / 4 do
	assert(KingpinPictures[`dusk-{sheet}`], `the film has no sun on sheet {sheet}`)
end
for name, picture in KingpinPictures do
	assert(not isUploaded or picture ~= 0, `{name} isn't uploaded, but the film is on`)
end

-- Without its uploads everything stays as it was.
local entry = CrateFilms.list.Kingpin.ForbiddenRailgun
local wasUploaded = entry.isUploaded
entry.isUploaded = false
assert(CrateFilms.find("Kingpin", "ForbiddenRailgun") == nil, "a film without its pictures plays")
assert(CrateFilms.openingTime("Kingpin", "ForbiddenRailgun") == 5, "the alert waits for a film that isn't there")
-- With them, the alert waits until the film is over, even if it had to load first.
entry.isUploaded = true
assert(CrateFilms.find("Kingpin", "ForbiddenRailgun") == entry)
assert(CrateFilms.openingTime("Kingpin", "ForbiddenRailgun") >= 27.65 + 4, "the alert spoils the film")
assert(CrateFilms.openingTime("Kingpin", "GodRailgun") == 5, "another part waits for the film")
assert(CrateFilms.openingTime("Rustbox", "JunkCannon") == 5, "another crate waits for the film")
-- A film never shows a shot whose pictures aren't there yet: on a slow line it only starts once it has all of them.
assert(CrateFilms.comesInTime({ 5, 5, 9 }, 2), "the film waits for pictures that come in time")
assert(not CrateFilms.comesInTime({ 5, 5, 9 }, 2.6), "the film starts though its second picture comes too late")
assert(not CrateFilms.comesInTime({ 5, 5, 9 }, 3.1), "the film starts though its last picture comes too late")
assert(CrateFilms.comesInTime({}, 60), "a film with nothing left to load waits")
entry.isUploaded = wasUploaded

-- Plays the real player with a stand-in for the film, 30 pictures a second.
type Case = {
	loads: number,
	shows: number?,
	breaks: number?,
	skips: number?,
	called: number?,
	hasNone: boolean?,
	isUnreadable: boolean?,
	isTorn: boolean?,
	isPhone: boolean?,
}
type Result = {
	played: boolean,
	took: number,
	apart: number,
	left: number,
	last: number,
	isHushed: boolean,
	wasHushed: boolean,
	isCleared: boolean,
	windows: { [string]: boolean },
}
local FILM = { isUploaded = true, sound = 8, volume = 0.5, length = 10 }
local STEP = 1 / 30

local function try(case: Case): Result
	local now, left, last = 0, 0, 0
	local isHushed, wasHushed, isCleared, apart = false, false, true, 0
	local sound: any = nil
	local onReady: (() -> ())? = nil
	-- The player had turned the list of players off already.
	local windows: { [string]: boolean } = { Chat = true, PlayerList = false }
	local function anything(): any
		return setmetatable({}, {
			__index = function()
				return anything
			end,
		})
	end
	local function make(class: string): any
		left += 1
		local made: any = { TimePosition = 0, isPlaying = false }
		made.Play = function()
			made.isPlaying = true
		end
		made.Destroy = function()
			left -= 1
		end
		if class == "Sound" then
			sound = made
		end
		return made
	end
	local function named(): any
		return {
			WaitForChild = function(_, name: string): any
				return name
			end,
		}
	end
	local services: { [string]: any } = {
		Players = { LocalPlayer = named() },
		ReplicatedStorage = { WaitForChild = named },
		SoundService = {},
		UserInputService = { PreferredInput = if case.isPhone then "Touch" else "Gamepad" },
		StarterGui = {
			GetCoreGuiEnabled = function(_, window: string)
				return windows[window]
			end,
			SetCoreGuiEnabled = function(_, window: string, isOn: boolean)
				windows[window] = isOn
			end,
		},
		RunService = {
			PreRender = {
				Wait = function()
					now += STEP
					assert(now < 60, "it never ends")
					if onReady and now >= case.loads then
						onReady()
						onReady = nil
					end
					if sound.isPlaying then
						sound.TimePosition += STEP
					end
				end,
			},
		},
	}
	local stubs: { [string]: any } = {
		CrateFilms = CrateFilms,
		FilmClock = FilmClock,
		GameSounds = {
			hush = function(isOn: boolean)
				isHushed = isOn
				wasHushed = wasHushed or isOn
			end,
		},
		KingpinKit = {
			open = function(_, _, isLight: boolean)
				assert(not case.isUnreadable, "a text is missing")
				assert(
					isLight == (case.isPhone == true),
					"the large pictures go to phones, or the small ones to the others"
				)
				return if case.hasNone then nil else {}
			end,
			load = function(_, ready: () -> ())
				onReady = ready
			end,
		},
		KingpinFilm = {
			new = function()
				assert(not case.isTorn, "a model is missing")
				isCleared = false
				return {
					draw = function(seconds: number)
						last = seconds
						apart = math.max(apart, math.abs(sound.TimePosition - seconds))
						assert(not case.breaks or seconds < case.breaks, "a piece is missing")
					end,
					warm = function() end,
					isReady = function()
						return now >= (case.shows or 0)
					end,
					clear = function()
						isCleared = true
					end,
				}
			end,
		},
		SkipCover = {
			add = function()
				return {
					isSkipped = function()
						return case.skips ~= nil and now >= case.skips
					end,
					listen = function() end,
					close = function() end,
				}
			end,
		},
		TvScale = { fit = function() end },
	}
	local CrateFilm = luau.load(fs.readFile("src/client/CrateFilm.luau"), {
		environment = {
			game = {
				GetService = function(_, name: string)
					return services[name]
				end,
			},
			script = { Parent = named() },
			require = function(name: string)
				return stubs[name]
			end,
			os = {
				clock = function()
					return now
				end,
			},
			task = {
				spawn = function(run: (...any) -> (), ...: any)
					run(...)
				end,
			},
			warn = function() end,
			Instance = { new = make },
			Color3 = anything(),
			UDim2 = anything(),
			Vector2 = anything(),
			Enum = {
				CoreGuiType = { Chat = "Chat", PlayerList = "PlayerList" },
				PreferredInput = { Touch = "Touch" },
				ZIndexBehavior = {},
			},
		},
	})()
	local played = CrateFilm.play(FILM, {}, function()
		return case.called ~= nil and now >= case.called
	end)
	return {
		played = played,
		took = now,
		apart = apart,
		-- The black goes with the screen it is in.
		left = if case.hasNone or case.isUnreadable then left else left - 1,
		last = last,
		isHushed = isHushed,
		wasHushed = wasHushed,
		isCleared = isCleared,
		windows = windows,
	}
end

local function isNear(value: number, wanted: number): boolean
	return math.abs(value - wanted) < 0.1
end

local whole = try({ loads = 1 })
assert(whole.played and isNear(whole.took, 11), `it loads for 1 second and plays for 10, not {whole.took} in all`)
assert(isNear(whole.last, 10), "it ends early")
assert(whole.wasHushed, "the hangar's sounds go on under the film")
assert(whole.apart < 0.1, "the sound isn't in time with the picture")
assert(try({ loads = 1, isPhone = true }).played, "a phone doesn't get the film")
local never = try({ loads = math.huge })
assert(not never.played and never.took < 5, "without its pictures the short scene has to come within 5 seconds")
assert(not never.wasHushed, "the hangar goes silent without a film")
-- Pictures that are loaded take a moment more until they show. The film waits for them behind the black.
local slow = try({ loads = 1, shows = 2 })
assert(slow.played and isNear(slow.took, 12) and slow.apart < 0.1, "it starts before its first pictures show")
local hidden = try({ loads = 1, shows = math.huge })
assert(not hidden.played and hidden.took < 5, "a film whose pictures never show doesn't make way for the short scene")
local absent = try({ loads = 1, hasNone = true })
assert(not absent.played and absent.took == 0, "a place without the film's models doesn't show the short scene at once")
local unreadable = try({ loads = 1, isUnreadable = true })
assert(
	not unreadable.played and unreadable.took == 0,
	"a place without one of the film's texts doesn't show the short scene at once"
)
local skipped = try({ loads = 1, skips = 3 })
assert(skipped.played and isNear(skipped.took, 3), "a press doesn't skip it")
local impatient = try({ loads = math.huge, skips = 2 })
assert(impatient.played and isNear(impatient.took, 2), "a press while it loads starts the short scene instead")
local called = try({ loads = 1, called = 5 })
assert(called.played and isNear(called.took, 5), "it goes on while the player is needed in their mech")
local broken = try({ loads = 1, breaks = 4 })
assert(not broken.played and isNear(broken.took, 5), "a film that breaks doesn't make way for the short scene")
local torn = try({ loads = 1, isTorn = true })
assert(not torn.played and torn.took <= 1, "a film that can't be built doesn't make way for the short scene")
local all = {
	torn = torn,
	whole = whole,
	never = never,
	slow = slow,
	hidden = hidden,
	absent = absent,
	unreadable = unreadable,
	skipped = skipped,
	called = called,
	broken = broken,
}
for name, result in all do
	assert(result.left == 0, `{name}: something stays behind on the screen`)
	assert(result.isCleared, `{name}: the player doesn't get the camera and the light back`)
	assert(not result.isHushed, `{name}: the hangar stays silent`)
	assert(result.windows.Chat and not result.windows.PlayerList, `{name}: the chat or the list of players changed`)
end
-- The crate's fire turns from white to the color of the grade. Justin asked on 2026-12-25 that it does so smoothly: over a
-- second or more, never by a visible step from one picture to the next, and never through the color of another grade.
local clamp = function(x: number): number
	return math.clamp(x, 0, 1)
end
local KingpinLamps = luau.load(fs.readFile("src/client/KingpinLamps.luau"), {
	debugName = "KingpinLamps",
	environment = {
		Color3 = roblox.Color3,
		script = { Parent = {
			WaitForChild = function()
				return nil
			end,
		} },
		require = function()
			return { clamp = clamp, ease = clamp, mix = clamp }
		end,
	},
})()
local FALL = 2.4 -- how long the crate falls beside us, in seconds
for _, own in { "FF2D2D", "38D430", "3D8BFF", "B04DFF" } do
	local color = roblox.Color3.fromHex(own)
	local last, began, ended = nil, nil, nil
	for picture = 0, FALL * 60 do
		local t = picture / 60
		local turned = KingpinLamps.fireTurned(t)
		local now = KingpinLamps.fireColor(turned, color)
		if last then
			local step = math.max(math.abs(now.R - last.R), math.abs(now.G - last.G), math.abs(now.B - last.B))
			assert(step < 0.03, `the fire jumps by {step} on the way to {own}, {t} s into the fall`)
		end
		if turned > 0 then
			began = began or t
		end
		if turned >= 1 then
			ended = ended or t
		end
		last = now
	end
	assert(began and ended and ended - began >= 1, `the fire has no full second to turn to {own}`)
	local halfway = KingpinLamps.fireColor(0.5, color)
	assert(
		math.min(halfway.R, halfway.G, halfway.B) > 0.6,
		`halfway to {own} the fire is a color of its own, not white heat`
	)
end
print("ok: a crate's film plays, can be skipped and never holds the player")

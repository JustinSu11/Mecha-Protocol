--!strict
-- Justin approved a film for the railgun of a Kingpin crate on 2026-12-25. It has to end by itself, the player can skip
-- it, it never keeps them from their mech, and whoever can't load it gets the short scene of 5 seconds.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local CrateFilms = require("../src/shared/CrateFilms")
local Crates = require("../src/shared/Crates")
local Parts = require("../src/shared/Parts")

for id, films in CrateFilms.list do
	for part, film in films do
		local grade = Parts.list[part].grade
		assert(
			grade == 12 and (Crates.list[id].odds[grade] or 0) > 0,
			`{part} never comes out of a {id} as the top part`
		)
		-- Roblox takes videos of up to 5 minutes.
		assert(film.length > 0 and film.length <= 300, `the film of {part} is too long for Roblox`)
	end
end

-- Without an uploaded video everything stays as it was.
local entry = CrateFilms.list.Kingpin.ForbiddenRailgun
local wasVideo = entry.video
entry.video = 0
assert(CrateFilms.find("Kingpin", "ForbiddenRailgun") == nil, "a film without a video plays")
assert(CrateFilms.openingTime("Kingpin", "ForbiddenRailgun") == 5, "the alert waits for a film that isn't there")
-- With one, the alert waits until the film is over, even if it had to load first.
entry.video = 7
assert(CrateFilms.find("Kingpin", "ForbiddenRailgun") == entry)
assert(CrateFilms.openingTime("Kingpin", "ForbiddenRailgun") >= entry.length + CrateFilms.LONGEST_WAIT)
assert(CrateFilms.openingTime("Kingpin", "GodRailgun") == 5, "another part waits for the film")
assert(CrateFilms.openingTime("Rustbox", "JunkCannon") == 5, "another crate waits for the film")
entry.video = wasVideo

-- Plays the real player with a stand-in for the video, 30 pictures a second.
type Case = { loads: number, sticks: number?, skips: number?, called: number? }
type Result = { played: boolean, took: number, apart: number, left: number, isHushed: boolean, wasHushed: boolean }
local FILM = { video = 7, sound = 8, volume = 0.5, length = 10 }
local STEP = 1 / 30

local function try(case: Case): Result
	local now, left = 0, 0
	local isHushed, wasHushed, apart = false, false, 0
	local video: any, sound: any = nil, nil
	local ended: { () -> () } = {}
	local function anything(): any
		return setmetatable({}, {
			__index = function()
				return anything
			end,
		})
	end
	local function make(class: string): any
		left += 1
		local made: any = { TimePosition = 0, IsLoaded = false, isPlaying = false }
		made.Play = function()
			made.isPlaying = true
		end
		made.Destroy = function()
			left -= 1
		end
		if class == "VideoFrame" then
			video = made
			made.Ended = {
				Connect = function(_, listener)
					table.insert(ended, listener)
				end,
			}
		elseif class == "Sound" then
			sound = made
		end
		return made
	end
	local function named()
		return {
			WaitForChild = function(_, name: string)
				return name
			end,
		}
	end
	local services: { [string]: any } = {
		Players = { LocalPlayer = named() },
		ReplicatedStorage = { WaitForChild = named },
		SoundService = {},
		RunService = {
			PreRender = {
				Wait = function()
					now += STEP
					assert(now < 60, "it never ends")
					video.IsLoaded = now >= case.loads
					if sound.isPlaying then
						sound.TimePosition += STEP
					end
					if video.isPlaying and (not case.sticks or video.TimePosition < case.sticks) then
						video.TimePosition += STEP
						if video.TimePosition >= FILM.length then
							for _, listener in ended do
								listener()
							end
						end
					end
					-- One picture is allowed to pass before the sound follows.
					if video.isPlaying then
						apart = math.max(apart, math.abs(sound.TimePosition - video.TimePosition))
					end
				end,
			},
		},
	}
	local stubs: { [string]: any } = {
		CrateFilms = CrateFilms,
		GameSounds = {
			hush = function(isOn: boolean)
				isHushed = isOn
				wasHushed = wasHushed or isOn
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
			Instance = { new = make },
			Color3 = anything(),
			UDim2 = anything(),
			Vector2 = anything(),
			Enum = setmetatable({}, {
				__index = function()
					return {}
				end,
			}),
		},
	})()
	local played = CrateFilm.play(FILM, function()
		return case.called ~= nil and now >= case.called
	end)
	-- What is inside the screen goes with it: the black, the video and its shape.
	return {
		played = played,
		took = now,
		apart = apart,
		left = left - 3,
		isHushed = isHushed,
		wasHushed = wasHushed,
	}
end

local function isNear(value: number, wanted: number): boolean
	return math.abs(value - wanted) < 0.1
end

local whole = try({ loads = 1 })
assert(whole.played and isNear(whole.took, 11), `it loads for 1 second and plays for 10, not {whole.took} in all`)
assert(whole.wasHushed, "the hangar's sounds go on under the film")
assert(whole.apart < 0.1, "the sound isn't in time with the picture")
local never = try({ loads = math.huge })
assert(not never.played and never.took < 5, "without the video the short scene has to come within 5 seconds")
assert(not never.wasHushed, "the hangar goes silent without a film")
local skipped = try({ loads = 1, skips = 3 })
assert(skipped.played and isNear(skipped.took, 3), "a press doesn't skip it")
local impatient = try({ loads = math.huge, skips = 2 })
assert(impatient.played and isNear(impatient.took, 2), "a press while it loads starts the short scene instead")
local called = try({ loads = 1, called = 5 })
assert(called.played and isNear(called.took, 5), "it goes on while the player is needed in their mech")
local stuck = try({ loads = 1, sticks = 4 })
assert(stuck.played and stuck.took < 20, "a video that gets stuck holds the player")
assert(stuck.apart < 0.25, "the sound runs away from a video that got stuck")
for name, result in { whole = whole, never = never, skipped = skipped, called = called, stuck = stuck } do
	assert(result.left == 0, `{name}: something stays behind on the screen`)
	assert(not result.isHushed, `{name}: the hangar stays silent`)
end
print("ok: a crate's film plays, can be skipped and never holds the player")

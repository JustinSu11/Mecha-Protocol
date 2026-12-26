--!strict
-- Nobody may see a shot of a crate's film without its pictures. They keep loading while it plays, so however fast the line
-- is, the film only starts once every picture that is still on its way comes before its shot.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")

local function named(): any
	return {
		WaitForChild = function(_, name: string): string
			return name
		end,
	}
end
-- A folder whose children are its names, for what is required and for what is only passed on.
local shared: any = {
	WaitForChild = function(_, name: string): any
		return if name == "Shared" then named() else name
	end,
}
local stubs: { [string]: any } = { FilmKit = {}, Grades = {}, Parts = {}, Skies = {}, FilmPlace = {}, FilmTracks = {} }
local now = 0
local onPreload: (wanted: { any }, onLoaded: (string, any) -> ()) -> ()
local SUCCESS, FAILURE = {}, {}
local function open(path: string): any
	return luau.load(fs.readFile(path), {
		environment = setmetatable({
			CFrame = roblox.CFrame,
			Vector3 = roblox.Vector3,
			Color3 = roblox.Color3,
			script = { Parent = named() },
			require = function(name: string): any
				return stubs[name] or {}
			end,
			game = {
				GetService = function(_, name: string): any
					return if name == "ReplicatedStorage"
						then shared
						else {
							PreloadAsync = function(_, wanted: { any }, onLoaded: (string, any) -> ())
								onPreload(wanted, onLoaded)
							end,
						}
				end,
			},
			Instance = {
				new = function(class: string): any
					return { ClassName = class }
				end,
			},
			Enum = { AssetFetchStatus = { Success = SUCCESS } },
			task = {
				spawn = function(run: () -> ())
					run()
				end,
				wait = function(long: number)
					now += long
				end,
			},
			os = {
				clock = function(): number
					return now
				end,
			},
		}, { __index = getfenv() }),
	})()
end
local CrateFilms = open("src/shared/CrateFilms.luau")
local KingpinShots = open("src/client/KingpinShots.luau")
stubs.CrateFilms, stubs.KingpinShots = CrateFilms, KingpinShots
-- Every picture with an ID of its own, also before they are uploaded.
local ids: { [string]: number }, nameOf, count = {}, {}, 0
for name in open("src/client/KingpinPictures.luau") do
	count += 1
	ids[name] = 1000 + count
	nameOf[`rbxassetid://{1000 + count}`] = name
end
stubs.KingpinPictures = ids
local KingpinKit = open("src/client/KingpinKit.luau")
local kit = { plates = serde.decode("json", fs.readFile("src/shared/KingpinFilm/Plates.txt")) }
-- What phones show instead: the large pictures at half the size, on sheets of their own.
local function halve()
	for _, plate in kit.plates do
		for key, value in plate.light or {} do
			plate[key] = value
		end
	end
end

-- When each picture has to be there, by its name: a third of a second before the film first shows a part of it, or as its shot starts.
local function neededAt(name: string): number
	for _, shot in KingpinShots.SHOTS do
		for _, runs in { shot.front or {}, shot.back or {} } do
			for _, run in runs do
				local own, number = string.match(name, "^(%w+)%-%a*%-?(%d+)$")
				if own == run then
					local plate = kit.plates[run]
					local first = plate.t[((tonumber(number) or 1) - 1) * plate.cols * plate.rows + 1]
					return math.max(shot.at, first - 1 / 3)
				end
			end
		end
	end
	return if string.find(name, "^sky%-show") then 22.3 elseif string.find(name, "^gun%-") then 17.45 else 0
end

-- Loads them one after the other, each in this many seconds. `broken` can't be loaded.
local function try(pace: number, broken: string?): (number?, { [string]: number })
	now = 0
	local started: number? = nil
	local came: { [string]: number } = {}
	onPreload = function(wanted, onLoaded)
		for _, one in wanted do
			if one.ClassName == "ImageLabel" then
				now += pace
				local name = nameOf[one.Image]
				came[name] = now
				onLoaded(one.Image, if name == broken then FAILURE else SUCCESS)
			end
		end
	end
	KingpinKit.load(kit, function()
		assert(not started, "the film starts twice")
		started = now
	end)
	return started, came
end

local function check(isPhone: boolean): number
	local all = 0
	for _, pace in { 0.001, 0.02, 0.05, 0.08, 0.12, 0.5 } do
		local started, came = try(pace)
		assert(started, `at {pace} s for a picture the film never starts`)
		all = 0
		for name, at in came do
			all += 1
			-- All pictures at once fill 1.7 GB, so on a good line (22 a second in Studio on 2026-12-26) none comes long before its shot.
			local early = started + neededAt(name) - at
			assert(
				at <= started or pace > 1 / 22 or early < 10,
				`at {pace} s for a picture, {name} comes {early} s early`
			)
			local turn = started + neededAt(name)
			assert(at <= turn + 1e-6, `at {pace} s for a picture, {name} comes {at - turn} s too late`)
			assert(isPhone or not string.find(name, "light"), `{name} loads though only phones show it`)
			local plate = kit.plates[string.match(name, "^%w+") or ""]
			assert(not isPhone or not (plate and plate.light) or string.find(name, "light"), `a phone loads {name}`)
		end
	end
	local quick = try(0.02)
	assert(quick and quick < 0.02 * all / 2, "on a fast line the film waits for pictures that would come in time")
	return all
end
local everything = check(false)
local without, came = try(0.02, "sky-day1-1")
assert(without == nil, "the film plays though one of its first pictures can't be loaded")
local after = 0
for _, at in came do
	after += if at > came["sky-day1-1"] then 1 else 0
end
assert(after == 0, `{after} pictures still fill the memory for a film that never plays`)
-- One that breaks later must not take the others with it.
local later = select(2, try(0.02, "buildx-1"))
for name in ids do
	assert(later[name] or string.find(name, "light"), `{name} never loads because another picture is broken`)
end
-- Both together are all there are, and a phone loads far fewer.
halve()
local few = check(true)
local lights = 0
for name in ids do
	lights += if string.find(name, "light") then 1 else 0
end
assert(everything + lights == count, `only {everything} and {lights} of {count} pictures are loaded`)
assert(few < 0.75 * everything, `a phone loads {few} pictures, the others {everything}`)
print("ok: a crate's film never shows a shot without its pictures")

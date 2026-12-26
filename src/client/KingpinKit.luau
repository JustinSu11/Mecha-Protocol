--!strict
-- Gathers what the Kingpin film is made of. The models and their surfaces are in ReplicatedStorage.CrateFilms.Kingpin of
-- the place, the pictures are on Roblox (KingpinPictures), and the movements are the texts in Shared.KingpinFilm.
local ContentProvider = game:GetService("ContentProvider")
local EncodingService = game:GetService("EncodingService")
local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local CrateFilms = require(Shared:WaitForChild("CrateFilms"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Skies = require(Shared:WaitForChild("Skies"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmPlace = require(Shared:WaitForChild("FilmPlace"))
local FilmTracks = require(Shared:WaitForChild("FilmTracks"))
local KingpinPictures = require(script.Parent:WaitForChild("KingpinPictures"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))

local KingpinKit = {}

local PART = "ForbiddenRailgun"
-- The color of the yard's floor, for the pieces that break out of it.
local GROUND = Color3.fromHex("827D74")
-- A picture has to be there this many seconds before the film shows it.
local EARLY = 0.5
-- Once the film plays, a picture loads this many seconds before it has to, not sooner: a picture that has loaded stays in memory for
-- a while, and all of them together fill 1.7 GB.
local LEAD = 5
-- So many load at the same time.
local AT_ONCE = 24

local function text(name: string): string
	-- No waiting: a text that isn't there by now never comes, and the player would be stuck in the opening.
	local texts = Shared:FindFirstChild("KingpinFilm")
	local value = texts and texts:FindFirstChild(name)
	assert(value and value:IsA("StringValue"), `the film has no text {name}`)
	return value.Value
end

local function picture(name: string): string
	return `rbxassetid://{KingpinPictures[name]}`
end

-- The name of a run's sheet. Those with the pictures at half the size have their own.
local function sheetName(plates: FilmKit.Plates, run: string, number: number): string
	local plate = plates[run]
	return if plate.light and plate.light.w == plate.w then `{run}-light-{number}` else `{run}-{number}`
end

-- Everything for a film that plays at `frame`, with its pictures in `gui`. `isLight` takes the large pictures at half the size, which
-- need a quarter of the memory. Nil if this place doesn't have the models. Raises an error if something else is missing or can't
-- be read.
function KingpinKit.open(frame: CFrame, gui: ScreenGui, isLight: boolean): FilmKit.Kit?
	local films = ReplicatedStorage:FindFirstChild("CrateFilms")
	local models = films and films:FindFirstChild("Kingpin")
	local surfaces = models and models:FindFirstChild("Surfaces")
	if not models or not surfaces then
		return nil
	end
	local pieces: FilmKit.Pieces = HttpService:JSONDecode(text("Pieces"))
	local plates: FilmKit.Plates = HttpService:JSONDecode(text("Plates"))
	for _, plate in plates do
		local light = plate.light
		if isLight and light then
			plate.w, plate.h, plate.cols, plate.rows = light.w, light.h, light.cols, light.rows
			plate.px, plate.py = light.px, light.py
		end
	end
	local digits: FilmKit.Digits = HttpService:JSONDecode(text("Digits"))
	local heads: FilmTracks.Heads = HttpService:JSONDecode(text("Heads"))
	local packed = EncodingService:Base64Decode(buffer.fromstring(text("Tracks1") .. text("Tracks2")))
	local sky, grade = Skies.list.Clear, Parts.list[PART].grade
	return {
		mesh = function(name)
			local mesh = models:FindFirstChild(name)
			assert(mesh and mesh:IsA("MeshPart"), `the film has no model {name}`)
			return mesh:Clone()
		end,
		surface = function(name)
			local surface = surfaces:FindFirstChild(name)
			assert(surface and surface:IsA("SurfaceAppearance"), `the film has no surface {name}`)
			return surface:Clone()
		end,
		picture = function(name)
			local run, number = string.match(name, "^(%w+)%-(%d+)$")
			return picture(if run and plates[run] then sheetName(plates, run, tonumber(number) or 1) else name)
		end,
		pane = function()
			local pane = models:FindFirstChild("Pane")
			assert(pane and pane:IsA("SpecialMesh"), "the film has no model Pane")
			return pane:Clone()
		end,
		pieces = pieces,
		plates = plates,
		digits = digits,
		number = FilmPlace.number(frame),
		heads = heads,
		tracks = EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd),
		day = {
			grade = sky.grade,
			ambient = sky.ambient,
			outdoors = sky.outdoors,
			sun = sky.sun,
			specular = Skies.SPECULAR,
			diffuse = Skies.DIFFUSE,
			exposure = Skies.EXPOSURE,
		},
		frame = frame,
		gui = gui,
		color = Color3.fromHex(Grades.colors[grade]),
		groundColor = GROUND,
		label = { grade = Grades.shown[grade], type = "Weapon · Railgun", name = Parts.list[PART].name },
	}
end

-- Loads the models and all pictures, those that are needed first in front. Calls `onReady` once the film can start and every
-- picture still comes before its turn, or never if one couldn't be loaded until then.
function KingpinKit.load(kit: FilmKit.Kit, onReady: () -> ())
	-- The second of the film each picture is needed at. What no shot names is the first sky and what lies over everything.
	local turns: { [string]: number } = {}
	local function need(name: string, at: number)
		turns[name] = math.min(turns[name] or math.huge, at)
	end
	for _, shot in KingpinShots.SHOTS do
		for _, layers in { shot.front or {}, shot.back or {} } do
			for _, name in layers do
				local plate = kit.plates[name]
				local per = plate.cols * plate.rows
				for sheet = 1, math.ceil(#plate.t / per) do
					need(sheetName(kit.plates, name, sheet), math.max(shot.at, plate.t[(sheet - 1) * per + 1] - EARLY))
				end
			end
		end
		-- Its sky, and what metal reflects in it.
		for name in KingpinPictures do
			if (shot.pane and string.find(name, `^sky%-{shot.pane}`)) or string.find(name, `^{shot.mirror}%-`) then
				need(name, shot.at)
			end
		end
	end
	local order: { string } = {}
	for name in KingpinPictures do
		-- A run has its pictures twice, and this film shows only the ones or the others.
		if turns[name] or not kit.plates[string.match(name, "^%w+") or ""] then
			need(name, turns[name] or 0)
			table.insert(order, name)
		end
	end
	table.sort(order, function(a, b)
		return if turns[a] == turns[b] then a < b else turns[a] < turns[b]
	end)

	local missing: { [string]: boolean } = {}
	for _, name in order do
		missing[name] = true
	end
	local asked, done, hasModels, hasFailed, hasBegun = os.clock(), 0, false, false, false
	-- When each picture may load, once the film plays.
	local loadAt: { [string]: number } = {}
	-- Roblox only loads instances ahead, not addresses (tried in Studio on 2026-12-26).
	local function fetch(thing: Instance)
		ContentProvider:PreloadAsync({ thing }, function(_, status: Enum.AssetFetchStatus)
			if status ~= Enum.AssetFetchStatus.Success then
				hasFailed = true
			end
		end)
	end
	local function start()
		if hasBegun or hasFailed or not hasModels or done == 0 then
			return
		end
		local left: { number } = {}
		for _, name in order do
			if missing[name] then
				table.insert(left, turns[name])
			end
		end
		local pace = (os.clock() - asked) / done
		if not CrateFilms.comesInTime(left, pace) then
			return
		end
		hasBegun = true
		-- From the last one back, so that a slow line begins early enough for many pictures in a row.
		local latest = math.huge
		for i = #order, 1, -1 do
			latest = math.min(latest, turns[order[i]]) - pace
			loadAt[order[i]] = os.clock() + latest - LEAD
		end
		onReady()
	end
	task.spawn(function()
		fetch(ReplicatedStorage:WaitForChild("CrateFilms"))
		hasModels = true
		start()
	end)
	local taken = 0
	local function work()
		-- Without one of its first pictures the film never plays. Then nobody waits for the others, and all at once they would fill a
		-- phone's memory.
		while taken < #order and (hasBegun or not hasFailed) do
			taken += 1
			local name = order[taken]
			while (loadAt[name] or 0) > os.clock() do
				task.wait(0.1)
			end
			local label = Instance.new("ImageLabel")
			label.Image = picture(name)
			fetch(label)
			missing[name] = nil
			done += 1
			start()
		end
	end
	for _ = 1, AT_ONCE do
		task.spawn(work)
	end
end

return KingpinKit

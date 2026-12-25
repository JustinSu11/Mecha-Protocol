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
-- The first shot has few pictures, so the film can start once those of the next two are there too. The others keep loading
-- while it plays, each long before its turn.
local FIRST_SHOTS = 3

local function text(name: string): string
	local value = Shared:WaitForChild("KingpinFilm"):WaitForChild(name)
	assert(value:IsA("StringValue"), `{name} isn't a text`)
	return value.Value
end

local function picture(name: string): string
	return `rbxassetid://{KingpinPictures[name]}`
end

-- Everything for a film that plays at `frame`, with its pictures in `gui`. Nil if this place doesn't have the models.
function KingpinKit.open(frame: CFrame, gui: ScreenGui): FilmKit.Kit?
	local films = ReplicatedStorage:FindFirstChild("CrateFilms")
	local models = films and films:FindFirstChild("Kingpin")
	local surfaces = models and models:FindFirstChild("Surfaces")
	if not models or not surfaces then
		return nil
	end
	local pieces: FilmKit.Pieces = HttpService:JSONDecode(text("Pieces"))
	local plates: FilmKit.Plates = HttpService:JSONDecode(text("Plates"))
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
		picture = picture,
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

-- Loads the models and all pictures, those of the first shots first. Calls `onReady` once the film can start: on a slow line only
-- when everything is there, so that no shot plays without its pictures.
function KingpinKit.load(kit: FilmKit.Kit, onReady: () -> ())
	local films = ReplicatedStorage:WaitForChild("CrateFilms")
	local first: { Instance | string } = { films }
	local rest: { Instance | string } = {}
	local turns: { number } = {}
	local sorted: { [string]: boolean } = {}
	local function sort(name: string, number: number)
		sorted[name] = true
		if number <= FIRST_SHOTS then
			table.insert(first, picture(name))
		else
			table.insert(rest, picture(name))
			table.insert(turns, KingpinShots.SHOTS[number].at)
		end
	end
	for number, shot in KingpinShots.SHOTS do
		for _, layers in { shot.front or {}, shot.back or {} } do
			for _, name in layers do
				local plate = kit.plates[name]
				for sheet = 1, math.ceil(#plate.t / (plate.cols * plate.rows)) do
					sort(`{name}-{sheet}`, number)
				end
			end
		end
		-- Its sky, and what metal reflects in it.
		for name in KingpinPictures do
			local isSky = shot.pane and string.find(name, `^sky%-{shot.pane}`)
			if not sorted[name] and (isSky or string.find(name, `^{shot.mirror}%-`)) then
				sort(name, number)
			end
		end
	end
	-- What is left are the sun, the dark corners, the hot ground and the digits, which the first shots need.
	for name in KingpinPictures do
		if not sorted[name] then
			sort(name, 1)
		end
	end
	local started = os.clock()
	ContentProvider:PreloadAsync(first)
	local isInTime = CrateFilms.comesInTime(turns, (os.clock() - started) / #first)
	if isInTime then
		onReady()
	end
	ContentProvider:PreloadAsync(rest)
	if not isInTime then
		onReady()
	end
end

return KingpinKit

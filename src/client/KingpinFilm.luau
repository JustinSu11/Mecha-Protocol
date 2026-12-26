--!strict
-- The film of a Kingpin crate, played in the world. Every camera, crate, stone and gun piece moves as in the film that
-- was approved, copied from it moment by moment. Crate, broken ground, gun, letters and yard are real 3D. Fire, smoke,
-- dust and the black hole are pictures, in front of the 3D or behind it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FilmTracks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FilmTracks"))
local FilmClearing = require(script.Parent:WaitForChild("FilmClearing"))
local FilmHaze = require(script.Parent:WaitForChild("FilmHaze"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmLayers = require(script.Parent:WaitForChild("FilmLayers"))
local FilmLight = require(script.Parent:WaitForChild("FilmLight"))
local FilmNameCard = require(script.Parent:WaitForChild("FilmNameCard"))
local FilmSky = require(script.Parent:WaitForChild("FilmSky"))
local FilmSparks = require(script.Parent:WaitForChild("FilmSparks"))
local FilmWide = require(script.Parent:WaitForChild("FilmWide"))
local KingpinCrate = require(script.Parent:WaitForChild("KingpinCrate"))
local KingpinGround = require(script.Parent:WaitForChild("KingpinGround"))
local KingpinGun = require(script.Parent:WaitForChild("KingpinGun"))
local KingpinLamps = require(script.Parent:WaitForChild("KingpinLamps"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local KingpinFilm = {}

export type Film = {
	-- Shows the film as it is this many seconds in. Any moment can follow any other.
	draw: (seconds: number) -> (),
	-- Loads the pictures of this shot and the next two ahead of time.
	load: (shotNumber: number) -> (),
	-- While the pictures load, with something over the screen: shows each thing of the film for a few frames, close up. Roblox
	-- only loads the surface of a model once it is seen.
	warm: () -> (),
	-- Whether the pictures of the first shot are on the screen. Only counts after `draw(0)`.
	isReady: () -> boolean,
	-- Removes everything and puts the light and the camera back.
	clear: () -> (),
	lasts: number,
}

-- The gun's pieces come into the world, unseen, from the first to the second of these moments of the shot before it.
local GUN_COMES = { 0.8, 3 }
-- The pieces of the crate and of the broken ground come unseen too, and go again, in these seconds of the film.
local CRATE_COMES, GROUND_COMES, BOTH_GO = { 1.2, 2.6 }, { 5.3, 7.3 }, { 18, 21.5 }
-- And those of the letters.
local LETTERS_COME = { 19.9, 21.9 }
-- These moments have everything close up: the crate, the broken ground, the gun on its own and the gun over the letters. Each
-- shows for this many frames.
local GLANCES, GLANCE = { 10.5, 8.6, 19.6, 25 }, 10
-- The name card comes in this long after the last shot starts.
local CARD_AFTER = 0.72

local function passed(span: { number }, seconds: number): number
	return FilmKit.clamp((seconds - span[1]) / (span[2] - span[1]))
end

-- The share of the crate's and the ground's pieces that are in the world at this second.
local function present(comes: { number }, seconds: number): number
	return passed(comes, seconds) - passed(BOTH_GO, seconds)
end

local function clear(stage: FilmKit.Stage)
	for i = #stage.undo, 1, -1 do
		pcall(stage.undo[i])
	end
	table.clear(stage.undo)
end

local function build(stage: FilmKit.Stage): Film
	local kit, camera = stage.kit, workspace.CurrentCamera

	-- Where the shots play.
	local frame = kit.frame
	local places: { [string]: CFrame } = {
		yard = frame,
		-- Farther from the gate, so that the sky is open over the letters.
		out = frame * CFrame.new(0, 0, -KingpinShots.OUT),
		sky = CFrame.new(frame.Position + Vector3.new(0, 8000, 0)) * frame.Rotation,
		void = CFrame.new(frame.Position + Vector3.new(0, 14000, 0)),
	}
	local shots = FilmTracks.openAll(kit.tracks, kit.heads)

	-- All that moves in a frame is moved at once, at its end.
	local moveParts: { BasePart } = {}
	local moveTo: { CFrame } = {}
	local function move(part: BasePart, place: CFrame)
		table.insert(moveParts, part)
		table.insert(moveTo, place)
	end
	-- Where pieces wait that are too small to see.
	local away = CFrame.new(0, -5000, 0) + frame.Position

	local crate = KingpinCrate.new(stage, move, shots)
	local ground = KingpinGround.new(stage, move, away, shots)
	local gun = KingpinGun.new(stage, move, away)
	local layers = FilmLayers.new(stage)
	local card = FilmNameCard.new(stage)
	local light = FilmLight.new(stage, camera, { crate.group, ground.group, gun.waiting })
	local bringCrate, bringGround = FilmKit.trickle(stage, crate.group), FilmKit.trickle(stage, ground.group)
	local bringLetters = FilmKit.trickle(stage, gun.words)
	local sparks = FilmSparks.new(stage)
	local sky = FilmSky.new(stage, camera)
	local haze = FilmHaze.new(stage, places.yard)
	local spots: { FilmClearing.Spot } = {}
	for i, box in KingpinShots.CLEAR do
		spots[i] = { place = places[box.place], low = box.low, high = box.high }
	end
	local clearing = FilmClearing.new(stage, spots)
	local wide = FilmWide.new(stage, places.yard)

	local lastShot: KingpinShots.Shot? = nil
	local function draw(seconds: number)
		seconds = math.clamp(seconds, 0, KingpinShots.LASTS - 1e-3)
		local shot, number = KingpinShots.SHOTS[1], 1
		for i, one in KingpinShots.SHOTS do
			if seconds >= one.at then
				shot, number = one, i
			end
		end
		layers.load(number)
		light.begin()
		local t, id, place = seconds - shot.at, shot.name, places[shot.place]
		local tracks = shots[id]
		local track = tracks.track
		local x = t * tracks.rate
		local base = if shot.lifted then place * CFrame.new(0, KingpinShots.LIFT, 0) else place
		table.clear(moveParts)
		table.clear(moveTo)

		-- The camera. Studio takes it back while nothing plays, and drops its roll.
		camera.CameraType = Enum.CameraType.Scriptable
		camera.FieldOfView = FilmTracks.at(track.cam, x, 7)
		camera.CFrame = base * FilmTracks.pose(FilmTracks.vec(track.cam, x, 0), FilmTracks.turn(track.cam, x, 3))
		camera.Focus = camera.CFrame * CFrame.new(0, 0, -60)

		-- The light and the sky.
		if lastShot ~= shot then
			lastShot = shot
			light.enter(shot)
			clearing()
			wide.enter(shot)
			FilmKit.show(stage, gun.group, track.gunp ~= nil or id == "rise")
		end
		if id == "day" then
			light.day(FilmSky.dark(t))
		else
			light.shot(track.P, x, seconds, place)
		end
		sky.behind(shot, t, if id == "fall" then FilmTracks.vec(track.sun, x, 0) else nil)
		haze.draw(shot, seconds, if id == "day" then FilmSky.dark(t) else 1, camera)

		-- The things. The lamps stand around the crate or the gun.
		local around = base
		if track.crate then
			around = crate.draw(shot, tracks, x, base)
		elseif id == "day" and t > CRATE_COMES[1] then
			crate.draw(shot, shots.fall, 0, away)
		end
		crate.shade(seconds)
		bringCrate(present(CRATE_COMES, seconds))
		bringGround(present(GROUND_COMES, seconds))
		bringLetters(passed(LETTERS_COME, seconds))
		ground.draw(shot, seconds, base)
		if id == "rise" then
			gun.ready(FilmKit.clamp((t - GUN_COMES[1]) / (GUN_COMES[2] - GUN_COMES[1])), shots.build, places.void)
		end
		if track.gunp then
			gun.draw(shot, tracks, t, x, base)
			if id == "show" then
				around = base * CFrame.new(FilmTracks.vec(track.gunp, x, 0))
			end
		end
		if id == "show" then
			gun.drawLetters(seconds - KingpinShots.LETTERS)
		end
		light.lamps(around, base, seconds)
		light.finish()
		-- The hole takes the yard's light too.
		wide.dim(KingpinLamps.strength("floods", seconds))
		workspace:BulkMoveTo(moveParts, moveTo, Enum.BulkMoveMode.FireCFrameChanged)

		-- The pictures. The video's own light says how dark the corners are and how it flashes.
		layers.draw(shot, seconds, camera, tracks)
		local levels = track.P
		local flash = Color3.new(FilmTracks.at(levels, x, 1), FilmTracks.at(levels, x, 2), FilmTracks.at(levels, x, 3))
		layers.cover(
			FilmKit.clamp(FilmTracks.at(levels, x, 6) / 0.45),
			flash,
			FilmKit.clamp(FilmTracks.at(levels, x, 0))
		)
		local screen = TvScale.at(camera.ViewportSize)
		card.draw(seconds - KingpinShots.LETTERS - CARD_AFTER, screen.Y, layers.side(screen))
		sparks(if id == "build" then t else nil, base:ToObjectSpace(camera.CFrame), camera.FieldOfView, screen.Y)
	end

	local warmed = 0
	local function warm()
		draw(GLANCES[warmed // GLANCE % #GLANCES + 1])
		warmed += 1
	end
	local function isReady(): boolean
		local first = KingpinShots.SHOTS[1]
		return layers.isLoaded(first) and sky.isLoaded(first)
	end

	return {
		draw = draw,
		load = layers.load,
		warm = warm,
		isReady = isReady,
		clear = function()
			clear(stage)
		end,
		lasts = KingpinShots.LASTS,
	}
end

-- Raises an error if something is missing in the place, after it put everything back.
function KingpinFilm.new(kit: FilmKit.Kit): Film
	local folder = Instance.new("Folder")
	-- HangarLight leaves the light alone while this is there.
	folder.Name = "CrateFilm"
	folder.Parent = workspace
	local stage: FilmKit.Stage = { kit = kit, folder = folder, undo = {} }
	table.insert(stage.undo, function()
		folder:Destroy()
	end)
	local worked, made = pcall(build, stage)
	if not worked then
		clear(stage)
		error(made, 0)
	end
	return made
end

return KingpinFilm

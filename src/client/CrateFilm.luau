--!strict
-- Plays the film of a crate opening over the whole screen, with its sound beside it: see CrateFilms.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local CrateFilms = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CrateFilms"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local SkipCover = require(script.Parent:WaitForChild("SkipCover"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local CrateFilm = {}

-- The films are made in this shape. Other screens get black bars.
local SHAPE = 16 / 9
-- The sound jumps to the picture once they are this many seconds apart, such as after the video had to load.
local APART = 0.15

-- Returns when the film is over, skipped or `isOver` says so. Returns false if it didn't load in time.
function CrateFilm.play(film: CrateFilms.Film, isOver: () -> boolean): boolean
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	-- CrateScene finds an opening by this name.
	gui.Name = "CrateScene"
	gui.DisplayOrder = 10
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	local black = Instance.new("Frame")
	black.Size = UDim2.fromScale(1, 1)
	black.BackgroundColor3 = Color3.new()
	black.BorderSizePixel = 0
	black.ZIndex = 0
	black.Parent = gui
	local video = Instance.new("VideoFrame")
	video.AnchorPoint = Vector2.new(0.5, 0.5)
	video.Position = UDim2.fromScale(0.5, 0.5)
	video.Size = UDim2.fromScale(1, 1)
	video.BackgroundTransparency = 1
	video.Volume = 0
	video.Video = `rbxassetid://{film.video}`
	local shape = Instance.new("UIAspectRatioConstraint")
	shape.AspectRatio = SHAPE
	shape.Parent = video
	video.Parent = black
	-- The top right corner, because the film has the part's name at the top left and the grade along the bottom.
	local cover = SkipCover.add(gui, Vector2.new(1, 0))
	local sound = Instance.new("Sound")
	sound.Name = "CrateFilm"
	sound.SoundId = if film.sound ~= 0 then `rbxassetid://{film.sound}` else ""
	sound.Volume = film.volume
	sound.Parent = SoundService
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	cover.listen()

	local function isDone(): boolean
		return cover.isSkipped() or isOver()
	end
	local asked = os.clock()
	while not video.IsLoaded and not isDone() and os.clock() - asked < CrateFilms.LONGEST_WAIT do
		RunService.PreRender:Wait()
	end
	local isLoaded = video.IsLoaded
	if isLoaded then
		local ended = false
		video.Ended:Connect(function()
			ended = true
		end)
		GameSounds.hush(true)
		video:Play()
		sound:Play()
		-- A video that gets stuck doesn't hold the player.
		local latest = os.clock() + film.length + CrateFilms.LONGEST_WAIT
		while not ended and not isDone() and os.clock() < latest do
			if math.abs(sound.TimePosition - video.TimePosition) > APART then
				sound.TimePosition = video.TimePosition
			end
			RunService.PreRender:Wait()
		end
		GameSounds.hush(false)
	end
	local wasDone = isDone()
	cover.close()
	gui:Destroy()
	sound:Destroy()
	return isLoaded or wasDone
end

return CrateFilm

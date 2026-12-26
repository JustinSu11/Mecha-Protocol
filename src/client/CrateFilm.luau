--!strict
-- Plays the film of a crate opening in the yard, with its sound beside it: see CrateFilms.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local CrateFilms = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CrateFilms"))
local FilmClock = require(script.Parent:WaitForChild("FilmClock"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local KingpinFilm = require(script.Parent:WaitForChild("KingpinFilm"))
local KingpinKit = require(script.Parent:WaitForChild("KingpinKit"))
local SkipCover = require(script.Parent:WaitForChild("SkipCover"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local CrateFilm = {}

-- The sound jumps to the picture once they are this many seconds apart.
local APART = 0.15
-- How long the film takes to come out of black, and to go back into it, in seconds.
local FADE = 0.25
-- Roblox's own windows, which would cover the film.
local WINDOWS = { Enum.CoreGuiType.Chat, Enum.CoreGuiType.PlayerList }

local function newGui(name: string, order: number): ScreenGui
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = name
	gui.DisplayOrder = order
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Global
	return gui
end

-- Plays the film where a crate lands at `place`. Returns when it is over, skipped or `isOver` says so. Returns false if
-- it didn't load in time, or if something of it is missing.
function CrateFilm.play(film: CrateFilms.Film, place: CFrame, isOver: () -> boolean): boolean
	local pictures = newGui("CrateFilm", 9)
	-- Phones and tablets have less memory, and their screens are too small to show the difference.
	local isLight = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local isOpen, kit = pcall(KingpinKit.open, place, pictures, isLight)
	if not isOpen or not kit then
		if not isOpen then
			warn(`The crate's film can't be opened: {kit}`)
		end
		pictures:Destroy()
		return false
	end
	-- CrateScene finds an opening by this name.
	local gui = newGui("CrateScene", 10)
	local black = Instance.new("Frame")
	black.Size = UDim2.fromScale(1, 1)
	black.BackgroundColor3 = Color3.new()
	black.BorderSizePixel = 0
	black.ZIndex = 0
	black.Parent = gui
	-- The top right corner, because the film has the part's name at the top left and the grade along the bottom.
	local cover = SkipCover.add(gui, Vector2.new(1, 0))
	local sound = Instance.new("Sound")
	sound.Name = "CrateFilm"
	sound.SoundId = if film.sound ~= 0 then `rbxassetid://{film.sound}` else ""
	sound.Volume = film.volume
	sound.Parent = SoundService
	local screens = Players.LocalPlayer:WaitForChild("PlayerGui")
	pictures.Parent = screens
	gui.Parent = screens
	cover.listen()
	local shown: { Enum.CoreGuiType } = {}
	for _, window in WINDOWS do
		if StarterGui:GetCoreGuiEnabled(window) then
			table.insert(shown, window)
			StarterGui:SetCoreGuiEnabled(window, false)
		end
	end

	local function isDone(): boolean
		return cover.isSkipped() or isOver()
	end
	local isLoaded = false
	-- What still loads after a skip goes on: it is there the next time.
	task.spawn(KingpinKit.load, kit, function()
		isLoaded = true
	end)
	local asked = os.clock()
	local played = false
	local scene: KingpinFilm.Film? = nil
	-- Whatever goes wrong in here, the player gets the camera and the light back.
	local worked, problem = pcall(function()
		local made = KingpinFilm.new(kit)
		scene = made
		-- Behind the black, until the first pictures are really on the screen.
		while not played and not isDone() and os.clock() - asked < CrateFilms.LONGEST_WAIT do
			if isLoaded then
				made.draw(0)
				played = made.isReady()
			else
				made.warm()
			end
			RunService.PreRender:Wait()
		end
		if played and not isDone() then
			GameSounds.hush(true)
			sound:Play()
			local clock = FilmClock.new(os.clock())
			while not isDone() do
				local now = clock(os.clock())
				if now >= film.length then
					break
				end
				made.draw(now)
				black.BackgroundTransparency = math.clamp(math.min(now, film.length - now) / FADE, 0, 1)
				if math.abs(sound.TimePosition - now) > APART then
					sound.TimePosition = now
				end
				RunService.PreRender:Wait()
			end
		end
	end)
	if not worked then
		warn(`The crate's film broke off: {problem}`)
		played = false
	end
	if scene then
		scene.clear()
	end
	GameSounds.hush(false)
	local wasDone = isDone()
	for _, window in shown do
		StarterGui:SetCoreGuiEnabled(window, true)
	end
	cover.close()
	gui:Destroy()
	pictures:Destroy()
	sound:Destroy()
	return played or wasDone
end

return CrateFilm

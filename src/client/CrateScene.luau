--!strict
-- Plays the film of a crate that opens, and thanks a buyer in their own dock. The server has already decided what is inside, and the
-- light always shows the true grade. `Shared.CrateFilm` has the timing, and `CrateDrop` has the pictures.
local Players = game:GetService("Players")
local GuiService = game:GetService("GuiService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local Celebration = require(Shared:WaitForChild("Celebration"))
local CrateFilm = require(Shared:WaitForChild("CrateFilm"))
local Crates = require(Shared:WaitForChild("Crates"))
local Parts = require(Shared:WaitForChild("Parts"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local CrateScene = {}

local Burst = require(script.Parent:WaitForChild("CrateBurst"))
local CrateAction = require(script.Parent:WaitForChild("CrateAction"))
local CrateDrop = require(script.Parent:WaitForChild("CrateDrop"))
local FilmStage = require(script.Parent:WaitForChild("FilmStage"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
-- How far below the mech to look for the dock's deck.
local DECK_BELOW = 20
-- The plates behind the words at the top and bottom edge: how high they are and how far from the edge, in pixels.
local PLATE, EDGE = 40, 12
-- How far the camera moves in while the crate rattles, in studs.
local PUSH_IN = 1.6
-- The room the camera keeps around the pad, in studs.
local ROOM = Vector3.new(16, 11, 12)
-- On a short screen the camera stands this much farther back and looks down by this angle, in radians. That keeps the
-- pad above the words.
local SHORT_BACK, SHORT_DOWN = 1.2, 0.16

-- How long the hangar's buttons take to notice the film and fade, in seconds. Until then the screen stays dark.
local BUTTONS_GONE = 0.6

local playing = false

-- Words on a small plate at the top or bottom edge.
local function addPlate(parent: Instance, atTop: boolean, words: string, size: number): TextLabel
	local label = Ui.label(parent, words, size, Ui.fonts.title)
	label.AnchorPoint = Vector2.new(0.5, if atTop then 0 else 1)
	label.Position = UDim2.new(0.5, 0, if atTop then 0 else 1, if atTop then EDGE else -EDGE)
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, PLATE)
	label.BackgroundColor3 = Ui.colors.steel
	label.BackgroundTransparency = Ui.PANEL_FADE
	label.TextWrapped = false
	Ui.pad(label, 16, 0)
	return label
end

-- Big words over the scene, with a dark outline so they read against anything.
local function addWords(parent: Instance, height: number, size: number, color: Color3): TextLabel
	local label = Ui.label(parent, "", size, Ui.fonts.title)
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.Position = UDim2.fromScale(0.5, height)
	label.Size = UDim2.new(1, -20, 0, size + 8)
	label.TextColor3 = color
	label.TextStrokeColor3 = Ui.colors.ink
	label.TextStrokeTransparency = 0
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.TextWrapped = false
	label.TextTruncate = Enum.TextTruncate.AtEnd
	label.Visible = false
	return label
end

local function hide(mech: Model, hidden: boolean)
	for _, piece in mech:GetDescendants() do
		if piece:IsA("BasePart") then
			piece.LocalTransparencyModifier = if hidden then 1 else 0
		end
	end
end

-- Whether a crate is being opened right now. Nothing else should be on the screen then. It looks for the show itself, so
-- it is also right when Studio's command bar plays one, which has its own copy of this module.
function CrateScene.isPlaying(): boolean
	local screens = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	return screens ~= nil and screens:FindFirstChild("CrateScene") ~= nil
end

-- Where a show plays: the player's docked mech, and the deck under it with its front toward the arena.
type Place = { mech: Model, character: Model, humanoid: Humanoid, camera: Camera, deck: CFrame }

-- Nothing if the mech isn't in its dock, or another show is on.
local function findPlace(): Place?
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if playing or not camera or not mech or not mech:IsA("Model") or not character or not humanoid then
		return nil
	end
	if mech:GetAttribute("Piloted") == true or mech:GetAttribute("InMatch") == true then
		return nil
	end
	local box, size = mech:GetBoundingBox()
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { mech, character }
	params.RespectCanCollide = true
	local hit = workspace:Raycast(box.Position, -Vector3.yAxis * (size.Y / 2 + DECK_BELOW), params)
	local floor = if hit then hit.Position else box.Position - Vector3.yAxis * size.Y / 2
	local yard = workspace:FindFirstChild("SoloYard")
	local middle = yard and yard:GetAttribute("Middle")
	local toMiddle = (if typeof(middle) == "Vector3" then middle - floor else Vector3.zero) * Vector3.new(1, 0, 1)
	local front = if toMiddle.Magnitude > 1 then toMiddle.Unit else -Vector3.zAxis
	return {
		mech = mech,
		character = character,
		humanoid = humanoid,
		camera = camera,
		deck = CFrame.lookAlong(floor, front),
	}
end

-- One press anywhere skips, on every device. Returns the button, and whether it was pressed.
local function addSkip(gui: ScreenGui, words: TextLabel?): (TextButton, () -> boolean)
	local skip = Instance.new("TextButton")
	skip.Name = "Skip"
	skip.Size = UDim2.fromScale(1, 1)
	skip.BackgroundTransparency = 1
	skip.Text = ""
	skip.ZIndex = 20
	-- No box around the whole screen while a controller has it selected.
	local noBox = Instance.new("Frame")
	noBox.BackgroundTransparency = 1
	skip.SelectionImageObject = noBox
	skip.Parent = gui
	local label = words or addPlate(skip, false, "", 18)
	if not words then
		label.TextColor3 = Ui.colors.dim
	end
	local pressed = false
	skip.Activated:Connect(function()
		pressed = true
	end)
	KeyNames.follow(skip, function()
		local onPad = KeyNames.onPad()
		local press = if onPad then `PRESS {string.upper(KeyNames.pad(Enum.KeyCode.ButtonA))}` else "TAP ANYWHERE"
		label.Text = `{press} TO SKIP`
		-- A controller's button only skips while the screen is selected.
		if onPad then
			Pad.keep(skip)
		elseif GuiService.SelectedObject == skip then
			GuiService.SelectedObject = nil
		end
	end)
	return skip, function(): boolean
		return pressed
	end
end

-- Runs `draw` every frame until `ends`, a skip or an interruption, then gives the camera and the mech back.
local function play(place: Place, from: number, ends: number, skipped: () -> boolean, draw: (now: number) -> ())
	local mech, camera = place.mech, place.camera
	-- This also closes the hangar windows, and keeps the builder and the rig from taking the camera.
	ProximityPromptService.Enabled = false
	camera.CameraType = Enum.CameraType.Scriptable
	local field, stood = camera.FieldOfView, camera.CFrame
	hide(mech, true)
	local started = os.clock()
	local worked, problem = pcall(function()
		while not skipped() and mech.Parent and mech:GetAttribute("Piloted") ~= true and place.humanoid.Health > 0 do
			local now = os.clock() - started + from
			if now >= ends then
				break
			end
			draw(now)
			RunService.PreRender:Wait()
		end
	end)
	hide(mech, false)
	-- Where the player looked before, because the camera goes on from there.
	camera.FieldOfView, camera.CFrame = field, stood
	camera.CameraType = Enum.CameraType.Custom
	ProximityPromptService.Enabled = true
	if not worked then
		warn(problem)
	end
end

-- Opens a crate. `best` is the ID of the best part inside. Shows nothing if the mech isn't in its dock or the crate ID is
-- unknown.
function CrateScene.play(id: string, best: string)
	local place = findPlace()
	if not Crates.list[id] or not place then
		return
	end
	playing = true
	-- The hangar's buttons and prompts leave while the screen turns dark.
	ProximityPromptService.Enabled = false
	local part = Parts.list[best]
	local shots, asked = CrateFilm.shots(part.grade), os.clock()
	local isAction = CrateAction.has(best)
	local worked, film = pcall(function(): CrateDrop.Film
		return if isAction
			then CrateAction.build("CrateScene", place.camera, id, best)
			else CrateDrop.build("CrateScene", place.camera, id, best, shots)
	end)
	if worked then
		local skip, skipped = addSkip(film.gui, film.skipWords)
		-- At least a few frames, so the crate has loaded behind the dark screen.
		task.wait(math.max(asked + BUTTONS_GONE - os.clock(), 0.25))
		local ends = if isAction then CrateAction.LENGTH else CrateFilm.length(part.grade)
		play(place, 0, ends, skipped, film.draw)
		if GuiService.SelectedObject == skip then
			GuiService.SelectedObject = nil
		end
		film.destroy()
	else
		ProximityPromptService.Enabled = true
		warn(film)
	end
	playing = false
end

-- Gets the place of the film ready, a little on each frame. The first film starts at once if this ran before.
function CrateScene.prepare()
	FilmStage.prepare()
end

-- Thanks the player for a purchase: the pad bursts. `what` is what they bought. Without a grade it is the smallest show, in gold.
-- Returns false if the mech isn't in its dock.
function CrateScene.thank(what: string, grade: number?): boolean
	local place = findPlace()
	if not place then
		return false
	end
	local camera = place.camera
	local color = if grade then Ui.gradeColor(grade) else Ui.colors.hazard
	-- The pad turns to the player.
	local floor = place.deck.Position
	local toPlayer = (place.character:GetPivot().Position - floor) * Vector3.new(1, 0, 1)
	local front = if toPlayer.Magnitude > 1 then toPlayer.Unit else Vector3.zAxis
	local deckFrame = CFrame.lookAlong(floor, -front)
	local middle = floor + Vector3.yAxis * (Burst.PAD_HIGH + ROOM.Y / 2)

	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "CrateScene"
	gui.DisplayOrder = 10
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	local skip, skipped = addSkip(gui)
	addPlate(skip, true, "PURCHASE COMPLETE", 24)
	-- On a short screen the words move up, clear of the plate below them.
	local isShort = TvScale.at(camera.ViewportSize).Y < AlertLayout.SMALL
	local wordsAt = if isShort then 0.66 else 0.76
	local thanks = addWords(skip, wordsAt, 54, Color3.new(1, 1, 1))
	thanks.Text = "THANK YOU!"
	thanks.TextStrokeTransparency = 1
	local edge = Instance.new("UIStroke")
	edge.Color = color:Lerp(Color3.new(), 0.65)
	edge.Thickness = 4
	edge.Parent = thanks
	local bought = addWords(skip, wordsAt, 24, Ui.colors.bone)
	bought.Position = UDim2.new(0.5, 0, wordsAt, 42)
	bought.Text = what

	local away = front * (ROOM.Magnitude * 1.12) + Vector3.yAxis * ROOM.Y * 0.72 + deckFrame.RightVector * 3.5
	local view = CFrame.lookAt(middle + away * (if isShort then SHORT_BACK else 1), middle)
	if isShort then
		view *= CFrame.Angles(-SHORT_DOWN, 0, 0)
	end
	local burst = Burst.build(deckFrame, Burst.PAD_HIGH, grade or 1, color, Celebration.lightShare(nil))
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	playing = true
	play(place, Celebration.THANKS_FROM, Celebration.THANKS_END, skipped, function(now)
		local push = if GuiService.ReducedMotionEnabled then 0 else PUSH_IN * Celebration.charge(now)
		camera.CFrame = view * CFrame.new(0, 0, -push)
		burst.update(now)
		if now >= Celebration.BURST and not thanks.Visible then
			bought.Visible, thanks.Visible = true, true
			Ui.pop(thanks)
		end
	end)
	playing = false
	burst.destroy()
	if GuiService.SelectedObject == skip then
		GuiService.SelectedObject = nil
	end
	gui:Destroy()
	return true
end

return CrateScene

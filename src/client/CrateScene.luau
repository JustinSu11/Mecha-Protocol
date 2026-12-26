--!strict
-- Opens a crate. A few parts have a film: see CrateFilms. For all others a crate drops onto a lit pad in the player's
-- dock, where it rattles and bursts open. The server has already decided what is inside, and the light always shows the
-- true grade. The name of the best part appears when the lid opens. The hangar stays visible the whole time then, as
-- Justin asked on 2026-12-21.
local Players = game:GetService("Players")
local GuiService = game:GetService("GuiService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local Celebration = require(Shared:WaitForChild("Celebration"))
local CrateFilms = require(Shared:WaitForChild("CrateFilms"))
local Crates = require(Shared:WaitForChild("Crates"))
local FilmPlace = require(Shared:WaitForChild("FilmPlace"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local CrateFilm = require(script.Parent:WaitForChild("CrateFilm"))
local SkipCover = require(script.Parent:WaitForChild("SkipCover"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local CrateScene = {}

-- How high it falls from, in studs. It is out of sight there.
local FALL_FROM = 46
local Aura = require(script.Parent:WaitForChild("CrateAura"))
local Burst = require(script.Parent:WaitForChild("CrateBurst"))
local Cases = require(script.Parent:WaitForChild("CrateModels"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
-- How far below the mech to look for the dock's deck.
local DECK_BELOW = 20
-- How high the plate with the heading is, in pixels.
local TOP_PLATE = Ui.pick(44, 32)
-- How far the camera moves in while the crate rattles, in studs.
local PUSH_IN = 1.6
-- The room the camera keeps when there is no crate on the pad, in studs.
local NO_CRATE = Vector3.new(16, 11, 12)
-- On a short screen the camera stands this much farther back and looks down by this angle, in radians. That keeps the
-- crate above the name of the part.
local SHORT_BACK, SHORT_DOWN = 1.2, 0.16

local playing = false

-- Big words over the scene, with a soft shadow so they read against anything.
local function addWords(parent: Instance, height: number, size: number, color: Color3): TextLabel
	local label = Ui.label(parent, "", size, Ui.fonts.title)
	label.AnchorPoint = Vector2.new(0.5, 0.5)
	label.Position = UDim2.fromScale(0.5, height)
	label.Size = UDim2.new(1, -20, 0, Ui.text(size))
	label.TextColor3 = color
	Ui.outline(label)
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

-- What the show says, and which crate it opens. Without a crate only the pad bursts, for thanking a buyer.
type Show = {
	crate: string?,
	grade: number,
	color: Color3,
	heading: string,
	big: string,
	small: string,
	from: number,
	ends: number,
	-- What plays instead, if it loads.
	film: CrateFilms.Film?,
}

-- Plays a show in the dock, and returns when it is over, skipped or interrupted. Returns false without showing anything
-- if the mech isn't in its dock.
local function run(show: Show): boolean
	local id, grade, color = show.crate, show.grade, show.color
	local player, camera = Players.LocalPlayer, workspace.CurrentCamera
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(player.UserId))
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if playing or not camera or not mech or not mech:IsA("Model") then
		return false
	end
	if not character or not humanoid or mech:GetAttribute("Piloted") == true then
		return false
	end
	if mech:GetAttribute("InMatch") == true then
		return false
	end
	-- Anything that calls the player away ends the show.
	local function isAway(): boolean
		return not mech.Parent or mech:GetAttribute("Piloted") == true or humanoid.Health <= 0
	end
	-- A phone's thumbstick and jump button would lie over the crate. A seat may have turned them off already.
	local hadControls = GuiService.TouchControlsEnabled
	GuiService.TouchControlsEnabled = false
	local function bringControls()
		if hadControls then
			GuiService.TouchControlsEnabled = true
		end
	end
	-- The film plays in the yard, which only the hangar with the giant bays has.
	local yard = workspace:FindFirstChild("SoloYard")
	local yardMiddle = yard and yard:GetAttribute("HangarMiddle")
	if show.film and typeof(yardMiddle) == "Vector3" then
		playing = true
		-- This also closes the hangar windows.
		ProximityPromptService.Enabled = false
		local played = CrateFilm.play(show.film, FilmPlace.landing(yardMiddle, mech:GetPivot().Position), isAway)
		ProximityPromptService.Enabled = true
		playing = false
		if played then
			bringControls()
			return true
		end
	end
	local crate: Model?, lid: Model? = nil, nil
	if id then
		crate, lid = Cases.create(id)
	end
	for _, piece in if crate then crate:GetDescendants() else {} do
		if piece:IsA("BasePart") then
			piece.Anchored = true
			piece.CanCollide = false
			if piece.Name == "Cracks" then
				piece.Color = color
			end
		end
	end

	-- The crate takes the mech's place, with its front toward the player.
	local box, size = mech:GetBoundingBox()
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { mech, character }
	params.RespectCanCollide = true
	local deck = workspace:Raycast(box.Position, -Vector3.yAxis * (size.Y / 2 + DECK_BELOW), params)
	local floor = if deck then deck.Position else box.Position - Vector3.yAxis * size.Y / 2
	local toPlayer = (character:GetPivot().Position - floor) * Vector3.new(1, 0, 1)
	local front = if toPlayer.Magnitude > 1 then toPlayer.Unit else Vector3.zAxis
	local deckFrame = CFrame.lookAlong(floor, -front)
	local landed = deckFrame + Vector3.yAxis * Burst.PAD_HIGH
	local crateSize = if crate then crate:GetExtentsSize() else NO_CRATE
	local middle = landed.Position + Vector3.yAxis * crateSize.Y / 2

	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "CrateScene"
	gui.DisplayOrder = 10
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	local cover = SkipCover.add(gui, Vector2.new(0.5, 1))
	SkipCover.plate(cover.button, Vector2.new(0.5, 0), string.upper(show.heading), 24, TOP_PLATE)
	-- On a short screen the words move up, clear of the plate below them.
	local isShort = TvScale.at(camera.ViewportSize).Y < AlertLayout.SMALL
	local wordsAt = if isShort then 0.66 else 0.76
	-- The grade is the big news, and the part's own name stands below it.
	local gradeName = addWords(cover.button, wordsAt, 52, color)
	gradeName.Text = string.upper(show.big)
	local partName = addWords(cover.button, wordsAt, 24, Ui.colors.bone)
	partName.Position = UDim2.new(0.5, 0, wordsAt, (Ui.text(52) + Ui.text(24)) / 2)
	partName.Text = show.small
	local revealed = false

	-- This also closes the hangar windows, and keeps the builder and the rig from taking the camera.
	ProximityPromptService.Enabled = false
	camera.CameraType = Enum.CameraType.Scriptable
	local away = front * (crateSize.Magnitude * 1.12) + Vector3.yAxis * crateSize.Y * 0.72 + landed.RightVector * 3.5
	if isShort then
		away *= SHORT_BACK
	end
	local view = CFrame.lookAt(middle + away, middle)
	if isShort then
		view *= CFrame.Angles(-SHORT_DOWN, 0, 0)
	end
	camera.CFrame = view
	hide(mech, true)
	local aura = nil
	if crate and id then
		crate:PivotTo(landed + Vector3.yAxis * FALL_FROM)
		crate.Parent = workspace
		aura = Aura.build(crate, id, true)
	end
	local mouth = Burst.PAD_HIGH + if crate then crateSize.Y * 0.8 else 0
	local burst = Burst.build(deckFrame, mouth, grade, color, Celebration.lightShare(id))
	gui.Parent = player:WaitForChild("PlayerGui")
	cover.listen()

	playing = true
	local started = os.clock()
	while not cover.isSkipped() and not isAway() do
		local now = os.clock() - started + show.from
		if now >= show.ends then
			break
		end
		local isStill = GuiService.ReducedMotionEnabled
		local charge = Celebration.charge(now)
		-- The crate strains against its lid. The view itself never shakes.
		local rattle = if isStill then 0 else charge * charge
		if crate and lid and id then
			crate:PivotTo(
				landed
					* CFrame.new(
						math.sin(now * 71) * 0.13 * rattle,
						FALL_FROM * Celebration.height(now) + math.abs(math.sin(now * 39)) * 0.18 * rattle,
						0
					)
					* CFrame.Angles(math.cos(now * 49) * 0.018 * rattle, 0, math.sin(now * 57) * 0.028 * rattle)
			)
			lid:PivotTo(crate:GetPivot() * Cases.motion(id, Celebration.lid(now)))
		end
		if not isStill then
			camera.CFrame = view * CFrame.new(0, 0, -PUSH_IN * charge)
		end
		burst.update(now)
		if aura and crate and lid then
			local since = now - Celebration.LAND
			local contact = if since < 0 then 0 else math.max(0.4, 1 - since * 2)
			local open = math.clamp((now - Celebration.BURST) * 2, 0, 1)
			aura(crate:GetPivot(), if isStill then 0 else now, contact, open, lid:GetPivot())
		end
		if now >= Celebration.BURST and not revealed then
			revealed = true
			partName.Visible, gradeName.Visible = true, true
			Ui.pop(gradeName)
		end
		RunService.PreRender:Wait()
	end

	playing = false
	burst.destroy()
	if crate then
		crate:Destroy()
	end
	cover.close()
	gui:Destroy()
	hide(mech, false)
	camera.CameraType = Enum.CameraType.Custom
	ProximityPromptService.Enabled = true
	bringControls()
	return true
end

-- Opens a crate. `best` is the ID of the best part inside. A few have a film. Shows nothing if the mech isn't in its dock or the crate ID is
-- unknown.
function CrateScene.play(id: string, best: string)
	local crate, part = Crates.list[id], Parts.list[best]
	if crate then
		run({
			crate = id,
			grade = part.grade,
			color = Ui.gradeColor(part.grade),
			heading = crate.name,
			big = Grades.shown[part.grade],
			small = part.name,
			from = 0,
			ends = Crates.OPENING_TIME,
			-- A film can't hold still, so whoever asked for less motion gets the short scene.
			film = if GuiService.ReducedMotionEnabled then nil else CrateFilms.find(id, best),
		})
	end
end

-- Thanks the player for a purchase. `what` is what they bought. Without a grade it is the smallest show, in gold.
-- Returns false if the mech isn't in its dock.
function CrateScene.thank(what: string, grade: number?): boolean
	return run({
		grade = grade or 1,
		color = if grade then Ui.gradeColor(grade) else Ui.colors.scrap,
		heading = "Purchase complete",
		big = "Thank you!",
		small = what,
		from = Celebration.THANKS_FROM,
		ends = Celebration.THANKS_END,
	})
end

return CrateScene

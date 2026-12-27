--!strict
-- Opens a crate. A few parts have a film: see CrateFilms. For all others a crate slams onto a lit pad in the player's
-- dock, knocks from inside and bursts open, and the real part shoots up out of it and slams into place with its name. That
-- takes 1.4 to 5 seconds, by grade. Justin asked for quick openings with more effects on 2026-12-26, and then for a more
-- satisfying one. The server has already decided what is inside, and the
-- light only ever turns to the true grade. The hangar stays visible the whole time then, as Justin asked on 2026-12-21.
local Players = game:GetService("Players")
local GuiService = game:GetService("GuiService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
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
local Light = require(script.Parent:WaitForChild("CrateLight"))
local Cases = require(script.Parent:WaitForChild("CrateModels"))
local Prize = require(script.Parent:WaitForChild("CratePrize"))
local PlayerSettings = require(script.Parent:WaitForChild("PlayerSettings"))
local HangarLight = require(script.Parent:WaitForChild("HangarLight"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))
-- How far below the mech to look for the dock's deck.
local DECK_BELOW = 20
-- How high the plate with the heading is, in pixels.
local TOP_PLATE = Ui.pick(44, 32)
-- How thick the edge of the grade's name is, in pixels.
local EDGE = Ui.pick(4, 2.5)
-- How far the camera moves in, a step with each knock, less without a crate, and how far and how fast it drifts closer to the part, in studs.
local PUSH_IN, PUSH_ALONE, DRIFT, DRIFTS = 4.5, 1.6, 2.2, 1.1
-- The grade's name comes down from this size and hits when the part does. How long that takes, and how it settles.
local STAMP, STAMP_FALLS, STAMP_DEEP, STAMP_SETTLES = 2.1, 0.1, 0.9, 0.16
-- How far the middle of the part ends up above the crate's edge, and how far in front of it, toward the player.
local PRIZE_UP, PRIZE_FRONT = 25, 5
-- The camera follows the part up, to this far below it, in studs, and then looks down by only this angle, in radians. So the
-- part has the upper half of the screen, with room for its name below, and the open crate is out of the picture. In the
-- recordings the crate still showed behind the plate at the lower edge, cut in half.
local EYE_UNDER, EYE_UNDER_SHORT, EYE_DOWN = 1.2, 1.9, 0.1
-- The hangar behind the part gets blurry, as in a photo: how much, from 0 to 1, and how many studs around the part stay sharp.
-- In a recording a sign, a lamp and a crane stood right behind the gun.
local BLURS, SHARP = 0.6, 10
-- The part fills at most this share of the width of an upright phone, and its near end comes this much closer, in studs.
local PRIZE_FILLS, NEAR_END = 0.9, 2
-- After this many seconds a lid that flew off is out of sight.
local GONE = 3
-- The room the camera keeps when there is no crate on the pad, in studs.
local NO_CRATE = Vector3.new(16, 11, 12)
-- On a short screen the camera stands this much farther back and looks down by this angle, in radians. That keeps the
-- crate above the name of the part.
local SHORT_BACK, SHORT_DOWN = 1.2, 0.16
-- On an upright phone it stands this much farther back, or the crate runs over the edges.
local UPRIGHT_BACK = 1.45

-- How far the crate trembles between two knocks, in studs.
local TREMBLES = 0.05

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

-- Stamps the name of the grade onto the screen, at `place`. It hits after `STAMP_FALLS` seconds.
local function stamp(label: TextLabel, scale: UIScale, place: UDim2)
	label.Position = place
	local falls = TweenService:Create(
		scale,
		TweenInfo.new(STAMP_FALLS, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
		{ Scale = STAMP_DEEP }
	)
	falls.Completed:Once(function()
		TweenService
			:Create(scale, TweenInfo.new(STAMP_SETTLES, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
			:Play()
	end)
	falls:Play()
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
	times: Celebration.Times,
	-- The best part inside.
	prize: string?,
	-- What plays instead, if it loads.
	film: CrateFilms.Film?,
}

-- Plays a show in the dock, and returns when it is over, skipped or interrupted. Returns false without showing anything
-- if the mech isn't in its dock.
local function run(show: Show): boolean
	local id, grade, color, times = show.crate, show.grade, show.color, show.times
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
	-- The light inside shines through these.
	local cracks: { BasePart } = {}
	for _, piece in if crate then crate:GetDescendants() else {} do
		if piece:IsA("BasePart") then
			piece.Anchored = true
			piece.CanCollide = false
			if piece.Name == "Cracks" then
				table.insert(cracks, piece)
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
	local heading = SkipCover.plate(cover.button, Vector2.new(0.5, 0), string.upper(show.heading), 24, TOP_PLATE)
	local isUpright = camera.ViewportSize.X < camera.ViewportSize.Y
	if isUpright then
		-- Roblox's own buttons reach over the middle of an upright phone, so the heading goes below them.
		heading.Position += UDim2.fromOffset(0, GuiService.TopbarInset.Height)
	end
	-- On a short screen the words move up, clear of the plate below them.
	local isShort = TvScale.at(camera.ViewportSize).Y < AlertLayout.SMALL
	local wordsAt = if show.prize then (if isShort then 0.57 else 0.65) elseif isShort then 0.66 else 0.76
	-- The grade is the big news, and the part's own name stands below it.
	local gradeName = addWords(cover.button, wordsAt, 52, Color3.new(1, 1, 1))
	-- White with an edge in a dark shade of the grade's color, as in the approved picture. So it can be read over the light,
	-- which has the grade's color too.
	local edge = Instance.new("UIStroke")
	edge.Color = color:Lerp(Color3.new(), 0.72)
	edge.Thickness = EDGE
	edge.Parent = gradeName
	gradeName.Text = string.upper(show.big)
	local partName = addWords(cover.button, wordsAt, 24, Ui.colors.bone)
	partName.Position = UDim2.new(0.5, 0, wordsAt, (Ui.text(52) + Ui.text(24)) / 2)
	partName.Text = show.small
	-- For one frame a label that just became visible shows without its scale. So the stamp waits above the screen instead.
	local gradeAt, gradeScale = gradeName.Position, Instance.new("UIScale")
	if not GuiService.ReducedMotionEnabled then
		gradeName.Position, gradeName.Visible = UDim2.fromScale(0.5, -1), true
		gradeScale.Scale = STAMP
	end
	gradeScale.Parent = gradeName
	local stamped, revealed = false, false

	-- This also closes the hangar windows, and keeps the builder and the rig from taking the camera.
	ProximityPromptService.Enabled = false
	local before, stoodAt = camera.CFrame, character:GetPivot().Position
	camera.CameraType = Enum.CameraType.Scriptable
	local far = front * (crateSize.Magnitude * 1.12) + landed.RightVector * 3.5
	local away = far + Vector3.yAxis * crateSize.Y * 0.72
	if isShort then
		away *= SHORT_BACK
	elseif isUpright then
		away *= UPRIGHT_BACK
	end
	local view = CFrame.lookAt(middle + away, middle)
	if isShort then
		view *= CFrame.Angles(-SHORT_DOWN, 0, 0)
	end
	local prize = show.prize
	local mouth = Burst.PAD_HIGH + if crate then crateSize.Y * 0.8 else 0
	local above = mouth + PRIZE_UP
	local after = view
	if prize then
		local eye = middle
			+ far
			+ Vector3.yAxis * (floor.Y + above - (if isShort then EYE_UNDER_SHORT else EYE_UNDER) - middle.Y)
		after = CFrame.lookAt(eye, Vector3.new(middle.X, eye.Y, middle.Z)) * CFrame.Angles(-EYE_DOWN, 0, 0)
	end
	camera.CFrame = view
	hide(mech, true)
	local aura = nil
	if crate and id then
		crate:PivotTo(landed + Vector3.yAxis * FALL_FROM)
		-- Its shadow shows that it stands on the deck. Phones can do without.
		for _, piece in crate:GetDescendants() do
			if piece:IsA("BasePart") then
				piece.CastShadow = not TvScale.isPhone()
			end
		end
		crate.Parent = workspace
		aura = Aura.build(crate, id, true)
	end
	local lightShare = Celebration.lightShare(id)
	local burst = Burst.build(deckFrame, mouth, grade, color, lightShare, times)
	local seam = Burst.PAD_HIGH + if id then Cases.seam(id) else 0
	local light = Light.build(deckFrame, crateSize, seam, above, crate ~= nil, grade, color, times)
	-- In the middle of the picture. The camera stands a little to the side, so that isn't straight in front of the crate.
	local shownAt = deckFrame.Rotation
		+ Vector3.new(middle.X, deckFrame.Position.Y + above, middle.Z)
		+ far.Unit * PRIZE_FRONT
	local screen = camera.ViewportSize
	-- The camera still drifts closer, and the part turns, so its near end looks bigger.
	local nearest = (after.Position - shownAt.Position).Magnitude - DRIFT - NEAR_END
	local seen = 2 * nearest * math.tan(math.rad(camera.FieldOfView) / 2)
	local room = seen * screen.X / screen.Y * PRIZE_FILLS
	local part = if prize
		then Prize.build(
			prize,
			deckFrame * CFrame.new(0, Burst.PAD_HIGH + crateSize.Y * 0.4, 0),
			shownAt,
			room,
			grade,
			color,
			lightShare,
			times
		)
		else nil
	local strength, knocks = Celebration.strength(grade), Celebration.look(grade).knocks
	local isLoud = strength >= Celebration.LOUD
	-- On the camera, so only this player's view changes. The hangar has its own lighting.
	local tone: ColorCorrectionEffect? = nil
	if isLoud and not GuiService.ReducedMotionEnabled and not PlayerSettings.hasFewerFlashes() then
		local made = Instance.new("ColorCorrectionEffect")
		made.Name = "CrateTone"
		made.Parent = camera
		tone = made
	end
	local blur: DepthOfFieldEffect? = nil
	if prize then
		local made = Instance.new("DepthOfFieldEffect")
		made.Name = "CrateBlur"
		made.NearIntensity, made.FarIntensity = 0, 0
		made.FocusDistance = (after.Position - shownAt.Position).Magnitude
		made.InFocusRadius = SHARP
		made.Parent = camera
		blur = made
	end
	gui.Parent = player:WaitForChild("PlayerGui")
	cover.listen()

	playing = true
	local started = os.clock()
	while not cover.isSkipped() and not isAway() do
		local real = os.clock() - started
		if real >= times.ends then
			break
		end
		local isStill = GuiService.ReducedMotionEnabled
		local now = if isStill then real else Celebration.clock(times, strength, real)
		local charge = Celebration.charge(times, now)
		local since = now - times.burst
		-- It trembles a little between the knocks. The view itself never shakes.
		local knocked = Celebration.knocked(times, knocks, now)
		local trembles = if isStill then 0 else TREMBLES * charge * (1 - Celebration.breath(times, now))
		local dip = if isStill then 0 else Celebration.dip(times, knocks, now)
		local fallen = FALL_FROM * Celebration.height(times, now)
		local hop = if isStill then 0 else Celebration.hop(times, now)
		if crate and lid and id then
			local up, tips = if isStill then 0 else knocked.up, if isStill then 0 else knocked.tips
			-- It tips over the edge it stands on, and never into the pad.
			up += math.abs(math.sin(tips)) * crateSize.X / 2
			crate:PivotTo(
				landed
					* CFrame.new(math.sin(now * 71) * trembles, fallen + hop + up - dip, 0)
					* CFrame.Angles(tips * 0.4, 0, tips)
			)
			-- The lid flies off, up out of sight. With less motion it is just gone.
			local flown = if isStill then GONE else since
			local pose = if since < 0
				then Cases.motion(id, if isStill then 0 else knocked.lid)
				else Cases.blown(id, Celebration.blown(flown))
			lid:PivotTo(crate:GetPivot() * pose)
		end
		local tint = Color3.new(1, 1, 1):Lerp(color, Celebration.tint(times, now))
		for _, piece in cracks do
			piece.Color = tint
		end
		if not isStill then
			-- It moves in with each knock, on to the part with the burst, and slowly closer to it in the end.
			local drifted = if now > times.show then DRIFT * (1 - math.exp(-DRIFTS * (now - times.show))) else 0
			camera.CFrame = (view * CFrame.new(0, 0, -(if crate then PUSH_IN else PUSH_ALONE) * knocked.near)):Lerp(
				after * CFrame.new(0, 0, -drifted),
				Celebration.follow(times, now)
			)
		else
			camera.CFrame = if since < 0 then view else after
		end
		HangarLight.dim(Celebration.dim(grade, times, now))
		burst.update(now)
		light.update(now, fallen)
		if part then
			part.update(now)
		end
		if blur then
			blur.FarIntensity = BLURS * Celebration.follow(times, now)
		end
		if tone then
			local flash, rich = Celebration.tone(times, now)
			tone.Brightness, tone.Saturation, tone.Contrast = flash, rich, rich * 0.3
		end
		if aura and crate and lid then
			local stood = now - times.land
			local contact = if stood < 0 then 0 else math.max(0.4, 1 - stood * 2)
			-- Its own sparks go out as well while it holds its breath.
			local open = if since < 0 then Celebration.breath(times, now) else math.min(since * 2, 1)
			aura(crate:GetPivot(), if isStill then 0 else now, contact, open, lid:GetPivot())
		end
		if not stamped and not isStill and now >= times.show - STAMP_FALLS then
			stamped = true
			stamp(gradeName, gradeScale, gradeAt)
		end
		if now >= times.show and not revealed then
			revealed = true
			gradeName.Position = gradeAt
			partName.Visible, gradeName.Visible = true, true
			Ui.pop(partName)
		end
		RunService.PreRender:Wait()
	end

	-- The camera only follows the player again from the next picture on, and goes on from the angle that it finds. So it goes
	-- back to where it was first, or the player would look another way after each crate. They may have walked meanwhile.
	camera.CFrame = before + character:GetPivot().Position - stoodAt
	camera.CameraType = Enum.CameraType.Custom
	playing = false
	burst.destroy()
	light.destroy()
	HangarLight.dim(0)
	if part then
		part.destroy()
	end
	if tone then
		tone:Destroy()
	end
	if blur then
		blur:Destroy()
	end
	if crate then
		crate:Destroy()
	end
	cover.close()
	gui:Destroy()
	hide(mech, false)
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
			times = Celebration.time(part.grade),
			prize = best,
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
		times = Celebration.thanks,
	})
end

return CrateScene

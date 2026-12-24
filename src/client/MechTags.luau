--!strict
-- The tags over mechs in a fight: the pilot's name and how much Power is left, blue with an open arrow over a squadmate
-- and red with a diamond over an enemy that the squad has spotted. They show through walls. Nothing else on a mech says
-- whose side it is on. Built to the Tags frames in docs/screens/robocraft.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Damage = require(Shared:WaitForChild("Damage"))
local ScreenFit = require(Shared:WaitForChild("ScreenFit"))
local SignPlace = require(Shared:WaitForChild("SignPlace"))
local Spotting = require(Shared:WaitForChild("Spotting"))
local TagPlace = require(Shared:WaitForChild("TagPlace"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local MechTags = {}

local FRIEND, FRIEND_BAR = Color3.fromHex("#4fb3ff"), Color3.fromHex("#4fb3ff")
local ENEMY, ENEMY_BAR = Color3.fromHex("#ff7a7d"), Color3.fromHex("#ff4b45")
-- Screens lower or narrower than this get the phone's sizes, in pixels.
local PHONE = 500
-- In pixels: the letters, the bar, and the arrow or diamond below it.
local PC = { text = 15, bar = Vector2.new(84, 6) }
local SMALL = { text = 12, bar = Vector2.new(60, 5) }
local GAP, MARK, MARK_ROOM = 3, 8, 12
-- The longest name Roblox allows has 20 letters, and none is wider than it is high.
local LETTERS = 20
-- From the top of the mech to the tag, in pixels.
local OVER = 4
-- How quickly a tag follows a mech that isn't loaded here, as a share of the way each second. The server says where it
-- is five times a second.
local CATCH_UP = 8

type Look = typeof(PC)
type Shown = {
	frame: Frame,
	fill: Frame,
	name: TextLabel,
	isFriend: boolean,
	isSmall: boolean,
	barWidth: number,
	height: number,
	at: Vector3,
	over: Vector3,
	tag: Spotting.Tag,
}
-- `far` is how many studs in front of the camera the mech is.
type Placed = { one: Shown, far: number, box: ScreenFit.Box }

local function bar(parent: Instance, size: UDim2, color: Color3): Frame
	local made = Instance.new("Frame")
	made.Size = size
	made.BackgroundColor3 = color
	made.BorderSizePixel = 0
	made.Parent = parent
	return made
end

-- What tells the sides apart without the color.
local function addMark(parent: Instance, isFriend: boolean, color: Color3)
	local middle = UDim2.new(0.5, 0, 1, -MARK_ROOM / 2)
	if not isFriend then
		local diamond = bar(parent, UDim2.fromOffset(MARK, MARK), color)
		diamond.AnchorPoint = Vector2.new(0.5, 0.5)
		diamond.Position = middle
		diamond.Rotation = 45
		Ui.stroke(diamond, Ui.colors.ink)
		return
	end
	for _, side in { -1, 1 } do
		local half = bar(parent, UDim2.fromOffset(MARK, 3), color)
		half.AnchorPoint = Vector2.new(0.5, 0.5)
		half.Position = middle + UDim2.fromOffset(side * 2.5, 0)
		half.Rotation = -side * 45
		Ui.stroke(half, Ui.colors.ink)
	end
end

local function create(parent: Instance, tag: Spotting.Tag, isSmall: boolean): Shown
	local look: Look = if isSmall then SMALL else PC
	local line = look.text + 4
	local height = line + GAP + look.bar.Y + GAP + MARK_ROOM
	local frame = Instance.new("Frame")
	frame.AnchorPoint = Vector2.new(0.5, 1)
	frame.Size = UDim2.fromOffset(look.text * LETTERS, height)
	frame.BackgroundTransparency = 1
	local name = Ui.label(frame, tag.name, look.text, Ui.fonts.strong)
	name.Size = UDim2.new(1, 0, 0, line)
	name.TextColor3 = if tag.isFriend then FRIEND else ENEMY
	name.TextXAlignment = Enum.TextXAlignment.Center
	name.TextWrapped = false
	name.TextStrokeColor3 = Ui.colors.ink
	name.TextStrokeTransparency = 0
	local color = if tag.isFriend then FRIEND_BAR else ENEMY_BAR
	local track = bar(frame, UDim2.fromOffset(look.bar.X, look.bar.Y), Ui.colors.ink)
	track.AnchorPoint = Vector2.new(0.5, 0)
	track.Position = UDim2.new(0.5, 0, 0, line + GAP)
	track.BackgroundTransparency = 0.4
	Ui.stroke(track, Ui.colors.ink)
	local fill = bar(track, UDim2.fromScale(1, 1), color)
	-- Where the mech explodes.
	local notch = bar(track, UDim2.new(0, 2, 1, 0), Ui.colors.bone)
	notch.Position = UDim2.fromScale(Damage.EXPLODES_AT, 0)
	notch.ZIndex = 2
	addMark(frame, tag.isFriend, color)
	frame.Visible = false
	frame.Parent = parent
	return {
		frame = frame,
		fill = fill,
		name = name,
		isFriend = tag.isFriend,
		isSmall = isSmall,
		barWidth = look.bar.X,
		height = height,
		at = tag.at,
		over = tag.over,
		tag = tag,
	}
end

-- What stands at the top middle of the screen in a fight. Tags stay below it.
local function topLines(playerGui: Instance, corner: Vector2): { ScreenFit.Box }
	local boxes: { ScreenFit.Box } = {}
	local hud = playerGui:FindFirstChild("MatchHud")
	for _, name in { "MatchPlate", "SquadScores" } do
		local piece = hud and hud:FindFirstChild(name, true)
		if piece and piece:IsA("GuiObject") and piece.Visible then
			local at, size = TvScale.at(piece.AbsolutePosition - corner), TvScale.size(piece)
			table.insert(boxes, { x = at.X, y = at.Y, width = size.X, height = size.Y })
		end
	end
	return boxes
end

function MechTags.start()
	local remote = ReplicatedStorage:WaitForChild("Tags", math.huge)
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	assert(remote and remote:IsA("RemoteEvent"), "Tags is a RemoteEvent")
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "MechTags"
	-- Behind every other screen, and counted from the very top like the world behind it.
	gui.DisplayOrder = -2
	gui.IgnoreGuiInset = true
	gui.ResetOnSpawn = false
	gui.Parent = playerGui

	local shown: { [string]: Shown } = {}
	local function clear(id: string)
		shown[id].frame:Destroy()
		shown[id] = nil
	end
	remote.OnClientEvent:Connect(function(tags: { Spotting.Tag })
		local screen = TvScale.size(gui)
		local isSmall = math.min(screen.X, screen.Y) < PHONE
		local kept: { [string]: true } = {}
		for _, tag in tags do
			kept[tag.id] = true
			local old = shown[tag.id]
			if old and (old.isFriend ~= tag.isFriend or old.isSmall ~= isSmall) then
				clear(tag.id)
			end
			local one = shown[tag.id] or create(gui, tag, isSmall)
			one.tag = tag
			one.name.Text = tag.name
			one.fill.Size = UDim2.fromScale(math.clamp(tag.power, 0, 1), 1)
			shown[tag.id] = one
		end
		for id in shown do
			if not kept[id] then
				clear(id)
			end
		end
	end)

	-- Right after MechCamera has moved the camera, or the tags would lag one frame behind the mechs.
	RunService:BindToRenderStep("MechTags", Enum.RenderPriority.Camera.Value + 2, function(step: number)
		local camera = workspace.CurrentCamera
		gui.Enabled = camera ~= nil and not HangarMenu.isOpen() and not Tablet.isOpen()
		if not camera or not gui.Enabled or not next(shown) then
			return
		end
		local width = TvScale.size(gui).X
		local lines = topLines(playerGui, gui.AbsolutePosition)
		local share = math.min(step * CATCH_UP, 1)
		local placed: { Placed } = {}
		for id, one in shown do
			local mech = mechs:FindFirstChild(id)
			local root = if mech and mech:IsA("Model") then mech.PrimaryPart else nil
			one.at = if root then root.Position else one.at:Lerp(one.tag.at, share)
			one.over = one.over:Lerp(one.tag.over, share)
			local top, middle = camera:WorldToViewportPoint(one.at + one.over), camera:WorldToViewportPoint(one.at)
			one.frame.Visible = top.Z > 0 and middle.Z > 0
			if not one.frame.Visible then
				continue
			end
			local spot, body = TvScale.at(Vector2.new(top.X, top.Y)), TvScale.at(Vector2.new(middle.X, middle.Y))
			-- A mech close by reaches past the top of the screen. Its tag comes down onto it, to its middle at most.
			-- Undoes the room that signs in the hangar leave for a name.
			local start = spot.Y - OVER + SignPlace.ABOVE_TAG
			-- Only as wide as what it shows.
			local wide = math.max(one.barWidth, TvScale.at(one.name.TextBounds).X)
			local size = Vector2.new(wide, one.height)
			local x, bottom = SignPlace.over(spot.X, start, body.Y, lines, width, size)
			local box = { x = x - wide / 2, y = bottom - size.Y, width = wide, height = size.Y }
			table.insert(placed, { one = one, far = middle.Z, box = box })
		end
		table.sort(placed, function(a: Placed, b: Placed)
			return a.far < b.far
		end)
		local boxes: { ScreenFit.Box } = {}
		for _, item in placed do
			table.insert(boxes, item.box)
		end
		TagPlace.stack(boxes)
		for _, item in placed do
			local box = item.box
			item.one.frame.Position = UDim2.fromOffset(box.x + box.width / 2, box.y + box.height)
		end
	end)
end

return MechTags

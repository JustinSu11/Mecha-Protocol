--!strict
-- Weapon switching, as in Robocraft: one round picture for each kind of weapon the mech carries, from the Fight frames
-- in docs/screens/robocraft. The picked kind has a thick white ring and fires; the others have a thin gray one. Keys 1 to
-- 9 pick a kind, 0 the tenth, the D-pad goes left and right, and a tap or click on a picture picks it. Shown only while
-- the mech is armed and carries two kinds or more, since one kind leaves nothing to pick.
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local TextPx = require(Shared:WaitForChild("TextPx"))
local WeaponPick = require(Shared:WaitForChild("WeaponPick"))
local Carried = require(script.Parent:WaitForChild("Carried"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeptTouch = require(script.Parent:WaitForChild("KeptTouch"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local WeaponBar = {}

local KEYS = {
	Enum.KeyCode.One,
	Enum.KeyCode.Two,
	Enum.KeyCode.Three,
	Enum.KeyCode.Four,
	Enum.KeyCode.Five,
	Enum.KeyCode.Six,
	Enum.KeyCode.Seven,
	Enum.KeyCode.Eight,
	Enum.KeyCode.Nine,
	-- The tenth kind, as in most games. An eleventh has no key.
	Enum.KeyCode.Zero,
}
-- In pixels, as in the design: the circle on a PC and on a phone held sideways, how wide a kind is with its name, the
-- room below the circle for the name, the ring, the plate with the key, and how far the row sits from the edge. Then how
-- see-through a circle and its ring are, picked or not.
local PC_CIRCLE, PHONE_CIRCLE = 56, 42
local PC_WIDTH, PHONE_WIDTH = 104, WeaponPick.TOP_WIDTH
local PC_NAME, PHONE_NAME = 36, 18
local RING, PICKED_RING, KEY_HEIGHT = 2, 3, 20
local PC_BOTTOM = 16
local PICKED_FADE, FADE, RING_FADE = 0.7, 0.3, 0.35
-- The least room at a side of the screen, and between two circles, when many kinds move closer together.
local EDGE, GAP = 24, 8
-- Below this screen height the row always goes to the top, as on a phone.
local PHONE_HEIGHT = 500

type Tile = {
	button: TextButton,
	circle: Frame,
	ring: UIStroke,
	view: ViewportFrame,
	name: TextLabel,
	badge: TextLabel,
}

function WeaponBar.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local ask = ReplicatedStorage:WaitForChild("PickWeapon", math.huge)
	if not ask or not ask:IsA("RemoteEvent") then
		return
	end
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "WeaponBar"
	gui.ResetOnSpawn = false
	local row = Instance.new("Frame")
	-- The ADMIN button finds it by this name to keep clear of it.
	row.Name = "Kinds"
	row.BackgroundTransparency = 1
	row.Visible = false
	row.Parent = gui
	local playerGui = player:WaitForChild("PlayerGui")
	gui.Parent = playerGui

	-- The left and right edge of a piece of another screen. It also counts while a window hides it, so the row stays.
	local function edges(screen: string, name: string): (number?, number?)
		local found = playerGui:FindFirstChild(screen)
		local piece = found and found:FindFirstChild(name)
		if not piece or not piece:IsA("GuiObject") or piece.AbsoluteSize.X == 0 then
			return nil, nil
		end
		local left = TvScale.at(piece.AbsolutePosition - gui.AbsolutePosition).X
		return left, left + TvScale.size(piece).X
	end
	-- Where a piece of another screen is. Nothing while it is hidden.
	local function piece(screen: string, name: string): WeaponPick.Piece
		local found = playerGui:FindFirstChild(screen)
		local item = found and found:FindFirstChild(name, true)
		if not found or not found:IsA("ScreenGui") or not found.Enabled then
			return { right = 0, top = 0, bottom = 0 }
		end
		if not item or not item:IsA("GuiObject") or not item.Visible then
			return { right = 0, top = 0, bottom = 0 }
		end
		local at, size = TvScale.at(item.AbsolutePosition - gui.AbsolutePosition), TvScale.size(item)
		-- A piece that lies in the strip with Roblox's buttons, above this screen, is in nothing's way here.
		if at.Y + size.Y <= 0 then
			return { right = 0, top = 0, bottom = 0 }
		end
		return { right = at.X + size.X, top = at.Y, bottom = at.Y + size.Y }
	end
	-- At the bottom, between the Power at the left and the dials at the right. Nothing where the row goes to the top: on
	-- a low screen, on a touch screen, which has the Power in the middle, and where it has no room between them.
	local function atBottom(count: number): (number?, number)
		local screen = TvScale.size(gui)
		if screen.Y < PHONE_HEIGHT or UserInputService.PreferredInput == Enum.PreferredInput.Touch then
			return nil, 0
		end
		local _, power = edges("MatchHud", "PowerPanel")
		local dials = edges("AbilityDials", "Dials")
		local left = if power then power + GAP else EDGE
		local right = if dials then dials - GAP else screen.X - EDGE
		return WeaponPick.between(count, PC_WIDTH, PC_CIRCLE + GAP, left, right, screen.X)
	end

	local tiles: { Tile } = {}
	-- The kinds of the whole build, whose places are their keys, and those the mech still has a gun of.
	local all: { string } = {}
	local kinds: { string } = {}
	-- What the player picked last, shown at once while the server catches up.
	local wanted: string? = nil
	local bound = false
	local current: Model? = nil

	local function pick(kind: string?)
		if kind then
			wanted = kind
			ask:FireServer(kind)
		end
	end

	local function tile(at: number): Tile
		-- The button covers the picture and the name, so a thumb has more to hit.
		local button = Instance.new("TextButton")
		button.BackgroundTransparency = 1
		button.Text = ""
		button.Parent = row
		local circle = Instance.new("Frame")
		circle.AnchorPoint = Vector2.new(0.5, 0)
		circle.Position = UDim2.new(0.5, 0, 0, PICKED_RING)
		Ui.corner(circle, 999)
		circle.Parent = button
		local ring = Ui.stroke(circle, Ui.colors.bone, RING)
		local view = Ui.view(circle)
		view.AnchorPoint = Vector2.new(0.5, 0.5)
		view.Position = UDim2.fromScale(0.5, 0.5)
		view.Size = UDim2.fromScale(0.8, 0.8)
		local name = Ui.label(button, "", 13, Ui.fonts.title)
		name.AnchorPoint = Vector2.new(0.5, 1)
		name.Position = UDim2.fromScale(0.5, 1)
		name.TextXAlignment = Enum.TextXAlignment.Center
		name.TextWrapped = false
		Ui.outline(name)
		local badge = Ui.key(circle, tostring(at), KEY_HEIGHT)
		badge.AnchorPoint = Vector2.new(0.5, 0.5)
		badge.Position = UDim2.fromScale(0.5, 1)
		button.InputBegan:Connect(function(input)
			local isTouch = input.UserInputType == Enum.UserInputType.Touch
			if isTouch and input.UserInputState == Enum.UserInputState.Begin then
				pick(kinds[at])
				KeptTouch.hold(input)
			end
		end)
		button.Activated:Connect(function(input)
			if input.UserInputType ~= Enum.UserInputType.Touch then
				pick(kinds[at])
			end
		end)
		return { button = button, circle = circle, ring = ring, view = view, name = name, badge = badge }
	end

	local function bind(on: boolean)
		if on == bound then
			return
		end
		bound = on
		if not on then
			ContextActionService:UnbindAction("PickWeapon")
			ContextActionService:UnbindAction("NextWeapon")
			return
		end
		ContextActionService:BindAction("PickWeapon", function(_, state, input)
			-- Over an open window the numbers are the window's, such as the shop's tabs.
			if HangarMenu.isOpen() then
				return Enum.ContextActionResult.Pass
			end
			if state == Enum.UserInputState.Begin then
				local at = table.find(KEYS, input.KeyCode)
				if at and table.find(kinds, all[at]) then
					pick(all[at])
				end
			end
			return Enum.ContextActionResult.Sink
		end, false, table.unpack(KEYS))
		ContextActionService:BindAction("NextWeapon", function(_, state, input)
			-- And the D-pad moves between the window's buttons.
			if HangarMenu.isOpen() then
				return Enum.ContextActionResult.Pass
			end
			if state == Enum.UserInputState.Begin then
				local step = if input.KeyCode == Enum.KeyCode.DPadLeft then -1 else 1
				local mech = current
				local now = mech and WeaponPick.firing(kinds, wanted or mech:GetAttribute("Weapon"))
				pick(WeaponPick.step(kinds, now, step))
			end
			return Enum.ContextActionResult.Sink
		end, false, Enum.KeyCode.DPadRight, Enum.KeyCode.DPadLeft)
	end

	RunService.PreRender:Connect(function()
		local found = mechs:FindFirstChild(tostring(player.UserId))
		local mech = if found and found:IsA("Model") and found:GetAttribute("Armed") == true then found else nil
		if mech ~= current then
			current, wanted = mech, nil
		end
		local read = if mech then Carried.of(mech) else nil
		local guns = if read then read.guns else {}
		all = if read then read.all else {}
		kinds = if read then read.carried else {}
		local shown = #kinds >= 2
		row.Visible = shown
		bind(shown)
		if not mech or not shown then
			return
		end
		-- The server's pick wins once it has heard the player's.
		if mech:GetAttribute("Weapon") == wanted then
			wanted = nil
		end
		local firing = WeaponPick.firing(kinds, wanted or mech:GetAttribute("Weapon"))
		local bottomLeft, bottomWide = atBottom(#kinds)
		local small = bottomLeft == nil
		-- How far a name may reach to the right of the row's left end.
		local nameEnd = math.huge
		local usual = if small then PHONE_WIDTH else PC_WIDTH
		local wide = bottomWide
		row.AnchorPoint = Vector2.new(0, if small then 0 else 1)
		if small then
			local screen = TvScale.size(gui)
			-- In the yard, FIGHT is where a fight has the scores, and an upright phone has the level above it.
			local scores, first = WeaponPick.together({
				piece("MatchHud", "SquadScores"),
				piece("MatchHud", "LevelAndScrap"),
				piece("MatchHud", "Fight"),
			})
			local left, top, each = WeaponPick.atTop(#kinds, {
				width = screen.X,
				-- It is in the middle of the whole screen, which starts above this one.
				crosshair = (screen.Y - TvScale.at(GuiService:GetGuiInset()).Y) / 2,
				-- The prompt of a first fight has SKIP below it.
				lines = WeaponPick.both(piece("MatchHud", "MatchPlate"), piece("MatchHud", "Skip")),
				scores = scores,
				first = first,
				leave = piece("LeaveMech", "Leave"),
				buttons = TouchButtons.boxes(gui.AbsolutePosition),
			})
			wide = each
			row.Position = UDim2.fromOffset(left, top)
			nameEnd = screen.X - GAP / 2 - left
		else
			row.Position = UDim2.new(0, bottomLeft or 0, 1, -PC_BOTTOM)
		end
		local circle = math.min(if small then PHONE_CIRCLE else PC_CIRCLE, wide - GAP)
		local tall = PICKED_RING + circle + (if small then PHONE_NAME else PC_NAME)
		row.Size = UDim2.fromOffset(#kinds * wide, tall)
		for at, kind in kinds do
			local made = tiles[at] or tile(at)
			tiles[at] = made
			local count, shownPart = 0, ""
			for _, id in guns do
				if WeaponPick.kindOf(id) == kind then
					count += 1
					-- The first by name, so the picture stays the same from one frame to the next.
					shownPart = if shownPart == "" or id < shownPart then id else shownPart
				end
			end
			local picked = kind == firing
			made.button.Visible = true
			made.button.Size = UDim2.fromOffset(wide, tall)
			made.button.Position = UDim2.fromOffset((at - 1) * wide, 0)
			made.circle.Size = UDim2.fromOffset(circle, circle)
			made.circle.BackgroundColor3 = if picked then Ui.colors.on else Ui.colors.steel
			made.circle.BackgroundTransparency = if picked then PICKED_FADE else FADE
			PartPreview.part(made.view, shownPart)
			made.ring.Color = Ui.colors.on
			made.ring.Transparency = if picked then 0 else RING_FADE
			made.ring.Thickness = if picked then PICKED_RING else RING
			made.name.Text = `{string.upper(WeaponPick.label(kind))} ×{count}`
			local letters = if small then 11 else 13
			made.name.TextSize = Ui.text(letters, letters)
			-- Closer together the names would run into each other, so only the picked kind keeps one that doesn't fit.
			-- It has the width of the design, also over a narrower picture.
			made.name.Visible = picked or wide == usual or TextPx.capitals(made.name.Text, letters) <= wide
			made.name.Size = UDim2.fromOffset(usual, made.name.TextSize)
			-- The name can be wider than its narrow picture, so at the right it moves in to stay on the screen.
			local over = math.ceil(math.max(0, (at - 0.5) * wide + usual / 2 - nameEnd))
			made.name.Position = UDim2.new(0.5, -over, 1, 0)
			local key = table.find(all, kind) or at
			made.badge.Text = tostring(key % 10)
			-- A controller steps through the kinds, so no button picks one by itself.
			made.badge.Visible = not small and key <= #KEYS and KeyNames.onKeys()
		end
		for at = #kinds + 1, #tiles do
			tiles[at].button.Visible = false
		end
	end)
end

return WeaponBar

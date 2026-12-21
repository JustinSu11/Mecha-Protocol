--!strict
-- Weapon switching, as in Robocraft: one tile for each kind of weapon the mech carries, from the Fight frames of the
-- game screens design. The picked kind is gold and fires; the others stay dark. Keys 1 to 9 pick a kind, the D-pad goes
-- left and right, and a tap or click on a tile picks it. Shown only while the mech is armed and carries two kinds or
-- more, since one kind leaves nothing to pick.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local WeaponPick = require(Shared:WaitForChild("WeaponPick"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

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
}
-- In pixels, as in the design: a tile on a PC and on a phone held sideways, the gap between tiles, how far the picked
-- one rises, and how far the row sits from the edge.
local PC_TILE, PHONE_TILE = Vector2.new(118, 56), Vector2.new(74, 40)
local PC_GAP, PHONE_GAP = 12, 8
local LIFT = 6
local PC_BOTTOM, PHONE_TOP, PHONE_RIGHT = 22, 78, 10
-- Below this screen height the phone layout is used.
local PHONE_HEIGHT = 500

type Tile = { button: TextButton, count: TextLabel, badge: TextLabel }

function WeaponBar.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local ask = ReplicatedStorage:WaitForChild("PickWeapon", math.huge)
	if not ask or not ask:IsA("RemoteEvent") then
		return
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = "WeaponBar"
	gui.ResetOnSpawn = false
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")

	local tiles: { Tile } = {}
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
		local button = Ui.button(row, "", at)
		button.TextSize = 16
		local count = Ui.label(button, "", 13, Ui.fonts.number)
		count.AnchorPoint = Vector2.new(0.5, 1)
		count.Position = UDim2.new(0.5, 0, 1, -4)
		count.Size = UDim2.new(1, 0, 0, 14)
		local badge = Ui.label(button, tostring(at), 13, Ui.fonts.title)
		badge.Position = UDim2.fromOffset(-10, -10)
		badge.Size = UDim2.fromOffset(24, 24)
		badge.BackgroundTransparency = 0
		badge.BackgroundColor3 = Ui.colors.bone
		badge.TextColor3 = Color3.fromHex("#13235e")
		Ui.corner(badge, 8)
		Ui.stroke(badge)
		button.Activated:Connect(function()
			pick(kinds[at])
		end)
		return { button = button, count = count, badge = badge }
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
			if state == Enum.UserInputState.Begin then
				local at = table.find(KEYS, input.KeyCode)
				if at and kinds[at] then
					pick(kinds[at])
				end
			end
			return Enum.ContextActionResult.Sink
		end, false, table.unpack(KEYS))
		ContextActionService:BindAction("NextWeapon", function(_, state, input)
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
		local ids = if mech then WeaponPick.ids(mech) else {}
		kinds = WeaponPick.kinds(ids)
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
		local small = gui.AbsoluteSize.Y < PHONE_HEIGHT
		local size = if small then PHONE_TILE else PC_TILE
		local gap = if small then PHONE_GAP else PC_GAP
		local width = #kinds * size.X + (#kinds - 1) * gap
		row.Size = UDim2.fromOffset(width, size.Y + LIFT)
		if small then
			row.AnchorPoint = Vector2.new(1, 0)
			row.Position = UDim2.new(1, -PHONE_RIGHT, 0, PHONE_TOP - LIFT)
		else
			row.AnchorPoint = Vector2.new(0.5, 1)
			row.Position = UDim2.new(0.5, 0, 1, -PC_BOTTOM)
		end
		for at, kind in kinds do
			local made = tiles[at] or tile(at)
			tiles[at] = made
			local count = 0
			for _, id in ids do
				if WeaponPick.kindOf(id) == kind then
					count += 1
				end
			end
			local picked = kind == firing
			made.button.Visible = true
			made.button.Size = UDim2.fromOffset(size.X, size.Y)
			made.button.Position = UDim2.fromOffset((at - 1) * (size.X + gap), if picked then 0 else LIFT)
			made.button.TextSize = if small then 11 else 16
			made.button.Text = WeaponPick.label(kind) .. "\n "
			made.count.Text = `×{count}`
			made.count.TextSize = if small then 9 else 13
			made.badge.Visible = not small and at <= #KEYS
			if picked then
				Ui.tint(made.button, "Main")
			else
				Ui.flat(made.button)
				made.button.BackgroundColor3 = Ui.colors.well
				made.button.TextColor3 = Ui.colors.bone
			end
			made.count.TextColor3 = made.button.TextColor3
		end
		for at = #kinds + 1, #tiles do
			tiles[at].button.Visible = false
		end
	end)
end

return WeaponBar

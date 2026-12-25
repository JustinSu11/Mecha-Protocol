--!strict
-- The keys a mech can use in a fight, as round dials at the bottom right: spotting, boost, its ability part and repair.
-- A dial's ring fills up while it recovers, and the seconds left stand in it until it is ready. From the Fight frames of
-- the design.
-- Touch screens have buttons for the same things there, so they don't get the dials.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ability = require(Shared:WaitForChild("Ability"))
local Repair = require(Shared:WaitForChild("Repair"))
local Spotting = require(Shared:WaitForChild("Spotting"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local AbilityDials = {}

local REFRESH_EVERY = 0.1
-- In pixels: a dial, its ring, the gap between dials, how far the row sits from the corner, and the key's plate.
local SIZE, RING, GAP, EDGE, BOTTOM, KEY_HEIGHT = 60, 4, 18, 24, 30, 20
-- The letters of a dial's name and of the seconds in it, and how see-through the dial and the ring's track are.
local NAME_TEXT, SECONDS_TEXT, FADE, TRACK_FADE = 13, 22, 0.3, 0.4
local SPOT_KEY, BOOST_KEY, ABILITY_KEY, REPAIR_KEY = "Q", "Ctrl", "E", "R"
local SPOT_PAD, BOOST_PAD = Enum.KeyCode.ButtonR1, Enum.KeyCode.ButtonL2
local ABILITY_PAD, REPAIR_PAD = Enum.KeyCode.ButtonL1, Enum.KeyCode.ButtonX

type Dial = { frame: Frame, show: (text: string, share: number, color: Color3, key: string, isOff: boolean?) -> () }

local function circle(parent: Instance, color: Color3): UIStroke
	local made = Instance.new("Frame")
	made.AnchorPoint = Vector2.new(0.5, 1)
	made.Position = UDim2.new(0.5, 0, 1, -RING)
	made.Size = UDim2.fromOffset(SIZE, SIZE)
	made.BackgroundTransparency = 1
	Ui.corner(made, 999)
	made.Parent = parent
	return Ui.stroke(made, color, RING)
end

local function dial(parent: Instance, order: number): Dial
	local outer = SIZE + 2 * RING
	local frame = Instance.new("Frame")
	frame.Size = UDim2.fromOffset(outer, outer)
	frame.BackgroundColor3 = Ui.colors.steel
	frame.BackgroundTransparency = FADE
	frame.LayoutOrder = order
	Ui.corner(frame, 999)
	frame.Parent = parent
	circle(frame, Color3.new()).Transparency = TRACK_FADE
	-- Cuts the bright ring off from the top, so it seems to fill from the bottom.
	local cut = Instance.new("Frame")
	cut.AnchorPoint = Vector2.new(0, 1)
	cut.Position = UDim2.fromScale(0, 1)
	cut.BackgroundTransparency = 1
	cut.ClipsDescendants = true
	cut.Parent = frame
	local ring = circle(cut, Ui.colors.bone)
	local label = Ui.label(frame, "", NAME_TEXT, Ui.fonts.title)
	label.Size = UDim2.fromScale(1, 1)
	label.TextXAlignment = Enum.TextXAlignment.Center
	label.TextWrapped = false
	local key = Ui.key(frame, "", KEY_HEIGHT)
	key.AnchorPoint = Vector2.new(0.5, 0.5)
	key.Position = UDim2.fromScale(0.5, 1)
	return {
		frame = frame,
		show = function(text: string, share: number, color: Color3, keyText: string, isOff: boolean?)
			local isSeconds = tonumber(text) ~= nil
			label.FontFace = if isSeconds then Ui.fonts.number else Ui.fonts.title
			label.TextSize = Ui.text(if isSeconds then SECONDS_TEXT else NAME_TEXT)
			label.Text = text
			label.TextColor3 = if isOff then Ui.colors.dim else Ui.colors.bone
			cut.Size = UDim2.fromScale(1, math.clamp(share, 0, 1))
			ring.Color = color
			key.Text = keyText
		end,
	}
end

-- Whether the dials take the place of the HUD's lines about the ability and the boost.
function AbilityDials.isUsed(): boolean
	return UserInputService.PreferredInput ~= Enum.PreferredInput.Touch
end

function AbilityDials.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "AbilityDials"
	gui.ResetOnSpawn = false
	gui.Enabled = false
	local row = Instance.new("Frame")
	-- The row of weapons finds it by this name to keep clear of it.
	row.Name = "Dials"
	row.AnchorPoint = Vector2.new(1, 1)
	-- Each dial's ring sticks out past its circle, which the design's numbers count.
	row.Position = UDim2.new(1, -(EDGE - RING), 1, -(BOTTOM - RING))
	row.BackgroundTransparency = 1
	row.Parent = gui
	Ui.hug(row, Ui.list(row, GAP - 2 * RING, true), Enum.AutomaticSize.XY)
	local spot, boost, ability, repair = dial(row, 1), dial(row, 2), dial(row, 3), dial(row, 4)
	gui.Parent = player:WaitForChild("PlayerGui")

	while true do
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local isArmed = mech ~= nil and mech:GetAttribute("Armed") == true
		gui.Enabled = isArmed and AbilityDials.isUsed() and not HangarMenu.isOpen() and not Tablet.isOpen()
		if mech and gui.Enabled then
			local onPad = KeyNames.onPad()
			-- `label` while it is ready, or else the seconds until then. `wait` is how long it takes in all.
			local function recover(which: Dial, label: string, readyAt: unknown, wait: number, key: string)
				local untilTime = if typeof(readyAt) == "number" then readyAt else nil
				local now = workspace:GetServerTimeNow()
				local left = Ability.left(untilTime, now)
				local done = if left == 0 or not untilTime then 1 else 1 - (untilTime - now) / wait
				which.show(if left == 0 then label else tostring(left), done, Ui.colors.bone, key)
			end
			local spotKey = if onPad then KeyNames.pad(SPOT_PAD) else SPOT_KEY
			recover(spot, "SPOT", mech:GetAttribute("SpotReadyAt"), Spotting.MISS_WAIT, spotKey)

			local left = mech:GetAttribute("BoostLeft")
			local share = if typeof(left) == "number" then left else 1
			local full = if share > 0.999 then Ui.colors.bone else Ui.colors.filling
			boost.show("BOOST", share, full, if onPad then KeyNames.pad(BOOST_PAD) else BOOST_KEY)

			local ids: { string } = {}
			for _, block in mech:GetChildren() do
				table.insert(ids, block.Name)
			end
			local found = Ability.of(ids)
			ability.frame.Visible = found ~= nil
			if found then
				local label = string.upper(Ability.LABELS[found.name])
				local key = if onPad then KeyNames.pad(ABILITY_PAD) else ABILITY_KEY
				local energy = mech:GetAttribute("EnergyLeft")
				if found.name == "Cloak" and found.lasts and mech:GetAttribute("CloakSeen") ~= nil then
					-- A cloak that is on counts down what is left of it instead.
					local seconds, part =
						Ability.cloakLeft(if typeof(energy) == "number" then energy else 0, found.lasts)
					ability.show(tostring(seconds), part, Ui.colors.good, key)
				else
					recover(ability, label, mech:GetAttribute("AbilityReadyAt"), found.wait, key)
				end
			end

			local isRepairing = mech:GetAttribute("Repairing") == true
			local color = if isRepairing then Ui.colors.good else Ui.colors.bone
			local scrap = mech:GetAttribute("Scrap")
			local isOut = not isRepairing
				and Repair.isOutOfScrap(
					mech:GetAttribute("InMatch") == true,
					if typeof(scrap) == "number" then scrap else 0
				)
			repair.show(
				if isOut then "NO SCRAP" else "REPAIR",
				1,
				-- A grey ring: it can't be used.
				if isOut then Ui.colors.line else color,
				if onPad then KeyNames.pad(REPAIR_PAD) else REPAIR_KEY,
				isOut
			)
		end
		task.wait(REFRESH_EVERY)
	end
end

return AbilityDials

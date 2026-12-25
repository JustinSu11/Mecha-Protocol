--!strict
-- Lets the player skip a crate opening: a press anywhere on the screen, or A on a controller. A small plate says so.
local GuiService = game:GetService("GuiService")
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local Pad = require(script.Parent:WaitForChild("Pad"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local SkipCover = {}

-- How high the plate is and how far plates stay from the edge of the screen, in pixels.
local HEIGHT, EDGE = Ui.pick(34, 28), 12

export type Cover = {
	-- Covers the whole screen. Everything else of the opening can go in here.
	button: TextButton,
	isSkipped: () -> boolean,
	-- Call once the screen shows: a controller can only press what is selected, and only selects what shows.
	listen: () -> (),
	-- Call before the screen goes away.
	close: () -> (),
}

-- Words on a small plate at an edge or in a corner. `spot` says where: 0, 0 is the top left and 1, 1 the bottom right.
function SkipCover.plate(parent: Instance, spot: Vector2, words: string, size: number, height: number): TextLabel
	local label = Ui.label(parent, words, size, Ui.fonts.title)
	label.AnchorPoint = spot
	label.Position = UDim2.new(spot.X, EDGE * (1 - 2 * spot.X), spot.Y, EDGE * (1 - 2 * spot.Y))
	label.AutomaticSize = Enum.AutomaticSize.X
	label.Size = UDim2.fromOffset(0, height)
	label.BackgroundColor3 = Ui.colors.steel
	label.BackgroundTransparency = Ui.PANEL_FADE
	label.TextWrapped = false
	Ui.pad(label, 16, 0)
	Ui.corner(label, 2)
	Ui.stroke(label)
	return label
end

function SkipCover.add(gui: ScreenGui, spot: Vector2): Cover
	local button = Instance.new("TextButton")
	button.Size = UDim2.fromScale(1, 1)
	button.BackgroundTransparency = 1
	button.Text = ""
	-- No box around the whole screen while a controller has it selected.
	local noBox = Instance.new("Frame")
	noBox.BackgroundTransparency = 1
	button.SelectionImageObject = noBox
	button.Parent = gui
	local words = SkipCover.plate(button, spot, "TAP ANYWHERE TO SKIP", 15, HEIGHT)
	words.TextColor3 = Ui.colors.dim
	local skipped = false
	button.Activated:Connect(function()
		skipped = true
	end)
	return {
		button = button,
		isSkipped = function()
			return skipped
		end,
		listen = function()
			KeyNames.follow(button, function()
				local onPad = KeyNames.onPad()
				local press = if onPad
					then `PRESS {string.upper(KeyNames.pad(Enum.KeyCode.ButtonA))}`
					else "TAP ANYWHERE"
				words.Text = `{press} TO SKIP`
				if onPad then
					Pad.keep(button)
				elseif GuiService.SelectedObject == button then
					GuiService.SelectedObject = nil
				end
			end)
		end,
		close = function()
			if GuiService.SelectedObject == button then
				GuiService.SelectedObject = nil
			end
		end,
	}
end

return SkipCover

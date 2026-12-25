--!strict
-- What the screens call a button, and which hints they show: keys for a keyboard, buttons for a controller, neither
-- for touch.
local UserInputService = game:GetService("UserInputService")

local KeyNames = {}

-- The D-pad is the same on every controller.
local DPAD: { [string]: string } =
	{ DPadUp = "D-pad ▲", DPadDown = "D-pad ▼", DPadLeft = "D-pad ◀", DPadRight = "D-pad ▶" }

function KeyNames.onPad(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
end

function KeyNames.onKeys(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.KeyboardAndMouse
end

-- A button's name on the connected controller, such as "X" on an Xbox and "Square" on a PlayStation. Roblox returns
-- names such as "ButtonX" and "ButtonSquare".
function KeyNames.pad(code: Enum.KeyCode): string
	local arrow = DPAD[code.Name]
	if arrow then
		return arrow
	end
	local name = UserInputService:GetStringForKeyCode(code)
	local short = string.gsub(if name ~= "" then name else code.Name, "^Button", "")
	-- An Xbox calls that button View.
	return if short == "Select" then "View" else short
end

-- Calls `show` now and each time the player switches input, until `item` is destroyed.
function KeyNames.follow(item: Instance, show: () -> ())
	show()
	local changed = UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(show)
	item.Destroying:Connect(function()
		changed:Disconnect()
	end)
end

return KeyNames

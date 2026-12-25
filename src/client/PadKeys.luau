--!strict
-- Controller buttons that do something only while a certain screen shows, so nobody has to steer a cursor to a button.
local ContextActionService = game:GetService("ContextActionService")
local UserInputService = game:GetService("UserInputService")

local PadKeys = {}

-- Whether the player uses a controller now, on a console or anywhere else.
function PadKeys.isUsed(): boolean
	return UserInputService.PreferredInput == Enum.PreferredInput.Gamepad
end

-- Returns a function to call often, with whether the buttons work now. With `held`, a button has to be held for that many
-- seconds, for things nobody should do by accident. The button stays free for the game while the screen is away.
function PadKeys.create(name: string, keys: { [Enum.KeyCode]: () -> () }, held: number?): (boolean) -> ()
	local codes: { Enum.KeyCode } = {}
	for code in keys do
		table.insert(codes, code)
	end
	local isOn = false
	-- Goes up with each press and release, so a hold that ended early does nothing.
	local press = 0
	local function handle(_: string, state: Enum.UserInputState, input: InputObject): Enum.ContextActionResult
		press += 1
		local run = keys[input.KeyCode]
		if state == Enum.UserInputState.Begin and run then
			local this = press
			if held then
				task.delay(held, function()
					if press == this then
						run()
					end
				end)
			else
				run()
			end
		end
		-- A short press of a button that has to be held is still the game's, such as Spot on the one that skips the guide.
		return if held then Enum.ContextActionResult.Pass else Enum.ContextActionResult.Sink
	end
	return function(wanted: boolean)
		if wanted == isOn then
			return
		end
		isOn = wanted
		press += 1
		if wanted then
			ContextActionService:BindAction(name, handle, false, table.unpack(codes))
		else
			ContextActionService:UnbindAction(name)
		end
	end
end

return PadKeys

--!strict
-- Keeps Roblox's stick off while a finger is on one of our buttons in the stick's part of the screen. A button only keeps
-- the press, and the stick starts at the finger's next move: in a playtest a tap that slid 30 pixels made the mech walk 71
-- studs. The stick listens to an InputAction in Roblox's own PlayerModule, and Studio showed that neither
-- `GuiObject.InputSink` nor an action with a higher priority holds a touch back from it. If Roblox ever renames it,
-- nothing happens here and the stick starts again.
local RunService = game:GetService("RunService")
local StarterPlayer = game:GetService("StarterPlayer")

local KeptTouch = {}

-- The stick is never off for longer than this, in seconds, also when the end of a touch gets lost.
local MOST = 2

local holding = 0

-- Call it as the finger lands. Returns once it has lifted.
function KeptTouch.hold(finger: InputObject)
	local stick = StarterPlayer:FindFirstChild("ThumbstickAction", true)
	if not stick or not stick:IsA("InputAction") then
		return
	end
	if holding == 0 then
		-- Where the finger on the stick is, or below 0 without one. A player who already steers goes on.
		local at: unknown = stick:GetState()
		if typeof(at) == "Vector2" and at.X >= 0 then
			return
		end
	end
	holding += 1
	stick.Enabled = false
	local ends = os.clock() + MOST
	local over = { Enum.UserInputState.End, Enum.UserInputState.Cancel }
	while not table.find(over, finger.UserInputState) and os.clock() < ends do
		RunService.PreRender:Wait()
	end
	holding -= 1
	if holding == 0 then
		stick.Enabled = true
	end
end

return KeptTouch

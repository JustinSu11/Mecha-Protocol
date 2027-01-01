--!strict
-- Tells the server which screen the player opened, for the game's analytics. Names come from TrackingPlan.screens.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Track = {}

-- The item reported last, so a screen can say it every time it draws.
local lastItem: string? = nil
-- Whether the shop only steps aside and comes back by itself.
local isHeld = false

local function send(name: string, what: string?)
	task.spawn(function()
		local remote = ReplicatedStorage:WaitForChild("ScreenOpened", 30)
		if remote and remote:IsA("RemoteEvent") then
			remote:FireServer(name, what)
		end
	end)
end

function Track.screen(name: string)
	lastItem, isHeld = nil, false
	send(name)
end

-- The page of a part, crate or look is open in the shop.
function Track.item(id: string)
	if id ~= lastItem then
		lastItem = id
		send(id, "Item")
	end
end

-- A buy button that is grey for lack of Scrap was pressed.
function Track.short(id: string)
	send(id, "Short")
end

-- Says what is about to open the shop, from TrackingPlan.shopSources.
function Track.from(source: string)
	send(source, "From")
end

-- The shop closes for a scene and opens again by itself, so that isn't the end of the visit.
function Track.hold()
	isHeld = true
end

function Track.closed()
	if not isHeld then
		lastItem = nil
		send("", "Closed")
	end
end

-- Reports what the game is played with: touch, keyboard and mouse, or a gamepad, also when that changes.
function Track.start()
	local remote = ReplicatedStorage:WaitForChild("InputUsed", 30)
	if not remote or not remote:IsA("RemoteEvent") then
		return
	end
	local function report()
		remote:FireServer(UserInputService.PreferredInput.Name)
	end
	report()
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(report)
end

return Track

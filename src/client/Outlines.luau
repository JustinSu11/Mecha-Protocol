--!strict
-- Outlines every other mech in a fight: blue for squadmates and red for everyone else.
-- Spectators see the colors of the player they are watching.
local Players = game:GetService("Players")
local EachChild = require(script.Parent:WaitForChild("EachChild"))

local Outlines = {}

local FRIENDLY = Color3.fromRGB(70, 150, 255)
local HOSTILE = Color3.fromRGB(255, 60, 50)

function Outlines.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local player = Players.LocalPlayer

	local function refresh(mech: Instance)
		local watching = player:GetAttribute("Watching")
		local own = if typeof(watching) == "string" and watching ~= "" then watching else tostring(player.UserId)
		local outline = mech:FindFirstChild("Outline")
		-- Weapons are only armed in fights, so the hangar stays free of outlines.
		local hidden = mech:GetAttribute("Armed") ~= true or mech:GetAttribute("Cloaked") == true
		if mech.Name == own or hidden then
			if outline then
				outline:Destroy()
			end
			return
		end
		local mine = mechs:FindFirstChild(own)
		local squad = mech:GetAttribute("Squad")
		local friendly = mine ~= nil and squad ~= nil and squad == mine:GetAttribute("Squad")
		local highlight = if outline and outline:IsA("Highlight") then outline else Instance.new("Highlight")
		highlight.Name = "Outline"
		highlight.FillTransparency = 1
		highlight.OutlineColor = if friendly then FRIENDLY else HOSTILE
		-- Never shows a mech through walls.
		highlight.DepthMode = Enum.HighlightDepthMode.Occluded
		highlight.Parent = mech
	end
	local function refreshAll()
		for _, mech in mechs:GetChildren() do
			refresh(mech)
		end
	end
	player:GetAttributeChangedSignal("Watching"):Connect(refreshAll)
	EachChild.watch(mechs, function(mech)
		local connections = {}
		for _, name in { "Armed", "Squad", "Cloaked" } do
			table.insert(connections, mech:GetAttributeChangedSignal(name):Connect(refreshAll))
		end
		refreshAll()
		return function()
			for _, connection in connections do
				connection:Disconnect()
			end
		end
	end)
end

return Outlines

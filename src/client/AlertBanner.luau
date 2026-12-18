--!strict
-- Shows the server's alerts one at a time, such as someone pulling a rare part. They make no sound.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))

local AlertBanner = {}

local SHOWN_FOR = 6
local TEXT_SIZE = 18
-- The highest grade gets a bigger alert.
local BIG_TEXT_SIZE = 28

type Alert = { text: string, grade: number }

-- Returns a function to call often. It takes whether the player is in a match, where alerts never show.
function AlertBanner.create(parent: Instance): (boolean) -> ()
	local label = Instance.new("TextLabel")
	label.Name = "Alert"
	label.LayoutOrder = 2
	label.AutomaticSize = Enum.AutomaticSize.XY
	label.BackgroundColor3 = Color3.new(0, 0, 0)
	label.BackgroundTransparency = 0.2
	label.Font = Enum.Font.GothamBold
	label.TextWrapped = true
	label.Visible = false
	label.Parent = parent
	local limit = Instance.new("UISizeConstraint")
	limit.MaxSize = Vector2.new(600, math.huge)
	limit.Parent = label

	local waiting: { Alert } = {}
	local hideAt = 0
	task.spawn(function()
		local event = ReplicatedStorage:WaitForChild("Alert", math.huge)
		if not event or not event:IsA("RemoteEvent") then
			return
		end
		event.OnClientEvent:Connect(function(name: string, partId: string, crateId: string?)
			local part = Parts.list[partId]
			local what = `{part.name} ({Grades.names[part.grade]}-Grade)`
			table.insert(waiting, {
				text = if crateId
					then `{name} pulled {what} from a {Crates.list[crateId].name}!`
					else `{name} fused 10 parts into {what}!`,
				grade = part.grade,
			})
		end)
	end)

	return function(inMatch: boolean)
		if inMatch then
			-- Missed alerts aren't shown later.
			table.clear(waiting)
			label.Visible = false
			hideAt = 0
			return
		end
		local now = os.clock()
		if now < hideAt then
			return
		end
		local alert = table.remove(waiting, 1)
		label.Visible = alert ~= nil
		if alert then
			hideAt = now + SHOWN_FOR
			label.Text = alert.text
			label.TextColor3 = Color3.fromHex(Grades.colors[alert.grade])
			label.TextSize = if alert.grade == #Grades.names then BIG_TEXT_SIZE else TEXT_SIZE
		end
	end
end

return AlertBanner

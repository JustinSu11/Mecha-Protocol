--!strict
-- Shows the server's alerts one at a time, such as someone pulling a rare part. They make no sound.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local AlertLayout = require(Shared:WaitForChild("AlertLayout"))
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local AlertBanner = {}

local SHOWN_FOR = 6

type Alert = { text: string, grade: number }

-- Returns a function to call often. It takes whether the player is in a match, where alerts never show, whether alerts
-- have to wait, and the size of the screen.
function AlertBanner.create(parent: Instance): (boolean, boolean, Vector2) -> ()
	local label = Instance.new("TextLabel")
	label.Name = "Alert"
	label.BackgroundColor3 = Ui.colors.ink
	label.BackgroundTransparency = 0.1
	label.BorderSizePixel = 0
	label.FontFace = Ui.fonts.strong
	label.TextWrapped = true
	label.Visible = false
	label.Parent = parent
	-- The edge takes the grade's color too. It is drawn outside the label, so the text keeps all of its room.
	local edge = Ui.stroke(label, nil, 2)
	local limit = Instance.new("UISizeConstraint")
	limit.Parent = label

	local waiting: { Alert } = {}
	local current: Alert? = nil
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

	-- Also fits an alert that is already up, because the player can turn the phone.
	local function fit(screen: Vector2)
		local layout = AlertLayout.of(screen.X, screen.Y, current ~= nil and current.grade == #Grades.names)
		limit.MaxSize = Vector2.new(layout.width, math.huge)
		label.Size = UDim2.fromOffset(if layout.fills then layout.width else 0, 0)
		label.AutomaticSize = if layout.fills then Enum.AutomaticSize.Y else Enum.AutomaticSize.XY
		label.TextSize = layout.textSize
	end

	return function(inMatch: boolean, mustWait: boolean, screen: Vector2)
		if inMatch then
			-- Missed alerts aren't shown later.
			table.clear(waiting)
			label.Visible = false
			current, hideAt = nil, 0
			return
		end
		if mustWait then
			-- The one on screen starts over later.
			if current then
				table.insert(waiting, 1, current)
			end
			label.Visible = false
			current, hideAt = nil, 0
			return
		end
		local now = os.clock()
		if now < hideAt then
			fit(screen)
			return
		end
		local alert = table.remove(waiting, 1)
		current = alert
		label.Visible = alert ~= nil
		if alert then
			hideAt = now + SHOWN_FOR
			label.Text = alert.text
			label.TextColor3 = Ui.gradeColor(alert.grade)
			edge.Color = Ui.gradeColor(alert.grade)
			fit(screen)
		end
	end
end

return AlertBanner

--!strict
-- Interacting with a pilot nearby in the hangar: a prompt on them, and a wheel around them with what the player can do.
-- Other screens add their own slices with `add`. Built to the "Pilot wheel" frames of the emote design and the "Walk up
-- to a pilot" frame in docs/screens/stats.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")
local ClanLink = require(script.Parent:WaitForChild("ClanLink"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))
local StatsLink = require(script.Parent:WaitForChild("StatsLink"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local Track = require(script.Parent:WaitForChild("Track"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))
local UiSounds = require(script.Parent:WaitForChild("UiSounds"))

local PlayerMenu = {}

-- One slice. A lower `order` comes first, clockwise from the top. `wanted` is asked often while the wheel is open, so
-- keep it quick. `act` may take its time, and returns a line to show at the pilot, or nothing.
export type Slice = {
	name: string,
	label: string,
	icon: string,
	look: Wheel.Look?,
	order: number,
	wanted: (Player) -> boolean,
	-- Shows it in grey, where it leads nowhere.
	isOff: (() -> boolean)?,
	act: (Player) -> string?,
}

-- The key and gamepad button that open the wheel, and from how far, in studs.
local KEY, PAD, REACH = Enum.KeyCode.T, Enum.KeyCode.DPadUp, 12
local REFRESH_EVERY = 0.2
-- How long an answer such as "Invited" stands at the pilot, in seconds.
local NOTE_TIME = 3
local FAILED = "That didn't work. Try again"

local slices: { Slice } = {}

function PlayerMenu.add(slice: Slice)
	table.insert(slices, slice)
	table.sort(slices, function(a: Slice, b: Slice): boolean
		return a.order < b.order
	end)
end

-- Opens one of Roblox's own windows about a player. It throws until Roblox's menus have loaded.
local function openRoblox(window: string, target: Player): string?
	local ok = pcall(function()
		StarterGui:SetCore(window :: any, target)
	end)
	return if ok then nil else FAILED
end

local function addOwn()
	local player = Players.LocalPlayer
	local remote = ReplicatedStorage:WaitForChild("SquadInvite", math.huge)
	-- Who is a friend already. Roblox answers slowly, so until then nobody counts as one.
	local friends: { [Player]: boolean } = {}
	local function look(other: Player)
		if other == player then
			return
		end
		local ok, isFriend = pcall(function()
			return player:IsFriendsWithAsync(other.UserId)
		end)
		if ok and other.Parent then
			friends[other] = isFriend
		end
	end
	Players.PlayerAdded:Connect(look)
	Players.PlayerRemoving:Connect(function(other)
		friends[other] = nil
	end)
	for _, other in Players:GetPlayers() do
		task.spawn(look, other)
	end

	PlayerMenu.add({
		name = "Invite",
		label = "Invite to squad",
		icon = "Invite",
		look = "Main",
		order = 10,
		wanted = function(target)
			-- Someone looking for a group gets "Team up" in this place.
			return target:GetAttribute("LookingForGroup") ~= true
		end,
		isOff = function()
			-- Solo has no squads, so there the two ride to Duo, once it is open. See SquadFinder.
			return ReplicatedStorage:GetAttribute("SquadUpOpen") ~= true
		end,
		act = function(target)
			local sent, worked, problem = pcall(function(): (boolean, string?)
				return (remote :: RemoteFunction):InvokeServer("invite", target.UserId)
			end)
			UiSounds.result(sent and worked)
			return if sent and worked
				then "Invited to your squad"
				elseif sent and type(problem) == "string" then problem
				else FAILED
		end,
	})
	PlayerMenu.add({
		name = "Stats",
		label = "See stats",
		icon = "Stats",
		order = 20,
		wanted = function()
			return true
		end,
		act = function(target)
			StatsLink.see(target.UserId)
			return nil
		end,
	})
	PlayerMenu.add({
		name = "Friend",
		label = "Add friend",
		icon = "Friend",
		order = 30,
		wanted = function(target)
			return friends[target] ~= true
		end,
		act = function(target)
			return openRoblox("PromptSendFriendRequest", target)
		end,
	})
	PlayerMenu.add({
		name = "Clan",
		label = "Invite to clan",
		icon = "Clan",
		order = 40,
		wanted = function(target)
			local role = player:GetAttribute("ClanRole")
			return (role == "Leader" or role == "Officer") and target:GetAttribute("ClanId") == nil
		end,
		act = function(target)
			local worked, problem = ClanLink.ask("invite", target.UserId)
			return if worked then "Invited to your clan" elseif type(problem) == "string" then problem else FAILED
		end,
	})
	PlayerMenu.add({
		name = "Block",
		label = "Block",
		icon = "Block",
		order = 50,
		wanted = function()
			return true
		end,
		act = function(target)
			return openRoblox("PromptBlockPlayer", target)
		end,
	})
end

-- The prompt's look: the key in white, then what it does.
local function drawPrompt(prompt: ProximityPrompt, input: Enum.ProximityPromptInputType, root: BasePart): BillboardGui
	local isTouch = input == Enum.ProximityPromptInputType.Touch
	local gui = Instance.new("BillboardGui")
	gui.Name = "InteractPrompt"
	gui.Adornee = root
	gui.AlwaysOnTop = true
	gui.Active = true
	gui.ResetOnSpawn = false
	gui.Size = UDim2.fromOffset(260, 46)
	-- Beside the pilot, not on top of them.
	gui.StudsOffset = Vector3.new(2, 0, 0)
	gui.SizeOffset = Vector2.new(0.5, 0)
	local button = Instance.new("TextButton")
	button.Text = ""
	button.AutoButtonColor = false
	button.BorderSizePixel = 0
	button.BackgroundColor3 = ShopUi.colors.steel
	button.BackgroundTransparency = ShopUi.PANEL_FADE
	button.AutomaticSize = Enum.AutomaticSize.X
	button.Size = UDim2.fromOffset(0, 46)
	ShopUi.stroke(button)
	local row = ShopUi.list(button, 10, true)
	row.VerticalAlignment = Enum.VerticalAlignment.Center
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft, padding.PaddingRight = UDim.new(0, 6), UDim.new(0, 12)
	padding.Parent = button
	local keyName = if isTouch
		then "TAP"
		elseif input == Enum.ProximityPromptInputType.Gamepad then "▲"
		else UserInputService:GetStringForKeyCode(KEY)
	local key = ShopUi.label(button, if keyName ~= "" then keyName else KEY.Name, 18, ShopUi.fonts.number)
	key.Name = "Key"
	key.TextColor3 = ShopUi.colors.ink
	key.TextXAlignment = Enum.TextXAlignment.Center
	key.BackgroundTransparency = 0
	key.BackgroundColor3 = ShopUi.colors.on
	key.TextSize = ShopUi.text(if isTouch then 14 else 18)
	key.Size = UDim2.fromOffset(34, 34)
	key.LayoutOrder = 1
	local words = ShopUi.label(button, "INTERACT", 17, ShopUi.fonts.title)
	words.Name = "Words"
	words.TextWrapped = false
	words.AutomaticSize = Enum.AutomaticSize.X
	words.Size = UDim2.fromOffset(0, 34)
	words.LayoutOrder = 2
	-- A tap on the prompt counts as the key.
	button.InputBegan:Connect(function(touch)
		if
			touch.UserInputType == Enum.UserInputType.Touch
			or touch.UserInputType == Enum.UserInputType.MouseButton1
		then
			prompt:InputHoldBegin()
		end
	end)
	button.InputEnded:Connect(function(touch)
		if
			touch.UserInputType == Enum.UserInputType.Touch
			or touch.UserInputType == Enum.UserInputType.MouseButton1
		then
			prompt:InputHoldEnd()
		end
	end)
	button.Parent = gui
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	return gui
end

function PlayerMenu.start()
	local player = Players.LocalPlayer
	addOwn()
	local prompts: { [Player]: ProximityPrompt } = {}
	-- The pilot the wheel is around, and which slices it showed last.
	local target: Player? = nil
	local shownSlices = ""
	local openedAt = 0
	-- What to say at a pilot in place of "Interact", such as "Invited to your squad".
	local notes: { [Player]: { text: string, ends: number } } = {}
	local drawn: { [Player]: BillboardGui } = {}

	local wheel = Wheel.create({
		name = "PilotWheel",
		hints = { { key = KEY.Name, pad = Enum.KeyCode.ButtonB, text = "Close" } },
		hidden = function()
			target, shownSlices = nil, ""
		end,
	})

	local function rootOf(other: Player): BasePart?
		local root = other.Character and other.Character:FindFirstChild("HumanoidRootPart")
		return if root and root:IsA("BasePart") then root else nil
	end

	-- Draws the wheel's slices again if they changed, such as when the pilot starts to look for a group.
	local function fill()
		local pilot = target
		local character = pilot and pilot.Character
		local head = character and character:FindFirstChild("Head")
		if not pilot or not head or not head:IsA("BasePart") then
			wheel.hide()
			return
		end
		local options: { Wheel.Option } = {}
		local names = ""
		for _, slice in slices do
			if slice.wanted(pilot) then
				names ..= slice.name .. " "
				table.insert(options, {
					label = slice.label,
					icon = slice.icon,
					look = slice.look,
					isOff = slice.isOff ~= nil and slice.isOff(),
					act = function()
						local note = slice.act(pilot)
						if note then
							notes[pilot] = { text = note, ends = os.clock() + NOTE_TIME }
						end
					end,
				})
			end
		end
		if names ~= shownSlices then
			shownSlices = names
			wheel.show(options, head)
			-- It doesn't open when the pilot is gone or a window is up, and then it doesn't call `hidden` either.
			if not wheel.isShown() then
				target, shownSlices = nil, ""
			end
		end
	end

	local function addPrompt(other: Player, character: Model)
		local root = character:WaitForChild("HumanoidRootPart", 30)
		if not root or not root:IsA("BasePart") or other.Character ~= character then
			return
		end
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "Interact"
		prompt.ActionText = "Interact"
		prompt.ObjectText = other.DisplayName
		prompt.KeyboardKeyCode = KEY
		prompt.GamepadKeyCode = PAD
		prompt.MaxActivationDistance = REACH
		prompt.RequiresLineOfSight = false
		-- Only the nearest pilot shows one, and the rig's own prompts still show beside it.
		prompt.Exclusivity = Enum.ProximityPromptExclusivity.OnePerButton
		prompt.Style = Enum.ProximityPromptStyle.Custom
		prompt.Enabled = false
		prompt.PromptShown:Connect(function(input)
			local old = drawn[other]
			if old then
				old:Destroy()
			end
			drawn[other] = drawPrompt(prompt, input, root)
		end)
		prompt.PromptHidden:Connect(function()
			local gui = drawn[other]
			if gui then
				gui:Destroy()
				drawn[other] = nil
			end
		end)
		prompt.Triggered:Connect(function()
			if target then
				return
			end
			target, shownSlices, openedAt = other, "", os.clock()
			Track.screen("PlayerMenu")
			fill()
		end)
		prompt.Parent = root
		prompts[other] = prompt
	end
	local function join(other: Player)
		if other == player then
			return
		end
		other.CharacterAdded:Connect(function(character)
			addPrompt(other, character)
		end)
		if other.Character then
			addPrompt(other, other.Character)
		end
	end
	Players.PlayerAdded:Connect(join)
	Players.PlayerRemoving:Connect(function(other)
		prompts[other], notes[other] = nil, nil
		local gui = drawn[other]
		if gui then
			gui:Destroy()
			drawn[other] = nil
		end
		if target == other then
			wheel.hide()
		end
	end)
	for _, other in Players:GetPlayers() do
		task.spawn(join, other)
	end

	-- The same key closes it. The press that opened it can arrive here too, so that one doesn't count.
	UserInputService.InputBegan:Connect(function(input)
		if (input.KeyCode == KEY or input.KeyCode == PAD) and target and os.clock() - openedAt > REFRESH_EVERY then
			wheel.hide()
		end
	end)

	while true do
		-- On foot in the hangar with nothing else open. StatsLink knows, because the Stats window needs the same.
		local isFree = StatsLink.canOpen and not Tablet.isOpen() and not HangarMenu.isOpen()
		if target then
			local mine, theirs = rootOf(player), rootOf(target)
			local isNear = mine ~= nil and theirs ~= nil and (mine.Position - theirs.Position).Magnitude <= REACH * 2
			if isFree and isNear then
				fill()
			else
				wheel.hide()
			end
		end
		for other, prompt in prompts do
			prompt.Enabled = isFree and target == nil
			local note, gui = notes[other], drawn[other]
			local words = gui and gui:FindFirstChild("Words", true)
			if words and words:IsA("TextLabel") then
				local isNoted = note ~= nil and os.clock() < note.ends
				words.Text = if isNoted then string.upper(note.text) else "INTERACT"
			end
		end
		task.wait(REFRESH_EVERY)
	end
end

return PlayerMenu

--!strict
-- The emote wheel and the emotes a pilot does on foot in the hangar. Hold G, point and let go, or press G and click.
-- Phones get a button. Built to the first frame in docs/screens/emotes.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local List = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Emotes"))
local EmoteFigure = require(script.Parent:WaitForChild("EmoteFigure"))
local EmoteScreen = require(script.Parent:WaitForChild("EmoteScreen"))
local SquadSigns = require(script.Parent:WaitForChild("SquadSigns"))
local StatsLink = require(script.Parent:WaitForChild("StatsLink"))
local TouchButtons = require(script.Parent:WaitForChild("TouchButtons"))
local Track = require(script.Parent:WaitForChild("Track"))
local Wheel = require(script.Parent:WaitForChild("Wheel"))

local Emotes = {}

local ACTION = "Emote"
local KEY, PAD = Enum.KeyCode.G, Enum.KeyCode.DPadDown
-- A shorter press than this leaves the wheel open for a click or a tap, in seconds.
local HOLD = 0.3
local FADE = 0.2

type Running = { track: AnimationTrack?, humanoid: Humanoid }

function Emotes.start()
	local player = Players.LocalPlayer
	task.spawn(EmoteFigure.load)
	-- Without a track, it is Squad up.
	local current: Running? = nil

	local function stop()
		local running = current
		current = nil
		if running and running.track then
			running.track:Stop(FADE)
		elseif running then
			SquadSigns.stop()
		end
	end

	local function play(emote: List.Emote)
		stop()
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
		if not humanoid or not animator or humanoid.Health <= 0 or not StatsLink.canOpen then
			return
		end
		if not emote.animation then
			current = { humanoid = humanoid }
			SquadSigns.look()
			return
		end
		local animation = Instance.new("Animation")
		animation.AnimationId = emote.animation
		-- Everyone else sees it too, because Roblox copies what a player's own avatar does.
		local track = animator:LoadAnimation(animation)
		track.Priority = Enum.AnimationPriority.Action
		track.Looped = emote.loops
		track:Play(FADE)
		local running: Running = { track = track, humanoid = humanoid }
		current = running
		track.Ended:Once(function()
			track:Destroy()
			if current == running then
				current = nil
			end
		end)
	end

	local wheel = Wheel.create({
		name = "EmoteWheel",
		hints = { { key = "G", text = "Hold, point, let go" }, { key = "1-8", text = "Quick pick" } },
		more = { text = "Change emotes", act = EmoteScreen.open },
	})
	local function open()
		local options: { Wheel.Option } = {}
		for _, emote in EmoteScreen.order() do
			local isOff = emote.id == List.SQUAD_UP and ReplicatedStorage:GetAttribute("SquadUpOpen") ~= true
			table.insert(options, {
				label = emote.label,
				note = emote.note,
				isOff = isOff,
				draw = function(slot: Frame)
					EmoteFigure.draw(slot, emote)
				end,
				act = function()
					play(emote)
				end,
			})
		end
		Track.screen("Emotes")
		wheel.show(options)
	end

	local pressedAt: number? = nil
	local function onPress(_: string, state: Enum.UserInputState): Enum.ContextActionResult
		if state == Enum.UserInputState.Begin then
			if wheel.isShown() then
				wheel.hide()
				pressedAt = nil
			else
				pressedAt = os.clock()
				open()
			end
		elseif state == Enum.UserInputState.End and pressedAt then
			local held = os.clock() - pressedAt
			pressedAt = nil
			if wheel.isShown() and not wheel.take() and held >= HOLD then
				wheel.hide()
			end
		end
		return Enum.ContextActionResult.Sink
	end

	local bound = false
	-- Roblox only makes the button if there is a touch screen at that moment.
	UserInputService:GetPropertyChangedSignal("TouchEnabled"):Connect(function()
		if bound then
			bound = false
			ContextActionService:UnbindAction(ACTION)
		end
	end)
	RunService.Heartbeat:Connect(function()
		-- On foot in the hangar with no window open.
		local isFree = StatsLink.canOpen
		if isFree and not bound then
			bound = true
			ContextActionService:BindAction(ACTION, onPress, true, KEY, PAD)
			ContextActionService:SetTitle(ACTION, "Emote")
			TouchButtons.arrange()
		elseif bound and not isFree then
			bound = false
			ContextActionService:UnbindAction(ACTION)
			wheel.hide()
		end
		-- Any step ends an emote.
		local running = current
		if running then
			local humanoid = running.humanoid
			local moves = humanoid.MoveDirection.Magnitude > 0 or humanoid.Jump
			if moves or humanoid.Health <= 0 or not humanoid:IsDescendantOf(workspace) then
				stop()
			end
		end
	end)
end

return Emotes

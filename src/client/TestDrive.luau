--!strict
-- TEST in the builder, BACK TO BUILD and TRY IT on a part's page. A button calls `start`, `back` or `try`. What the
-- builder looked like is only kept for this visit to the game. The player attribute `Testing` says whether a test drive
-- is on, and `Trying` and `TryEndsAt` which part is tried and until when.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local Builder = require(script.Parent:WaitForChild("Builder"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local Track = require(script.Parent:WaitForChild("Track"))

local TestDrive = {}

local UNREACHED = "Couldn't reach the server. Try again."

-- The shop's tab that sells parts at their usual price, and the one a part was last tried from.
local PARTS = "Parts"
local triedFrom = PARTS

local visit: Builder.Visit? = nil

-- Returns whether the server did it, and why not.
local function ask(remote: Instance?, argument: boolean | string): (boolean, string?)
	if not remote or not remote:IsA("RemoteFunction") then
		return false, UNREACHED
	end
	local sent, worked, problem = pcall(function()
		return remote:InvokeServer(argument)
	end)
	if not sent then
		return false, UNREACHED
	end
	return worked == true, if type(problem) == "string" then problem else nil
end

-- Whether a press of TEST still waits for the server.
local starting = false

-- Saves the open build and drives it in the yard. The builder says why if it can't, and stays open.
function TestDrive.start()
	-- A second press would only be told to wait, with an error sound, as the first one drives out.
	if starting then
		return
	end
	starting = true
	local left = Builder.leaveFor(function(): string?
		local worked, problem = ask(ReplicatedStorage:WaitForChild("TestDrive", 10), true)
		return if worked then nil else problem or UNREACHED
	end)
	starting = false
	if left then
		visit = left
	end
end

-- The docked mech can reach this device a moment after the server's answer. The shop hides until it has, and the
-- builder stays shut.
local TRIES, BETWEEN = 8, 0.3

-- The shop's tab the last part was tried from, such as "Black Market".
function TestDrive.triedFrom(): string
	return triedFrom
end

-- Opens the shop at the part `id`, in the tab it was tried from.
function TestDrive.showPart(id: string)
	task.spawn(function()
		Track.from("Try it")
		for _ = 1, TRIES do
			HangarMenu.open(triedFrom, id)
			task.wait(BETWEEN)
			if HangarMenu.isOpen() then
				return
			end
		end
	end)
end

-- Puts the mech back in its dock. A test drive opens the builder as it was, and a try the shop at that part. Returns
-- whether it worked, and why not.
function TestDrive.back(): (boolean, string?)
	local tried = Players.LocalPlayer:GetAttribute("Trying")
	local worked, problem = ask(ReplicatedStorage:WaitForChild("TestDrive", 10), false)
	if worked and type(tried) == "string" then
		TestDrive.showPart(tried)
	elseif worked then
		local kept = visit
		visit = nil
		task.spawn(function()
			for _ = 1, TRIES do
				if not Builder.refusal() then
					break
				end
				task.wait(BETWEEN)
			end
			Builder.open(nil, false, kept)
		end)
	end
	return worked, problem
end

-- Puts the part `id` on the player's mech in the yard for a minute. `tab` is the shop's tab it was picked in, if that
-- isn't Parts. Returns whether it worked, and why not.
function TestDrive.try(id: string, tab: string?): (boolean, string?)
	local worked, problem = ask(ReplicatedStorage:WaitForChild("TryPart", 10), id)
	if worked then
		triedFrom = tab or PARTS
	end
	return worked, problem
end

return TestDrive

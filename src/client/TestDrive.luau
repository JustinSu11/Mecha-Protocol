--!strict
-- TEST in the builder, BACK TO BUILD and TRY IT on a part's page. A button calls `start`, `back` or `try`. What the
-- builder looked like is only kept for this visit to the game. The player attribute `Testing` says whether a test drive
-- is on, and `Trying` and `TryEndsAt` which part is tried and until when.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local Builder = require(script.Parent:WaitForChild("Builder"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))

local TestDrive = {}

local UNREACHED = "Couldn't reach the server. Try again."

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

-- The docked mech can reach this device a moment after the server's answer, and the shop hides until it has.
local TRIES, BETWEEN = 8, 0.3

-- Opens the shop at the part `id`.
function TestDrive.showPart(id: string)
	task.spawn(function()
		for _ = 1, TRIES do
			HangarMenu.open("Parts", id)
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
		Builder.open(nil, false, visit)
		visit = nil
	end
	return worked, problem
end

-- Puts the part `id` on the player's mech in the yard for a minute. Returns whether it worked, and why not.
function TestDrive.try(id: string): (boolean, string?)
	return ask(ReplicatedStorage:WaitForChild("TryPart", 10), id)
end

return TestDrive

--!strict
-- TEST in the builder, BACK TO BUILD and TRY IT on a part's page. A button calls `start`, `back` or `try`. What the
-- builder looked like is only kept for this visit to the game. The player attribute `Testing` says whether a test drive
-- is on, and `Trying` and `TryEndsAt` which part is tried and until when.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Builder = require(script.Parent:WaitForChild("Builder"))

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

-- Saves the open build and drives it in the yard. The builder says why if it can't, and stays open.
function TestDrive.start()
	local left = Builder.leaveFor(function(): string?
		local worked, problem = ask(ReplicatedStorage:WaitForChild("TestDrive", 10), true)
		return if worked then nil else problem or UNREACHED
	end)
	if left then
		visit = left
	end
end

-- Puts the mech back in its dock and opens the builder as it was. Returns whether it worked, and why not.
function TestDrive.back(): (boolean, string?)
	local worked, problem = ask(ReplicatedStorage:WaitForChild("TestDrive", 10), false)
	if worked then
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

-- The plugin. In Edit: workspace:SetAttribute("MechaCode", "before"), "swap", "check" or "undo". It answers in the output with lines
-- that start with CODE, and takes the attribute away again when it is done.
if game:GetService("RunService"):IsRunning() then
	return
end
local Swap = require(script.Swap)
local HttpService = game:GetService("HttpService")
local before = HttpService:JSONDecode(script.Before.Value)
local after = HttpService:JSONDecode(script.After.Value)
local old: { { item: Instance, parent: Instance } }? = nil

local function run(asked: string)
	if asked == "before" then
		Swap.compare(game, before, print)
	elseif asked == "swap" then
		if old then
			print("CODE was put in already")
			return
		end
		old = Swap.put(game, script.Pack)
		Swap.compare(game, after, print)
	elseif asked == "check" then
		Swap.compare(game, after, print)
	elseif asked == "undo" and old then
		for _, path in Swap.FOLDERS do
			for _, entry in old do
				local now = if entry.item.Name == path[#path] then entry.parent:FindFirstChild(path[#path]) else nil
				if now then
					now:Destroy()
				end
			end
		end
		for _, entry in old do
			entry.item.Parent = entry.parent
		end
		old = nil
		Swap.compare(game, before, print)
	else
		print(`CODE doesn't know "{asked}", or has nothing to undo`)
	end
end

local isBusy = false
workspace:GetAttributeChangedSignal("MechaCode"):Connect(function()
	local asked = workspace:GetAttribute("MechaCode")
	if type(asked) ~= "string" or isBusy then
		return
	end
	isBusy = true
	local ok, problem = pcall(run, asked)
	if not ok then
		print(`CODE FAILED: {problem}`)
	end
	workspace:SetAttribute("MechaCode", nil)
	print(`CODE done: {asked}`)
	isBusy = false
end)
print(`CODE plugin ready, {script.Commit.Value}`)

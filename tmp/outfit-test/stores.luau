-- Data stores in memory, so the test never touches the game's real ones.
local HttpService = game:GetService("HttpService")
local Fake = {}
local all = {}
local function copy(value)
	return if type(value) == "table" then HttpService:JSONDecode(HttpService:JSONEncode(value)) else value
end
local function store(name)
	local found = all[name]
	if found then
		return found
	end
	local data, made = {}, {}
	function made:GetAsync(key)
		task.wait(0.05)
		return copy(data[key])
	end
	function made:SetAsync(key, value)
		task.wait(0.05)
		data[key] = copy(value)
	end
	function made:RemoveAsync(key)
		task.wait(0.05)
		data[key] = nil
	end
	function made:UpdateAsync(key, change)
		task.wait(0.05)
		local result = change(copy(data[key]))
		if result ~= nil then
			data[key] = copy(result)
		end
		return copy(data[key])
	end
	function made:IncrementAsync(key, by)
		task.wait(0.05)
		data[key] = (data[key] or 0) + by
	end
	function made:GetSortedAsync(_, size)
		task.wait(0.05)
		local rows = {}
		for key, value in data do
			table.insert(rows, { key = key, value = value })
		end
		table.sort(rows, function(a, b)
			return a.value > b.value
		end)
		return {
			GetCurrentPage = function()
				return table.move(rows, 1, math.min(#rows, size), 1, {})
			end,
		}
	end
	all[name] = made
	return made
end
function Fake:GetDataStore(name)
	return store(name)
end
function Fake:GetOrderedDataStore(name)
	return store(name)
end
-- LookupBudget asks how many requests are left.
function Fake:GetRequestBudgetForRequestType()
	return 1000
end
-- Stands in for MessagingService too: one server has nobody to tell.
function Fake:PublishAsync() end
function Fake:SubscribeAsync() end
return Fake

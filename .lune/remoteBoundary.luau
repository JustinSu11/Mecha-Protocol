-- Project lint rule: client input enters the server only through src/server/Remotes/.
local ALLOWED = "src/server/Remotes/"
local HANDLERS = { "OnServerEvent", "OnServerInvoke" }

local function findViolations(path: string, source: string): { string }
	local violations = {}
	if string.sub(path, 1, #ALLOWED) == ALLOWED then
		return violations
	end
	for number, line in string.split(source, "\n") do
		local code = string.split(line, "--")[1]
		for _, handler in HANDLERS do
			if string.find(code, handler, 1, true) then
				table.insert(
					violations,
					`{path}:{number}: {handler} is only allowed in {ALLOWED}. Move the handler there and validate every argument before using it.`
				)
			end
		end
	end
	return violations
end

return { findViolations = findViolations }

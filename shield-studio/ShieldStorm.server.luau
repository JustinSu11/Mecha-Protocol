--!strict
-- For a local copy only. A mech whose shield broke gets a full one 3 seconds later, so that shields take hits and break
-- all the time. It prints a line that starts with SHIELDS every 10 seconds.
local Server = game:GetService("ServerScriptService"):WaitForChild("Server") :: any
local MechHealth = require(Server:WaitForChild("MechHealth")) :: any
local mechs = workspace:WaitForChild("Mechs", math.huge) :: Instance
local WAITS = 3
local brokeAt: { [Instance]: number } = {}
local breaks, hits = 0, 0
local last: { [Instance]: number } = {}
print("SHIELDS ready")
local said = os.clock()
while true do
	task.wait(0.1)
	local now, count = os.clock(), 0
	for _, mech in mechs:GetChildren() do
		local left = mech:GetAttribute("Shield")
		if typeof(left) ~= "number" or mech:GetAttribute("Armed") ~= true then
			continue
		end
		count += 1
		if left < (last[mech] or left) then
			hits += 1
		end
		last[mech] = left
		if left > 0 then
			brokeAt[mech] = nil
		elseif not brokeAt[mech] then
			brokeAt[mech] = now
			breaks += 1
		elseif now - brokeAt[mech] >= WAITS then
			brokeAt[mech] = nil
			MechHealth.newFight(mech)
		end
	end
	for mech in last do
		if not mech.Parent then
			last[mech], brokeAt[mech] = nil, nil
		end
	end
	if now - said >= 10 then
		print(`SHIELDS {count} armed mechs, {breaks} shields broke and {hits} times one got weaker in 10 seconds`)
		said, breaks, hits = now, 0, 0
	end
end

--!strict
-- For a local copy only. It prints lines that start with STORM (how long each mech is outside the closing circle), MELEE
-- (the bots that drive a melee mech and what became of them) and CLOAK (each time a mech hides).
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local mechs = workspace:WaitForChild("Mechs")
local state = ReplicatedStorage:WaitForChild("MatchState")

local function number(from: Instance, name: string): number
	local value = from:GetAttribute(name)
	return if typeof(value) == "number" then value else 0
end
local function blades(mech: Instance): number
	local count = 0
	for _, thing in mech:GetChildren() do
		if string.find(thing.Name, "Blade") or string.find(thing.Name, "Fist") then
			count += 1
		end
	end
	return count
end
local function what(mech: Instance): string
	return `{mech.Name} ({math.round(number(mech, "Power"))} Power, {blades(mech)} blades or arms)`
end

local function watch(mech: Instance)
	local outAt: number? = nil
	local hidAt: number? = nil
	mech:GetAttributeChangedSignal("Armed"):Connect(function()
		if mech:GetAttribute("Armed") == true and state:GetAttribute("Phase") == "Fight" and blades(mech) > 0 then
			print("MELEE fights:", what(mech))
		end
	end)
	mech:GetAttributeChangedSignal("Outside"):Connect(function()
		if mech:GetAttribute("Outside") == true then
			outAt = os.clock()
		elseif outAt then
			local seconds = os.clock() - outAt
			outAt = nil
			if seconds > 3 then
				print("STORM back inside", what(mech), `after {math.round(seconds)} s`)
			end
		end
	end)
	mech:GetAttributeChangedSignal("Cloaked"):Connect(function()
		local isOn = mech:GetAttribute("Cloaked") == true
		if isOn then
			hidAt = os.clock()
			print("CLOAK on", mech.Name, `energy {math.round(number(mech, "EnergyLeft"))}`)
		elseif hidAt then
			print(
				"CLOAK off",
				mech.Name,
				`after {string.format("%.1f", os.clock() - hidAt)} s, energy {math.round(number(mech, "EnergyLeft"))}`,
				if mech:GetAttribute("Outside") == true then "outside the circle" else "inside"
			)
			hidAt = nil
		end
	end)
	mech.AncestryChanged:Connect(function()
		if mech.Parent then
			return
		end
		if outAt then
			print("STORM gone outside", what(mech), `after {math.round(os.clock() - outAt)} s`)
			outAt = nil
		end
		if number(mech, "Power") >= 1400 then
			print("MELEE gone", mech.Name, `{number(mech, "Kills")} kills, {math.round(number(mech, "Dealt"))} dealt`)
		end
	end)
end
mechs.ChildAdded:Connect(watch)
for _, mech in mechs:GetChildren() do
	watch(mech)
end
print("STORM ready")
while true do
	task.wait(10)
	local far = {}
	for _, mech in mechs:GetChildren() do
		if mech:GetAttribute("Outside") == true then
			table.insert(far, mech.Name)
		end
	end
	if #far > 0 then
		print("STORM outside now:", table.concat(far, ", "))
	end
end

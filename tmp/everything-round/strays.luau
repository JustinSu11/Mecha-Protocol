-- Lists every script in the place that doesn't come from the repo, such as a test script that somebody forgot.
-- Only looks. Run it in Edit. Each STRAY line is a finding: say it word for word, take nothing out without my word.
local ROOTS: { Instance } = {}
for _, at in
	{
		{ game:GetService("ReplicatedFirst"), "Join" },
		{ game:GetService("ServerScriptService"), "Server" },
		{ game:GetService("ReplicatedStorage"), "Shared" },
		{ game:GetService("StarterPlayer").StarterPlayerScripts, "Client" },
	} :: { { any } }
do
	local root = at[1]:FindFirstChild(at[2])
	if root then
		table.insert(ROOTS, root)
	end
end
local PLACES = {
	workspace,
	game:GetService("ReplicatedFirst"),
	game:GetService("ReplicatedStorage"),
	game:GetService("ServerScriptService"),
	game:GetService("ServerStorage"),
	game:GetService("StarterGui"),
	game:GetService("StarterPack"),
	game:GetService("StarterPlayer"),
	game:GetService("Lighting"),
	game:GetService("SoundService"),
	game:GetService("Teams"),
}
local ours, strays = 0, 0
for _, place in PLACES do
	for _, item in place:GetDescendants() do
		if not item:IsA("LuaSourceContainer") then
			continue
		end
		local isOurs = false
		for _, root in ROOTS do
			isOurs = isOurs or item == root or item:IsDescendantOf(root)
		end
		if isOurs then
			ours += 1
			continue
		end
		strays += 1
		local first = string.match(item.Source, "[^\n]+") or ""
		warn(
			"STRAY",
			item.ClassName,
			item:GetFullName(),
			`{#item.Source} letters, starts with: {string.sub(first, 1, 120)}`
		)
	end
end
print("STRAY done:", `{ours} scripts from the repo, {strays} others, {#ROOTS} of 4 folders found`)

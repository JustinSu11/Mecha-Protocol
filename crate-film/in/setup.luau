-- Run in Edit with execute_luau, in the LOCAL COPY only, before pressing Play.
local kit = game:GetService("ServerStorage"):FindFirstChild("ScrapyardKit")
local RS = game:GetService("ReplicatedStorage")
if kit and not RS:FindFirstChild("FilmSkies") then
	local skies = kit.Skies:Clone()
	skies.Name = "FilmSkies"
	skies.Parent = RS
end
workspace.StreamingEnabled = false
local names = {}
for _, sky in RS.FilmSkies:GetChildren() do
	table.insert(names, sky.Name)
end
return "streaming off, skies: " .. table.concat(names, ", ")

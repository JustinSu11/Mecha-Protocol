-- Run in EDIT mode after the test. Takes out only what setup.luau put in.
for _, parent in { game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts } do
	local made = parent:FindFirstChild("WeakPlay")
	if made then
		made:Destroy()
	end
end
workspace:SetAttribute("MechTest", nil)
print("PLAY clean")

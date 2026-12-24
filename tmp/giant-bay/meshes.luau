-- In this test the dock's meshes come from BayLook, where they carry the coordinates of the hangar's pictures.
return function()
	local parts, count = {}, 0
	for name, part in require(game:GetService("ReplicatedStorage").BayLook.make)().source do
		if string.match(name, "^Dock%a+%.") or string.match(name, "^Lift%a+%.") then
			parts[name] = part
			count += 1
		end
	end
	return parts, count
end

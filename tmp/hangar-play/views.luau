--!nocheck
-- Test only. Where the camera stands for the pictures. A view is { bay, camera, what it looks at }, the last two in the axes of that
-- bay: x along the ring, y up, z away from the middle of the yard. `home` is the bay of the player.
local V = Vector3.new
return function(home)
	-- Screen 1 looks at bay 1, screen 2 at bay 9, and so on: the one closest to the player's bay.
	local screenBay = math.round((home - 1) / 8) % 4 * 8 + 1
	return {
		own = { home, V(-104, 18, 3852), V(40, 103, 4180) },
		lift = { home, V(250, 8, 3920), V(60, 120, 4150) },
		hall = { home, V(-900, 200, 3840), V(500, 150, 3870) },
		out = { home, V(0, 150, 4330), V(0, 90, 4130) },
		gate = { home + 0.4, V(0, 34, 2560), V(0, 190, 3300) },
		outside = { home, V(0, 150, 2270), V(0, 170, 3270) },
		tall = { 3, V(90, 60, 2620), V(0, 190, 3390) },
		fronts = { home + 1, V(-400, 120, 2320), V(300, 270, 3230) },
		targets = { home + 0.5, V(200, 120, 2050), V(0, 120, 1200) },
		across = { home, V(0, 150, 3170), V(0, 140, 0) },
		high = { home + 1, V(0, 900, 2900), V(0, 120, 200) },
		stage = { screenBay + 1.2, V(0, 90, 1330), V(0, 280, 0) },
		screen = { screenBay, V(0, 200, 900), V(0, 370, 267) },
		strip = { screenBay, V(0, 60, 640), V(0, 194, 268) },
	}
end

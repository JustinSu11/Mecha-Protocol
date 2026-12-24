--!strict
-- Watches each child of a folder for as long as it is in it. With streaming on, a mech that goes far away is the same
-- instance when it comes back, with whatever was connected to it still there. So what was set up for a child is undone
-- when it leaves, or it would all be there twice.
local EachChild = {}

-- `watch` sets a child up, and returns how to undo that.
function EachChild.watch(folder: Instance, watch: (child: Instance) -> () -> ())
	local undos: { [Instance]: () -> () } = {}
	local function add(child: Instance)
		if not undos[child] then
			undos[child] = watch(child)
		end
	end
	folder.ChildAdded:Connect(add)
	folder.ChildRemoved:Connect(function(child)
		local undo = undos[child]
		if undo then
			undos[child] = nil
			undo()
		end
	end)
	for _, child in folder:GetChildren() do
		add(child)
	end
end

return EachChild

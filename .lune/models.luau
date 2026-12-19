-- Run `lune run models <folder>` on exported models before uploading them. It prints how many triangles each one has, and
-- fails if any of them has too many meshes or can't be used.
local fs = require("@lune/fs")
local process = require("@lune/process")

local MeshBudget = require("./meshBudget")

local root = process.args[1]
if not root or not fs.isDir(root) then
	print("Usage: lune run models <folder with parts/, map/ or effects/ in it>")
	process.exit(1)
end

local count, failed = 0, 0

local function checkAll(inner: string)
	for _, name in fs.readDir(`{root}/{inner}`) do
		local path = if inner == "" then name else `{inner}/{name}`
		if fs.isDir(`{root}/{path}`) then
			checkAll(path)
			continue
		end
		local report = MeshBudget.read(fs.readFile(`{root}/{path}`))
		local problems = MeshBudget.check(path, report)
		count += 1
		local verdict = if #problems == 0 then "ok  " else "FAIL"
		print(`{verdict} {path}: {report.triangles} triangles, {report.meshes} meshes`)
		for _, problem in problems do
			print(`     {problem}`)
		end
		if #problems > 0 then
			failed += 1
		end
	end
end

checkAll("")
print(`\n{count} models checked, {failed} over a limit or unusable.`)
if count == 0 or failed > 0 then
	process.exit(1)
end

--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local a = require("@lune/process").args
local r = require("./duel").run(builds[a[1]], builds[a[2]], { miss = 2, reaction = 0.4, holds = 1e9, chase = true, apart = tonumber(a[3]), cloak = a[4] == "1", trace = true, fist = 149 }, tonumber(a[5]))
for k, v in r do print(k, v) end

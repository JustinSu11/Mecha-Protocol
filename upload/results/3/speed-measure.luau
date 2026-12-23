local SEC=20
local St=game:GetService("Stats") local rs=game:GetService("RunService") local cam=workspace.CurrentCamera
local function get(k) local ok,v=pcall(function() return (St::any)[k] end) return ok and v or -1 end
local keys={"FrameTime","HeartbeatTime","RenderCPUFrameTime","RenderGPUFrameTime","SceneDrawcallCount","SceneTriangleCount","ShadowsDrawcallCount","ShadowsTriangleCount"}
local sum={} for _,k in keys do sum[k]=0 end
local ds={} local t=os.clock()
while os.clock()-t<SEC do table.insert(ds,(rs.RenderStepped:Wait())) for _,k in keys do sum[k]+=get(k) end end
local s=os.clock()-t local n=#ds table.sort(ds)
local o={("fps avg %.1f median %.1f slowest1%% %.1f"):format(n/s,1/ds[n//2],1/ds[math.floor(n*.99)])}
for _,k in keys do table.insert(o,("%s %.5f"):format(k,sum[k]/n)) end
local seen,meshes,full,tot=0,{},0,0
for _,m in workspace.Mechs:GetChildren() do if m.Name:sub(1,5)=="Extra" and m.PrimaryPart then
 local _,on=cam:WorldToViewportPoint(m.PrimaryPart.Position) if on then seen+=1 end
 local c=0 for _,d in m:GetDescendants() do if d:IsA("BasePart") and d.Transparency<1 then c+=1 end if d.Name:find("Full") then full+=1 end end
 tot+=1 local i=(tonumber(m.Name:sub(6))-1)%8+1 meshes[i]=math.max(meshes[i] or 0,c) end end
table.insert(o,"on screen "..seen.."/"..tot.." visible pieces (meshes or blocks) per design "..table.concat(meshes,",").." named Full "..full.." view "..tostring(cam.ViewportSize))
return table.concat(o,"\n")

-- Shared by the build tools: waits until Roblox has packed a set of texture maps.
local LS=game:GetService("LogService") local function fails() local n=0 for _,l in LS:GetLogHistory() do if l.message:find("Failed to upload TexturePack") then n+=1 end end return n end
local slow=0 local function pack(o) -- Roblox packs each set of maps once and allows only a few a minute: one at a time, retry when refused
 for t=1,5 do local b=fails() task.wait(3.5) if fails()==b then return end slow+=1 task.wait(20*t) local r=o.RoughnessMap o.RoughnessMap="" task.wait(.2) o.RoughnessMap=r end end

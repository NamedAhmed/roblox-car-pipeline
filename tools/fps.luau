-- average and slowest frames over 3 seconds, plus what is being drawn
local RS, St = game:GetService("RunService"), game:GetService("Stats") local t = {} local e = os.clock() + 3
while os.clock() < e do t[#t + 1] = RS.RenderStepped:Wait() end table.sort(t) local s = 0 for _, v in t do s += v end
return ("%.0f fps, slowest 1%% %.1f ms | %d draws, %.2fM triangles, gpu %.1f ms, cpu %.1f ms, texture+mesh %d MB"):format(#t / s, t[math.ceil(#t * .99)] * 1000, St.SceneDrawcallCount, St.SceneTriangleCount / 1e6, St.RenderGPUFrameTime * 1000, St.RenderCPUFrameTime * 1000, St:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsTexture) + St:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.GraphicsMeshParts))

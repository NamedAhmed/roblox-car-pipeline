-- Cinematic driving style. Hooks run inside the predicted simulation: anything that changes must live in `s`, never in a variable up here.
-- state: extra remembered numbers. input(spec, s, i, c): edit the driver's input `i`. assist(spec, s, i, c): return extra change in velocity, extra change in spin.
local Style = { state = {} }
return Style

# sh tools/pics.sh   four standard photos of the Skyline in Play -> shots/ysheet.jpg
python tools/look.py y1 Skyline -11 3.6 -16.5 0 .2 -.6 36; python tools/look.py y2 Skyline -5 2.6 -11 -.4 .3 -3 40; python tools/look.py y3 Skyline -9 1.4 6 0 0 -1 50; python tools/look.py y4 Skyline 14 4 14 0 .5 0 45; python tools/sheet.py ysheet y1 y2 y3 y4

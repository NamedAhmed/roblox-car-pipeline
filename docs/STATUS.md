# Status

Last updated 25 December 2026.

## Speed

Measured on a desktop with 15 cars on the test ground, at the highest graphics level.

| | Now | Target |
|---|---|---|
| Parked cars all in view | 135 to 154 fps between runs | 144 fps |
| 20 seconds of hard driving | 143 fps, slowest frame 16 ms | 144 fps, no frame over 20 ms |
| 100 cars, 24 moving, one crash | not measured | 120 fps |
| Mid-range phone | not measured | 60 fps, never under 45 |

`python tools/perf.py` and `python tools/drive_perf.py` repeat the first two.

## Tested

- Every car in every style, without Studio
- Getting in and out of the ten new cars
- Boots with a lid, a front lid and none
- Pushing over a car that lies on its roof
- Crashes from 8 to 50 km/h
- Touch controls and the customise panel in the phone and tablet simulator
- Joints and a cannon on a test vehicle

## Not tested

- A real controller, and a real phone
- More than one player since the ten new cars came in
- Gull, scissor and slide doors on a real body
- Tracks, digging and grabbing in a game

## Next

1. Hollow cabins for the sealed bodies, so you can look in from outside
2. Simple far versions of each car for busy streets
3. A saved garage
4. Traffic
5. The first working vehicle

# Contributing

Bug reports, new cars, driving styles and customising parts are all welcome.

## Before you start

For anything bigger than a fix, open an issue first. It saves you from building something that is already half done.

## Setup

1. Install [Rojo](https://rojo.space) and [Lune](https://lune-org.github.io/docs). The scripts expect Lune at `tools/bin/lune.exe`.
2. For Blender work: Blender 5.2, and change the path in `tools/bl.sh` if yours is somewhere else.
3. The Python tools in `tools/` talk to Studio through its MCP server. They are optional. Put the id of the open Studio in `tools/studio_id.txt` and your Roblox user id in `tools/creator_id.txt`.

## Rules of the code

- No car names in code. If a car needs something special, add a field that any car can use.
- One feature is one file in `src/client/systems` or `src/server/systems`. The loader calls `start`, `add`, `remove`, `enter`, `leave`, `update` on the client and `start`, `car`, `step` on the server. Do not use those names for anything else in a system.
- The server decides. A client may ask, and the server checks.
- Physics and `kit/Voice`, `kit/Rigs`, `kit/Build` stay free of Roblox instances, so the tests can run them without Studio.
- Anything that runs every frame has to stay cheap for a street full of parked cars. Build things when somebody can see them.

## Tests

```
tools/bin/lune.exe run tools/matrix.luau          every car in every style, about a minute
tools/bin/lune.exe run tools/matrix.luau Mirage   one car
tools/bin/lune.exe run tools/test/voice.luau      do any two cars sound alike
tools/bin/lune.exe run tools/test/rigs.luau       joints and tools
```

With Studio open and in Play: `python tools/enter.py 1 keep`, `python tools/test/features.py`, `python tools/drive_perf.py`.

Every line of the matrix has to end in `ok`. If you change driving on purpose, say so in the pull request and give the before and after numbers.

## Pull requests

Keep one change per pull request. Say what it does, how you tested it, and what you did not test. A picture helps for anything you can see.

Models need a source and a licence. No ripped game assets.

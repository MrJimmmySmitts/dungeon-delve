# Dungeon Delve

Take a party down a dungeon, floor by floor, on a pinball table. The bumpers are
monsters, the targets on the left are runes and the slingshots are spiked walls. Each
floor has a quest (slay so many monsters, light the runes, clear the lair, or show your
skill with a combo); do it and the stairs at the top of the table open, and a ball
dropped down them takes the party a floor deeper. Everything scores more the deeper you
are, and the floor carries over from ball to ball: how deep can you get? Shots made one
after another make named combos (Ambush, Smite, Warding, Charge, Descent). Floors gone
down raise your level, which helps without scoring more: a ball saver, easier quests,
and a fourth ball. Classic, the plain table it grew from, is a mode beside it.

Free, offline and private: no accounts, servers or tracking. For Windows, Linux and
Android. It's also a game in [Number Go Up](https://github.com/MrJimmmySmitts/number-go-up),
which imports it. The design: [docs/design.md](docs/design.md).

## Play

- **Desktop:** download the zip (Windows) or tar.gz (Linux) from the
  [releases](https://github.com/MrJimmmySmitts/dungeon-delve/releases), unpack it anywhere,
  and run `Dungeon Delve`. Or, with Python 3.11+,
  `python -m pip install -r requirements/app.txt -e .` then `python -m dungeondelve`
  (`--light` for the light theme).
- **Android:** install the APK from the releases (allow installing from your browser
  or files app when asked).

← and → (or Z and /) flip; hold ↓ or Enter to pull the plunger back, and let go to
launch; ↑ nudges the table, but not too often or it tilts. Space pauses; Esc quits. On
the phone, hold either half of the table to flip, and use Launch and Nudge under it.

Your progress is kept in `save.json`: `%APPDATA%\DungeonDelve` on Windows,
`~/.local/share/dungeondelve` on Linux, the app's own storage on Android.

## Work on it

The tasks are in `Taskfile.yml` ([taskfile.dev](https://taskfile.dev)): `task --list`.

| When | Task |
| --- | --- |
| Once | `task setup` (the game editable, the libraries at their tag, the tools) |
| Changing a library too | `task setup:kits` (alloworld-kits beside this repository, editable) |
| While working | `task fix`, `task test -- -k name`, `task preview` (a throwaway save), `task phone` (the phone's screen in a window) |
| Changing code that should change nothing in play | `task record` before, `task record:check` after: 125 scenes, and which play or look different (`tools/scenes.py`) |
| After changing the controls, or adding a quest or combo | `task design` (AlloEngine renews its parts of [docs/design.md](docs/design.md); the rest is written by hand, in the same nine sections) |
| Before every commit | `task check` |
| Builds | `task build:desktop`, `task build:android` (on Windows, an administrator's PowerShell) |

### Layout of the `dungeondelve` package

| Module | What's in it |
| --- | --- |
| `table` | The table and the ball on it: the geometry, the plunger, flippers, bumpers, slingshots and targets, nudging and tilting, and draining; a mode scores the hits (no toolkit, like everything but the apps) |
| `classic` | Classic: the old table's rules (the bank of targets and its multiplier) |
| `delve/` | Delve: `quests` (each floor's), `combos` (the named shots), `stairs` (the door, then the way down), `aid` (what a level gives) and `game` (the floors, scoring times the floor) |
| `delver`, `modes`, `progress` | Who delves (their level), Delve and Classic and `make()`, and experience from floors gone down, and levels |
| `palette` | The light and dark themes |
| `drawing/` | Drawn through sketchkit's `Sketch`: `table` (what both modes share), `classic`, `delve` (the monsters, runes, spiked walls, stairs and the quest), `game` (either) |
| `save`, `ledger` | The save file (checked as it's read), and noting a finished game in it |
| `words` | What's said: a finished game, the delver's level, the records |
| `spec`, `keeper` | The game as arcadeshell's screens show it, and the host they're given over the save |
| `embed` | All another app (Number Go Up) takes, in one place: the game without the standalone save, keeper or apps (`tests/test_embed.py` checks it loads no toolkit) |
| `app` | The game standing alone, as arcadeshell's `App`: its title, colours, save, level and records |
| `desktop/`, `phone/` | Opening that in arcadeshell's window (Qt) and phone screen (Flet) |

The libraries are from [alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits),
asked for by version range in `pyproject.toml` (any release in it will do, so an app
takes a kits fix without waiting for this game) and pinned by tag in
`requirements/libs.txt`, the one tested here (v0.63.0): `arcadekit` (the game
core), `sketchkit` (drawing), `arcadeshell` (the game's screens on the desktop and
the phone, and the records popped up after a game that wins or places; it brings
`menukit`, `settingskit` and `hudkit`, pinned beside it), `savekit` (the
save: where it's kept, written whole, checked when read) and `recordkit` (the records: a
top 10 of scores in each mode).

### Releases

Bump the version in `pyproject.toml` and `mobile/pyproject.toml` (a test checks they
agree), commit, then push a tag such as `v0.2.0`: the Release workflow builds the
downloads and makes a draft release to check and publish. The APK is signed with the
upload key in the repository's Actions secrets (`ANDROID_UPLOAD_KEYSTORE_BASE64`,
`ANDROID_UPLOAD_KEY_ALIAS`, `ANDROID_UPLOAD_KEYSTORE_PASSWORD`,
`ANDROID_UPLOAD_KEY_PASSWORD`); without them it's debug-signed. A phone installs that,
but each build is signed with a different key, so it can't update one already there.

## Licence

Proprietary: © 2026 AlloWorld, all rights reserved. See [LICENSE](LICENSE) for the end-user licence.

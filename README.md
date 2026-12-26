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
| After changing the controls, or what the game is made of | `task design` (AlloEngine renews its parts of [docs/design.md](docs/design.md); the rest is written by hand, in the same nine sections) |
| Before every commit | `task check` |
| Builds | `task build:desktop`, `task build:android` (on Windows, an administrator's PowerShell) |

### Layout of the `dungeondelve` package

Everything but `desktop/` and `phone/` is toolkit-free (`tests/test_layout.py` checks).

| Module | What's in it |
| --- | --- |
| `table` | The table Classic and most of Delve's floors are played on, described as a ballkit `Table`: its walls, plunger, flippers, bumpers, slingshots, targets and gate |
| `classic` | Classic: a ballkit `PinballGame` with the old table's points and multiplier |
| `delve/` | Delve: `game` (a `PinballGame` where the bumpers are monsters, and the stairs go down), `places` (the tables it's played on: the hall, and the crypt every third floor), `quests` (what a floor may ask) and `combos` (the named shots), each described with arcadekit's goals and combos, and `aid` (what a level gives) |
| `delver`, `modes` | Who delves (their level), and the two modes and `make()` one |
| `drawing/` | How each mode differs from ballkit's `TableLook`: the monsters, runes, spiked walls and stairs, and the words on the table |
| `palette` | The light and dark themes |
| `progress` | What's kept between games: experience from floors, levels, records and the deepest floor, in alloengine's save |
| `spec`, `app`, `embed` | The game as arcadeshell shows it, standing alone, and all another app (Number Go Up) takes |
| `desktop/`, `phone/` | Opening it in arcadeshell's window (Qt) and phone screen (Flet) |

The game is made of AlloEngine's parts, from
[alloworld-kits](https://github.com/MrJimmmySmitts/alloworld-kits): `ballkit` plays the table and
shows it, `arcadekit` has the quests and combos, `hudkit` the words on the table, and `alloengine`
keeps the save and stands the app alone. They're pinned by tag in `requirements/libs.txt`, by range
in `pyproject.toml`.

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

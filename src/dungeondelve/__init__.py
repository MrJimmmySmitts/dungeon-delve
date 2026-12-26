"""Dungeon Delve: take a party down a dungeon, floor by floor, on a pinball table.

It's built from AlloEngine's parts, and says only what's its own, with no toolkit:
:mod:`dungeondelve.table` (the table, described), :mod:`dungeondelve.classic` (the old table's
rules), :mod:`dungeondelve.delve` (the dungeon), :mod:`dungeondelve.modes` (making either),
:mod:`dungeondelve.delver` (who plays) and :mod:`dungeondelve.drawing`.
:mod:`dungeondelve.progress` is what's kept between games, :mod:`dungeondelve.spec` the game as the
screens show it, and :mod:`dungeondelve.embed` all another app takes. :mod:`dungeondelve.app` is
the game standing alone, opened by :mod:`dungeondelve.desktop` (Qt) and :mod:`dungeondelve.phone`
(Flet).
"""

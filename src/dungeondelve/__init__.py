"""Dungeon Delve: take a party down a dungeon, floor by floor, on a pinball table.

The rules and drawing have no toolkit: :mod:`dungeondelve.table` (the table and
the ball on it), :mod:`dungeondelve.classic` (the old table's rules),
:mod:`dungeondelve.delve` (the floors, their quests, the combos and the stairs),
:mod:`dungeondelve.modes` (making either) and :mod:`dungeondelve.drawing`. The
delver (:mod:`dungeondelve.delver`) and their progress
(:mod:`dungeondelve.progress`) are kept in a save (:mod:`dungeondelve.save`,
:mod:`dungeondelve.ledger`); :mod:`dungeondelve.keeper` is the host arcadeshell's
screens are given, and :mod:`dungeondelve.spec` the game as they show it;
:mod:`dungeondelve.embed` is all another app takes. The apps:
:mod:`dungeondelve.desktop` (Qt) and :mod:`dungeondelve.phone` (Flet).
"""

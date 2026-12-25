"""Names vulture thinks unused, each checked by hand: what calls them, it can't see.

arcadekit calls a game's ``pressed`` and ``released``; arcadeshell's screens call the
keeper's host methods. Rewrite with
``python -m vulture src --min-confidence 60 --make-whitelist``, only after checking.
"""

_.pressed  # unused method (src\dungeondelve\table.py)
_.released  # unused method (src\dungeondelve\table.py)
_.player  # unused method (src\dungeondelve\keeper.py)
_.remember_variant  # unused method (src\dungeondelve\keeper.py)
_.finished  # unused method (src\dungeondelve\keeper.py)
_.prize_earned  # unused method (src\dungeondelve\keeper.py)

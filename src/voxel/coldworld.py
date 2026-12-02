"""ColdWorld: a World with the outside (T8, wave 13b lane C1).

`class ColdWorld(OutsideMixin, World)`. The mixin goes in FRONT, so its seams
(`_floor`, `_top_sink`, `_unsettled`, `_heat_busy`, `_env_radiation`, `_T_in`,
`_rest_cell`, `_tick_start`, `_law_rise`) win. With no climate on it, it
behaves as World does, bit for bit (tests/test_cold_on.py says so on golden
scenes). `set_climate(...)` is the capability gate: no climate, no cold.

BATCH 3c (the default-on flip of cold): OutsideMixin is now in World's bases, so ColdWorld IS
World and this file is the one-line alias the C1 report promised. The quiet scan of a world with a
climate costs LESS than the plain world's own scans (measured -1.2 ms at 1.6 M, ceiling +0.3).
"""
from .sim import World

ColdWorld = World                     # OutsideMixin is in World's bases (batch 3c): the alias stays for the old imports

"""Offline measurement over stored history. No live component imports this.

Separate from ``episodes`` on purpose. That package is the live detection
layer, and ``tests/episodes/test_episode_runner.py`` guards it by AST against
importing ``signals``, ``ai`` or any delivery path, so the layer cannot grow an
emission route. A scorer that reads Postgres history and compares an episode
against the shipped target ladder needs exactly that import, and it is not part
of the live layer, so it belongs on this side of the boundary rather than
inside a weakened one.
"""

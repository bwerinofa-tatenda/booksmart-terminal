"""Single-thread speed probe: how long a fixed pure-Python loop takes in this container.

Usage: python -B - < calib.py   (run inside a product container; read-only, in memory)
wall_ms against the idle baseline is the slowdown the thread sees.
cpu_ms below wall_ms means the guest scheduler held the process back.
wall_ms inflated with cpu_ms about equal to it means a stall the guest cannot see.
"""
import time

for _ in range(3):
    t, c = time.perf_counter(), time.process_time()
    x = 0
    for i in range(5_000_000):
        x += i
    w, u = time.perf_counter() - t, time.process_time() - c
    print("calib wall_ms %.0f cpu_ms %.0f" % (w * 1e3, u * 1e3))

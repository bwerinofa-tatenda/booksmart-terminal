"""Read-only /proc probe: threads, per-thread CPU, run-queue wait, context switches.

Usage: python -B - [seconds] < procprobe.py   (run inside a product container)
With seconds > 0 it samples twice and prints the difference.
"""
import os
import sys
import time

HZ = os.sysconf("SC_CLK_TCK")
WAIT = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0


def find():
    me = os.getpid()
    for d in os.listdir("/proc"):
        if not d.isdigit() or int(d) == me:
            continue
        try:
            cmd = open("/proc/%s/cmdline" % d, "rb").read().replace(b"\0", b" ").decode()
        except Exception:
            continue
        if "booksmart" in cmd and "python" in cmd and " - " not in cmd:
            return int(d), cmd[:60]
    return None, ""


def snap(pid):
    out = {"threads": {}}
    for tid in os.listdir("/proc/%d/task" % pid):
        try:
            raw = open("/proc/%d/task/%s/stat" % (pid, tid)).read()
            comm = raw[raw.index("(") + 1: raw.rindex(")")]
            f = raw[raw.rindex(")") + 2:].split()
            sched = open("/proc/%d/task/%s/schedstat" % (pid, tid)).read().split()
            out["threads"][tid] = (comm, (int(f[11]) + int(f[12])) / HZ, int(sched[0]) / 1e9, int(sched[1]) / 1e9)
        except Exception:
            continue
    for line in open("/proc/%d/status" % pid):
        if line.startswith(("Threads", "voluntary_ctxt", "nonvoluntary_ctxt", "VmRSS")):
            k, v = line.split(":", 1)
            out[k] = v.strip()
    out["t"] = time.time()
    return out


pid, cmd = find()
print("pid", pid, "|", cmd, "| HZ", HZ, "| python", sys.version.split()[0])
a = snap(pid)
print({k: v for k, v in a.items() if k != "threads"})
print("tid comm cpu_s(stat) oncpu_s(schedstat) runqueue_wait_s")
for tid, v in sorted(a["threads"].items(), key=lambda kv: -kv[1][1]):
    print(" ", tid, v[0], "%.2f %.2f %.2f" % v[1:])
if WAIT > 0:
    time.sleep(WAIT)
    b = snap(pid)
    dt = b["t"] - a["t"]
    print("-- delta over %.1f s --" % dt)
    for tid, v in sorted(b["threads"].items(), key=lambda kv: -kv[1][2]):
        o = a["threads"].get(tid, (v[0], 0.0, 0.0, 0.0))
        print(" ", tid, v[0], "on-cpu %.1f%% | run-queue wait %.1f%%" % (
            (v[2] - o[2]) / dt * 100, (v[3] - o[3]) / dt * 100))

"""Check that the installed consumer loop reaches NatsFeed.stream_batched. Read-only.

The process_feed call site has no test (the plan's OPEN), so this reads the installed
main.py as a syntax tree. Run it in a product container after a deploy:

    cmd /c "docker exec -i <container> python -B - < tasks\\queue-overflow-fix-2026-10-04\\callsite_check.py"

It prints one line per check and exits 1 if any fails.
"""

import ast
import inspect
import pathlib
import sys

import booksmart
from booksmart.feeds import idle_ticks
from booksmart.feeds.nats_feed import NatsFeed

main_path = pathlib.Path(booksmart.__file__).parent / "main.py"
tree = ast.parse(main_path.read_text(encoding="utf-8"))
nodes = list(ast.walk(tree))

imports = [
    node
    for node in nodes
    if isinstance(node, ast.ImportFrom)
    and node.module == "feeds.idle_ticks"
    and node.level == 1
    and any(alias.name == "stream_with_idle_ticks" for alias in node.names)
]
loops = [
    node
    for node in nodes
    if isinstance(node, ast.AsyncFor)
    and isinstance(node.iter, ast.Call)
    and isinstance(node.iter.func, ast.Name)
    and node.iter.func.id == "stream_with_idle_ticks"
]
loop_args = [
    [arg.id if isinstance(arg, ast.Name) else type(arg).__name__ for arg in loop.iter.args]
    for loop in loops
]
local_definitions = [
    node
    for node in nodes
    if isinstance(node, ast.AsyncFunctionDef) and node.name == "stream_with_idle_ticks"
]
batched = getattr(NatsFeed, "stream_batched", None)
parameters = list(inspect.signature(idle_ticks.stream_with_idle_ticks).parameters)

checks = [
    ("main.py imports stream_with_idle_ticks from .feeds.idle_ticks", len(imports) == 1, len(imports)),
    ("main.py has one async for over stream_with_idle_ticks(feed)", loop_args == [["feed"]], loop_args),
    ("main.py defines no stream_with_idle_ticks of its own", not local_definitions, len(local_definitions)),
    (
        "NatsFeed.stream_batched is an async generator",
        batched is not None and inspect.isasyncgenfunction(batched),
        batched,
    ),
    (
        "stream_with_idle_ticks takes (feed, idle_seconds)",
        parameters == ["feed", "idle_seconds"],
        parameters,
    ),
    (
        "stream_with_idle_ticks dispatches on stream_batched",
        "stream_batched" in inspect.getsource(idle_ticks.stream_with_idle_ticks),
        "source read",
    ),
]

print(f"python {sys.version_info.major}.{sys.version_info.minor}, main.py at {main_path}")
for name, passed, seen in checks:
    print(f"{'PASS' if passed else 'FAIL'}  {name}  (saw {seen})")
failed = sum(1 for _, passed, _ in checks if not passed)
print(f"{len(checks) - failed} of {len(checks)} passed")
sys.exit(1 if failed else 0)

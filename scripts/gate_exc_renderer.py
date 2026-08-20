"""Post-deploy gate for D301: is the exception renderer in the live log chains?

Run it against a container's stdin, because scripts/ is not copied into the
image:

    Get-Content scripts/gate_exc_renderer.py -Raw | docker exec -i <c> python -

Two things this deliberately does NOT do, both of which were tried first and
both of which give a wrong answer:

Counting ``format_exc_info`` in the module source is not a gate. The comment
above the processor names it too, so the count is 3 rather than the 2 code
sites, and a gate whose expected value was never run cannot fail correctly.

Matching the processor by name does not work either. In this structlog version
``format_exc_info`` is an ``ExceptionRenderer`` instance, not a function, so it
has no ``__name__`` and reports as its class. A name match returns False on a
chain that is perfectly correct.

So this asks each live handler's processor chain whether it contains
``structlog.processors.format_exc_info`` by identity. Exit status is 0 on pass
and 1 on fail, so it also works unattended.
"""

import logging
import sys

import structlog

import booksmart.core.logging as booksmart_logging


def main() -> int:
    booksmart_logging.setup_logging(
        level="INFO", fmt="json", log_dir="/tmp/gate_exc_renderer"
    )

    target = structlog.processors.format_exc_info
    handlers = logging.getLogger().handlers
    ok = bool(handlers)

    for handler in handlers:
        formatter = getattr(handler, "formatter", None)
        processors = list(getattr(formatter, "processors", []))
        present = any(processor is target for processor in processors)
        ok = ok and present
        names = [
            getattr(processor, "__name__", type(processor).__name__)
            for processor in processors
        ]
        print(type(handler).__name__, present, names)

    print("GATE", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

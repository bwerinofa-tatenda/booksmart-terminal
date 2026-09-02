"""Shared test doubles for types this repository does not own.

A double for our own interface belongs in the test that needs it: change the
interface and the call site breaks loudly. A double for someone else's type
drifts silently until their next release, so those live here with a contract
test beside them. See tests/fakes/test_contracts.py.

Imported as `fakes.<module>`, not `tests.fakes.<module>`: pytest puts tests/
first on sys.path, and `tests` itself resolves to a dependency's own test
package in site-packages. test_contracts.py pins that.
"""

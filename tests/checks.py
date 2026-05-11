"""Shared expectation helpers for tests.

The project forbids plain `assert` statements in test modules, so these
helpers provide explicit, typed checks that raise AssertionError.
"""


def ensure(condition: object, message: str = "Expectation failed") -> None:
    if not condition:
        raise AssertionError(message)

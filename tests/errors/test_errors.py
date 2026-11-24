"""Tests for the exception types in quasar_typing.errors."""

import pytest

from quasar_typing.errors import (
    MissingModelError,
    OutsideBoundsError,
    PropertyError,
    RegressionError,
    SmoothingError,
)

ERRORS = [
    RegressionError,
    OutsideBoundsError,
    SmoothingError,
    PropertyError,
    MissingModelError,
]


@pytest.mark.parametrize("error", ERRORS)
def test_subclasses_exception(error):
    """Every error derives from Exception so it can be caught broadly."""
    assert issubclass(error, Exception)


@pytest.mark.parametrize("error", ERRORS)
def test_raisable_and_catchable_by_own_type(error):
    """Each error can be raised and caught as itself."""
    with pytest.raises(error):
        raise error("boom")


@pytest.mark.parametrize("error", ERRORS)
def test_message_is_preserved(error):
    """The message passed to the constructor survives."""
    with pytest.raises(error, match="specific message"):
        raise error("specific message")


@pytest.mark.parametrize("error", ERRORS)
def test_distinct_from_the_others(error):
    """
    Errors are siblings, not ancestors of one another.

    Catching one must not swallow a different one.
    """
    others = [e for e in ERRORS if e is not error]
    for other in others:
        assert not issubclass(error, other)

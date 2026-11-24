"""The deprecated StringSelection.__call__ shim."""

import pytest

from quasar_typing.string_selections import DataTypes


def test_call_raises_deprecation_warning():
    """
    Calling a selection raises instead of answering.

    __call__ was replaced by the `in` operator; it raises
    DeprecationWarning as an error rather than warning, so callers are
    forced to migrate.
    """
    selection = DataTypes({"all"})
    with pytest.raises(DeprecationWarning, match="deprecated"):
        selection("em")


def test_membership_is_the_supported_form():
    """
    The `in` operator is what replaced __call__.

    Constructing with {"all"} expands to the concrete member set, so
    every valid member tests positive and a non-member tests negative.
    """
    selection = DataTypes({"all"})
    assert "em" in selection
    assert "not_a_data_type" not in selection

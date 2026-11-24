"""Coercion failure paths for the scipy.stats types."""

import numpy as np
import pytest
from pydantic import TypeAdapter, ValidationError
from scipy.stats import rv_histogram

from quasar_typing.scipy import RVHistogram


@pytest.fixture
def adapter():
    """TypeAdapter for RVHistogram."""
    return TypeAdapter(RVHistogram)


def test_accepts_rv_histogram_instance(adapter):
    """An existing rv_histogram passes through unchanged."""
    value = rv_histogram((np.array([1, 2, 1]), np.array([0, 1, 2, 3])))
    assert adapter.validate_python(value) is value


def test_coerces_histogram_tuple(adapter):
    """A (counts, bin_edges) tuple is coerced via rv_histogram()."""
    out = adapter.validate_python(
        (np.array([1, 2, 1]), np.array([0, 1, 2, 3]))
    )
    assert isinstance(out, rv_histogram)


@pytest.mark.parametrize(
    "value", [42, "text", None, {"a": 1}, np.array([1.0])]
)
def test_rejects_uncoercible_values(adapter, value):
    """
    Values rv_histogram cannot consume are validation errors.

    This exercises the coercion failure branch, which must surface as a
    ValidationError rather than letting scipy's own exception escape.
    """
    with pytest.raises(ValidationError):
        adapter.validate_python(value)

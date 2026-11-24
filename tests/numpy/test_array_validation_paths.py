"""
Tests for the error and fallback paths of quasar_typing.numpy.array.

test_array_.py covers the common accept/reject cases. This file targets
the branches that the public types rarely reach: the Astropy-quantity
guard, the asarray failure, the abstract-subdtype mismatch, and the
dtype() fallback used when _subdtype_of is not a numpy attribute.
"""

import numpy as np
import pytest
from pydantic import TypeAdapter, ValidationError

from quasar_typing.numpy import (
    Array,
    BooleanArray,
    FloatingArray,
    IntegerArray,
    StrArray,
)


class TestQuantityGuard:
    """Values carrying a `unit` attribute are refused outright."""

    def test_rejects_object_with_unit_attribute(self):
        """A duck-typed quantity is rejected before coercion."""
        fake = type("FakeQuantity", (), {"unit": "km"})()
        with pytest.raises(ValidationError, match="Astropy quantity"):
            TypeAdapter(FloatingArray).validate_python(fake)

    def test_rejects_real_astropy_quantity(self):
        """A genuine astropy Quantity is rejected."""
        astropy_units = pytest.importorskip("astropy.units")
        value = np.array([1.0, 2.0]) * astropy_units.km
        with pytest.raises(ValidationError, match="Astropy quantity"):
            TypeAdapter(FloatingArray).validate_python(value)

    def test_guard_fires_before_shape_and_dtype_checks(self):
        """
        The quantity guard precedes every other check.

        A quantity whose data would otherwise be valid is still refused.
        """
        astropy_units = pytest.importorskip("astropy.units")
        value = np.array([1.0, 2.0]) * astropy_units.dimensionless_unscaled
        with pytest.raises(ValidationError, match="Astropy quantity"):
            TypeAdapter(FloatingArray).validate_python(value)


class TestUncoercibleInput:
    """Values numpy cannot turn into an array at all."""

    def test_rejects_ragged_nested_sequence(self):
        """A ragged sequence cannot become an array."""
        with pytest.raises(ValidationError):
            TypeAdapter(FloatingArray).validate_python([[1.0, 2.0], [3.0]])


class TestAbstractSubdtypeMismatch:
    """The _subdtype_of check, isolated from the _dtype check."""

    def test_floating_array_rejects_integers(self):
        """
        FloatingArray sets no _dtype, so only the subdtype check applies.

        Integer input therefore reaches the issubdtype comparison and
        fails there rather than being cast.
        """
        with pytest.raises(ValidationError, match="subdtype"):
            TypeAdapter(FloatingArray).validate_python([1, 2])

    def test_integer_array_rejects_floats(self):
        """IntegerArray rejects floating input on the same path."""
        with pytest.raises(ValidationError, match="subdtype"):
            TypeAdapter(IntegerArray).validate_python([1.5, 2.5])

    def test_boolean_array_rejects_integers(self):
        """BooleanArray rejects integer input."""
        with pytest.raises(ValidationError, match="subdtype"):
            TypeAdapter(BooleanArray).validate_python([1, 0])

    def test_str_array_rejects_numbers(self):
        """StrArray rejects numeric input."""
        with pytest.raises(ValidationError, match="subdtype"):
            TypeAdapter(StrArray).validate_python([1, 2])

    @pytest.mark.parametrize(
        ("cls", "value"),
        [
            (FloatingArray, [1.0, 2.0]),
            (IntegerArray, [1, 2]),
            (BooleanArray, [True, False]),
            (StrArray, ["a", "b"]),
        ],
    )
    def test_accepts_matching_subdtype(self, cls, value):
        """Each family accepts data of its own kind."""
        assert TypeAdapter(cls).validate_python(value) is not None


class TestSubdtypeResolutionFallback:
    """
    _subdtype_of resolution falls back to numpy.dtype().

    The shipped families all name real numpy attributes ("floating",
    "integer", "bool_", "str_"), so this fallback is only reachable from
    a custom subclass that names a dtype code instead. It exists so that
    either spelling works.
    """

    def test_dtype_code_subdtype_is_resolved(self):
        """A dtype code such as "?" resolves via numpy.dtype()."""

        class CodeSubdtypeArray(Array):
            _subdtype_of = "?"
            _shape = tuple[int]

        adapter = TypeAdapter(CodeSubdtypeArray)
        assert adapter.validate_python([True, False]) is not None
        with pytest.raises(ValidationError):
            adapter.validate_python([1.0, 2.0])

    def test_unknown_subdtype_name_is_an_error(self):
        """
        A name that is neither an attribute nor a dtype fails.

        numpy.dtype() raises TypeError here, and the array validator
        does not wrap it, so it reaches the caller unchanged rather than
        as a ValidationError.
        """

        class BogusSubdtypeArray(Array):
            _subdtype_of = "not_a_real_dtype"
            _shape = tuple[int]

        with pytest.raises(TypeError, match="not understood"):
            TypeAdapter(BogusSubdtypeArray).validate_python([1.0])


class TestBareArray:
    """Array itself constrains nothing but shape."""

    @pytest.mark.parametrize(
        "value",
        [[1, 2], [1.0, 2.0], [[1, 2]], [True], ["a"], [[[1.0]]]],
    )
    def test_accepts_any_dtype_and_rank(self, value):
        """No _dtype and no _subdtype_of means anything array-like passes."""
        assert TypeAdapter(Array).validate_python(value) is not None

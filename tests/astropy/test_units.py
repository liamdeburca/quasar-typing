"""Tests for the astropy unit types in quasar_typing.astropy.units."""

import astropy.units as u
import pytest
from pydantic import TypeAdapter, ValidationError

from quasar_typing.astropy import CompositeUnitType, QuantityType, UnitType


class TestUnitType:
    """UnitType coerces its input through astropy's Unit()."""

    @pytest.mark.parametrize("value", ["km", "m", "Angstrom", "erg / s"])
    def test_coerces_string(self, value):
        """A unit string is converted to a Unit."""
        result = TypeAdapter(UnitType).validate_python(value)
        assert result == u.Unit(value)

    def test_accepts_unit_instance(self):
        """An existing Unit passes through equal to itself."""
        result = TypeAdapter(UnitType).validate_python(u.km)
        assert result == u.km

    @pytest.mark.parametrize("value", ["not_a_unit!!", object()])
    def test_rejects_uncoercible(self, value):
        """A value astropy cannot parse is a validation error."""
        with pytest.raises(ValidationError):
            TypeAdapter(UnitType).validate_python(value)


class TestCompositeUnitType:
    """CompositeUnitType accepts composite units."""

    def test_accepts_composite_unit(self):
        """A composite unit passes through unchanged."""
        value = u.km / u.s
        result = TypeAdapter(CompositeUnitType).validate_python(value)
        assert result is value

    def test_accepts_unit_parsed_composite(self):
        """u.Unit() of a composite string yields an acceptable value."""
        value = u.Unit("km / s")
        assert isinstance(value, u.CompositeUnit)
        result = TypeAdapter(CompositeUnitType).validate_python(value)
        assert result is value

    @pytest.mark.parametrize("value", ["km / s", object(), 5, u.km])
    def test_rejects_anything_not_already_composite(self, value):
        """
        Only existing CompositeUnit instances are accepted.

        CompositeUnit's signature is (scale, bases, powers), so it cannot
        parse a string: the coercion branch can never succeed and the
        isinstance short-circuit does all the work. Callers must convert
        with u.Unit() first. Note u.km is an IrreducibleUnit, not a
        CompositeUnit, so it is rejected too.
        """
        with pytest.raises(ValidationError):
            TypeAdapter(CompositeUnitType).validate_python(value)


class TestQuantityType:
    """QuantityType is a strict isinstance check on Quantity."""

    @pytest.mark.parametrize(
        "value",
        [5 * u.km, 1.5 * u.erg / u.s, [1, 2] * u.Angstrom],
    )
    def test_accepts_quantity(self, value):
        """Quantities pass validation."""
        result = TypeAdapter(QuantityType).validate_python(value)
        assert result is value

    @pytest.mark.parametrize("value", [5, 5.0, "5 km", None, u.km])
    def test_rejects_non_quantity(self, value):
        """Bare numbers, strings and units are not Quantities."""
        with pytest.raises(ValidationError):
            TypeAdapter(QuantityType).validate_python(value)

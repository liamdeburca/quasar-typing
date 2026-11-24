"""Tests for SkyCoordType in quasar_typing.astropy.coordinates."""

import astropy.units as u
import pytest
from astropy.coordinates import SkyCoord
from pydantic import TypeAdapter, ValidationError

from quasar_typing.astropy import SkyCoordType


@pytest.fixture
def adapter():
    """TypeAdapter for SkyCoordType."""
    return TypeAdapter(SkyCoordType)


class TestSkyCoordTypePassthrough:
    """An existing SkyCoord is accepted as-is."""

    def test_accepts_skycoord(self, adapter, sky_coord):
        """A SkyCoord instance passes through."""
        assert adapter.validate_python(sky_coord) is sky_coord


class TestSkyCoordTypeFromTuple:
    """Tuples are splatted into SkyCoord(*value)."""

    def test_coerces_quantity_pair(self, adapter):
        """A (ra, dec) tuple of Quantities is converted."""
        result = adapter.validate_python((10.0 * u.deg, 20.0 * u.deg))
        assert isinstance(result, SkyCoord)
        assert result.ra.to_value(u.deg) == pytest.approx(10.0)
        assert result.dec.to_value(u.deg) == pytest.approx(20.0)

    def test_coerces_string_pair(self, adapter):
        """A sexagesimal string pair is converted."""
        result = adapter.validate_python(("0h42m30s", "+41d12m00s"))
        assert isinstance(result, SkyCoord)

    def test_rejects_malformed_tuple(self, adapter):
        """A tuple SkyCoord cannot consume is a validation error."""
        with pytest.raises(ValidationError):
            adapter.validate_python((object(), object()))


class TestSkyCoordTypeFromDict:
    """Dicts are splatted into SkyCoord(**value)."""

    def test_coerces_ra_dec_dict(self, adapter):
        """An {ra, dec} mapping is converted."""
        result = adapter.validate_python(
            {"ra": 10.0 * u.deg, "dec": 20.0 * u.deg}
        )
        assert isinstance(result, SkyCoord)
        assert result.ra.to_value(u.deg) == pytest.approx(10.0)

    def test_coerces_dict_with_frame(self, adapter):
        """Extra keyword arguments such as frame are honoured."""
        result = adapter.validate_python(
            {"ra": 1.0 * u.deg, "dec": 2.0 * u.deg, "frame": "icrs"}
        )
        assert result.frame.name == "icrs"

    def test_rejects_malformed_dict(self, adapter):
        """Unknown keywords are a validation error."""
        with pytest.raises(ValidationError):
            adapter.validate_python({"nonsense": 1})


class TestSkyCoordTypeRejections:
    """Everything else falls through to the isinstance check."""

    @pytest.mark.parametrize("value", [42, "not a coord", None, 1.5])
    def test_rejects_other_values(self, adapter, value):
        """Scalars and plain strings are not coordinates."""
        with pytest.raises(ValidationError):
            adapter.validate_python(value)

"""Tests for numbers module type aliases.

Tests cover:
- RightAscension: float [0, 360) in degrees
- Declination: float [-90, 90] in degrees
- Redshift: finite float [0, ∞)
- Distance: finite float [0, ∞)
- Probability: float [0, 1]
- LogProbability: finite float (-∞, 0]
- Uncertainty: finite float [0, ∞)
"""
import pytest
from pydantic import BaseModel, TypeAdapter, ValidationError

from quasar_typing.numbers import (
    Declination,
    Distance,
    LogProbability,
    PolynomialOrder,
    Probability,
    Redshift,
    RightAscension,
    Uncertainty,
    WindowSize,
)


class TestRightAscension:
    """Test RightAscension validation - float in [0, 360)."""

    def test_ra_accepts_zero(self):
        """RightAscension accepts 0 (inclusive lower bound)."""
        class Model(BaseModel):
            ra: RightAscension

        model = Model(ra=0.0)
        assert model.ra == 0.0

    def test_ra_accepts_positive_values(self):
        """RightAscension accepts various positive values."""
        class Model(BaseModel):
            ra: RightAscension

        for value in [45.0, 90.0, 180.0, 270.0, 359.9, 359.999]:
            model = Model(ra=value)
            assert model.ra == value

    def test_ra_rejects_360(self):
        """RightAscension rejects 360 (exclusive upper bound)."""
        class Model(BaseModel):
            ra: RightAscension

        with pytest.raises(ValidationError) as exc_info:
            Model(ra=360.0)
        assert "less than 360" in str(exc_info.value)

    def test_ra_rejects_greater_than_360(self):
        """RightAscension rejects values > 360."""
        class Model(BaseModel):
            ra: RightAscension

        for value in [360.1, 361.0, 720.0, 1000.0]:
            with pytest.raises(ValidationError):
                Model(ra=value)

    def test_ra_rejects_negative(self):
        """RightAscension rejects negative values."""
        class Model(BaseModel):
            ra: RightAscension

        for value in [-0.1, -45.0, -180.0, -359.0]:
            with pytest.raises(ValidationError) as exc_info:
                Model(ra=value)
            assert "greater than or equal to 0" in str(exc_info.value)

    def test_ra_accepts_int_input(self):
        """RightAscension coerces int to float."""
        class Model(BaseModel):
            ra: RightAscension

        model = Model(ra=90)
        assert model.ra == 90.0
        assert isinstance(model.ra, float)

    def test_ra_accepts_string_input(self):
        """RightAscension coerces numeric string to float."""
        class Model(BaseModel):
            ra: RightAscension

        model = Model(ra="180.5")
        assert model.ra == 180.5

    def test_ra_rejects_non_numeric_string(self):
        """RightAscension rejects non-numeric string."""
        class Model(BaseModel):
            ra: RightAscension

        with pytest.raises(ValidationError):
            Model(ra="not_a_number")

    def test_ra_rejects_none(self):
        """RightAscension rejects None."""
        class Model(BaseModel):
            ra: RightAscension

        with pytest.raises(ValidationError):
            Model(ra=None)

    def test_ra_boundary_near_360(self):
        """RightAscension accepts values arbitrarily close to 360."""
        class Model(BaseModel):
            ra: RightAscension

        for value in [359.9, 359.99, 359.999, 359.9999]:
            model = Model(ra=value)
            assert model.ra == value

    def test_ra_celestial_coordinates(self):
        """RightAscension accepts standard celestial coordinates."""
        class Model(BaseModel):
            ra: RightAscension

        # Standard hour angles in degrees (0-23 hours -> 0-345 degrees)
        standard_ra_values = [
            0.0,     # 0h
            15.0,    # 1h
            90.0,    # 6h
            180.0,   # 12h
            270.0,   # 18h
            337.5,   # 22.5h
        ]
        
        for value in standard_ra_values:
            model = Model(ra=value)
            assert model.ra == value

    def test_ra_in_model_with_other_fields(self):
        """RightAscension works with other fields in model."""
        class Coordinates(BaseModel):
            name: str
            ra: RightAscension
            dec: float

        coord = Coordinates(name="star1", ra=45.5, dec=30.0)
        assert coord.name == "star1"
        assert coord.ra == 45.5

    def test_ra_type_adapter(self):
        """RightAscension validates via TypeAdapter."""
        ta = TypeAdapter(RightAscension)
        
        # Valid
        result = ta.validate_python(123.45)
        assert result == 123.45
        
        # Invalid
        with pytest.raises(ValidationError):
            ta.validate_python(-1.0)


class TestDeclination:
    """Test Declination validation - float in [-90, 90]."""

    def test_dec_accepts_negative_ninety(self):
        """Declination accepts -90 (inclusive lower bound)."""
        class Model(BaseModel):
            dec: Declination

        model = Model(dec=-90.0)
        assert model.dec == -90.0

    def test_dec_accepts_positive_ninety(self):
        """Declination accepts +90 (inclusive upper bound)."""
        class Model(BaseModel):
            dec: Declination

        model = Model(dec=90.0)
        assert model.dec == 90.0

    def test_dec_accepts_zero(self):
        """Declination accepts 0 (celestial equator)."""
        class Model(BaseModel):
            dec: Declination

        model = Model(dec=0.0)
        assert model.dec == 0.0

    def test_dec_accepts_various_values(self):
        """Declination accepts values throughout valid range."""
        class Model(BaseModel):
            dec: Declination

        for value in [-45.0, -30.0, 15.0, 45.0, 60.0, 89.9]:
            model = Model(dec=value)
            assert model.dec == value

    def test_dec_rejects_less_than_minus_90(self):
        """Declination rejects values < -90."""
        class Model(BaseModel):
            dec: Declination

        for value in [-90.1, -91.0, -180.0]:
            with pytest.raises(ValidationError) as exc_info:
                Model(dec=value)
            assert "greater than or equal to -90" in str(exc_info.value)

    def test_dec_rejects_greater_than_90(self):
        """Declination rejects values > 90."""
        class Model(BaseModel):
            dec: Declination

        for value in [90.1, 91.0, 180.0]:
            with pytest.raises(ValidationError) as exc_info:
                Model(dec=value)
            assert "less than or equal to 90" in str(exc_info.value)

    def test_dec_accepts_int_input(self):
        """Declination coerces int to float."""
        class Model(BaseModel):
            dec: Declination

        model = Model(dec=45)
        assert model.dec == 45.0
        assert isinstance(model.dec, float)

    def test_dec_accepts_string_input(self):
        """Declination coerces numeric string to float."""
        class Model(BaseModel):
            dec: Declination

        model = Model(dec="-30.5")
        assert model.dec == -30.5

    def test_dec_rejects_non_numeric_string(self):
        """Declination rejects non-numeric string."""
        class Model(BaseModel):
            dec: Declination

        with pytest.raises(ValidationError):
            Model(dec="not_a_number")

    def test_dec_rejects_none(self):
        """Declination rejects None."""
        class Model(BaseModel):
            dec: Declination

        with pytest.raises(ValidationError):
            Model(dec=None)

    def test_dec_celestial_zones(self):
        """Declination accepts standard celestial zones."""
        class Model(BaseModel):
            dec: Declination

        # North and south poles and equator
        test_values = [-90.0, -60.0, -30.0, 0.0, 30.0, 60.0, 90.0]
        
        for value in test_values:
            model = Model(dec=value)
            assert model.dec == value

    def test_dec_near_limits(self):
        """Declination accepts values arbitrarily close to limits."""
        class Model(BaseModel):
            dec: Declination

        for value in [-89.9, -89.99, 89.9, 89.99]:
            model = Model(dec=value)
            assert model.dec == value

    def test_dec_in_model_with_other_fields(self):
        """Declination works with other fields in model."""
        class Coordinates(BaseModel):
            name: str
            ra: float
            dec: Declination

        coord = Coordinates(name="star1", ra=45.0, dec=-30.5)
        assert coord.name == "star1"
        assert coord.dec == -30.5

    def test_dec_type_adapter(self):
        """Declination validates via TypeAdapter."""
        ta = TypeAdapter(Declination)
        
        # Valid
        result = ta.validate_python(-45.5)
        assert result == -45.5
        
        # Invalid
        with pytest.raises(ValidationError):
            ta.validate_python(91.0)


class TestRedshift:
    """Test Redshift validation - float in [0, ∞)."""

    def test_redshift_accepts_zero(self):
        """Redshift accepts 0 (local universe)."""
        class Model(BaseModel):
            z: Redshift

        model = Model(z=0.0)
        assert model.z == 0.0

    def test_redshift_accepts_positive_values(self):
        """Redshift accepts various positive values."""
        class Model(BaseModel):
            z: Redshift

        for value in [0.001, 0.01, 0.1, 0.5, 1.0, 10.0, 100.0, 1000.0]:
            model = Model(z=value)
            assert model.z == value

    def test_redshift_rejects_negative(self):
        """Redshift rejects negative values."""
        class Model(BaseModel):
            z: Redshift

        for value in [-0.1, -0.01, -1.0, -100.0]:
            with pytest.raises(ValidationError) as exc_info:
                Model(z=value)
            assert "greater than or equal to 0" in str(exc_info.value)

    def test_redshift_accepts_int_input(self):
        """Redshift coerces int to float."""
        class Model(BaseModel):
            z: Redshift

        model = Model(z=1)
        assert model.z == 1.0
        assert isinstance(model.z, float)

    def test_redshift_accepts_string_input(self):
        """Redshift coerces numeric string to float."""
        class Model(BaseModel):
            z: Redshift

        model = Model(z="0.5")
        assert model.z == 0.5

    def test_redshift_rejects_non_numeric_string(self):
        """Redshift rejects non-numeric string."""
        class Model(BaseModel):
            z: Redshift

        with pytest.raises(ValidationError):
            Model(z="not_a_number")

    def test_redshift_rejects_none(self):
        """Redshift rejects None."""
        class Model(BaseModel):
            z: Redshift

        with pytest.raises(ValidationError):
            Model(z=None)

    def test_redshift_accepts_very_small_positive(self):
        """Redshift accepts very small positive values."""
        class Model(BaseModel):
            z: Redshift

        for value in [1e-6, 1e-10, 1e-20]:
            model = Model(z=value)
            assert model.z == value

    def test_redshift_accepts_very_large_values(self):
        """Redshift accepts very large positive values."""
        class Model(BaseModel):
            z: Redshift

        for value in [1e3, 1e6, 1e9]:
            model = Model(z=value)
            assert model.z == value

    def test_redshift_cosmological_distances(self):
        """Redshift accepts typical cosmological redshift values."""
        class Model(BaseModel):
            z: Redshift

        # Typical quasar/galaxy redshifts and CMBR temperature
        test_values = [
            0.0,      # Local universe
            0.01,     # Nearby galaxies (~130 Mly)
            0.1,      # Galaxy clusters
            0.5,      # Typical quasars
            1.0,      # Early universe
            6.5,      # High-z quasars
            1100.0,   # CMBR redshift
        ]
        
        for value in test_values:
            model = Model(z=value)
            assert model.z == value

    def test_redshift_in_model_with_other_fields(self):
        """Redshift works with other fields in model."""
        class Galaxy(BaseModel):
            name: str
            ra: float
            dec: float
            z: Redshift

        galaxy = Galaxy(name="NGC1", ra=45.0, dec=30.0, z=0.5)
        assert galaxy.z == 0.5

    def test_redshift_type_adapter(self):
        """Redshift validates via TypeAdapter."""
        ta = TypeAdapter(Redshift)
        
        # Valid
        result = ta.validate_python(0.75)
        assert result == 0.75
        
        # Invalid
        with pytest.raises(ValidationError):
            ta.validate_python(-0.5)


class TestDistance:
    """Test Distance validation - float in [0, ∞)."""

    def test_distance_accepts_zero(self):
        """Distance accepts 0 (at observer)."""
        class Model(BaseModel):
            dist: Distance

        model = Model(dist=0.0)
        assert model.dist == 0.0

    def test_distance_accepts_positive_values(self):
        """Distance accepts various positive values."""
        class Model(BaseModel):
            dist: Distance

        for value in [0.001, 0.1, 1.0, 10.0, 1000.0, 1e10]:
            model = Model(dist=value)
            assert model.dist == value

    def test_distance_rejects_negative(self):
        """Distance rejects negative values."""
        class Model(BaseModel):
            dist: Distance

        for value in [-0.1, -1.0, -100.0]:
            with pytest.raises(ValidationError) as exc_info:
                Model(dist=value)
            assert "greater than or equal to 0" in str(exc_info.value)

    def test_distance_accepts_int_input(self):
        """Distance coerces int to float."""
        class Model(BaseModel):
            dist: Distance

        model = Model(dist=1000)
        assert model.dist == 1000.0
        assert isinstance(model.dist, float)

    def test_distance_accepts_string_input(self):
        """Distance coerces numeric string to float."""
        class Model(BaseModel):
            dist: Distance

        model = Model(dist="1500.5")
        assert model.dist == 1500.5

    def test_distance_rejects_non_numeric_string(self):
        """Distance rejects non-numeric string."""
        class Model(BaseModel):
            dist: Distance

        with pytest.raises(ValidationError):
            Model(dist="not_a_number")

    def test_distance_rejects_none(self):
        """Distance rejects None."""
        class Model(BaseModel):
            dist: Distance

        with pytest.raises(ValidationError):
            Model(dist=None)

    def test_distance_accepts_very_small_positive(self):
        """Distance accepts very small positive values."""
        class Model(BaseModel):
            dist: Distance

        for value in [1e-6, 1e-10, 1e-20]:
            model = Model(dist=value)
            assert model.dist == value

    def test_distance_accepts_very_large_values(self):
        """Distance accepts very large positive values."""
        class Model(BaseModel):
            dist: Distance

        for value in [1e10, 1e15, 1e20]:
            model = Model(dist=value)
            assert model.dist == value

    def test_distance_astrophysical_scales(self):
        """Distance accepts typical astrophysical distance values (Mpc)."""
        class Model(BaseModel):
            dist: Distance

        # Typical luminosity distances in megaparsecs
        test_values = [
            0.1,      # ~300 kly (nearby galaxies)
            1.0,      # ~3.26 Mly (Local Group)
            10.0,     # ~32.6 Mly (Virgo Cluster)
            100.0,    # ~326 Mly (Coma Cluster)
            1000.0,   # ~3.26 Gly
            10000.0,  # ~32.6 Gly (distant quasars)
        ]
        
        for value in test_values:
            model = Model(dist=value)
            assert model.dist == value

    def test_distance_in_model_with_other_fields(self):
        """Distance works with other fields in model."""
        class Galaxy(BaseModel):
            name: str
            luminosity_distance_mpc: Distance

        galaxy = Galaxy(name="NGC1", luminosity_distance_mpc=1000.5)
        assert galaxy.luminosity_distance_mpc == 1000.5

    def test_distance_type_adapter(self):
        """Distance validates via TypeAdapter."""
        ta = TypeAdapter(Distance)
        
        # Valid
        result = ta.validate_python(500.0)
        assert result == 500.0
        
        # Invalid
        with pytest.raises(ValidationError):
            ta.validate_python(-10.0)


class TestAstronomicalTypesIntegration:
    """Test integration of astronomical types in realistic models."""

    def test_observation_metadata(self):
        """Astronomical types work together in observation model."""
        class Observation(BaseModel):
            ra: RightAscension
            dec: Declination
            redshift: Redshift
            distance_mpc: Distance

        obs = Observation(
            ra=180.0,
            dec=30.0,
            redshift=0.5,
            distance_mpc=2000.0,
        )
        
        assert obs.ra == 180.0
        assert obs.dec == 30.0
        assert obs.redshift == 0.5
        assert obs.distance_mpc == 2000.0

    def test_quasar_catalog_entry(self):
        """Realistic quasar catalog entry with all types."""
        class QuasarEntry(BaseModel):
            name: str
            ra: RightAscension
            dec: Declination
            z: Redshift
            luminosity_distance_mpc: Distance

        quasar = QuasarEntry(
            name="3C273",
            ra=187.2779,
            dec=2.0525,
            z=0.1584,
            luminosity_distance_mpc=740.0,
        )
        
        assert quasar.name == "3C273"
        assert 180 < quasar.ra < 190
        assert -5 < quasar.dec < 5
        assert 0 < quasar.z < 0.2
        assert quasar.luminosity_distance_mpc > 0

    def test_boundary_conditions(self):
        """Test all types at their boundary values."""
        class AstronomicalObject(BaseModel):
            ra: RightAscension
            dec: Declination
            z: Redshift
            dist: Distance

        # South pole observation
        obj1 = AstronomicalObject(ra=0.0, dec=-90.0, z=0.0, dist=0.0)
        assert obj1.ra == 0.0
        assert obj1.dec == -90.0

        # North pole observation
        obj2 = AstronomicalObject(
            ra=359.999, dec=90.0, z=1e10, dist=1e20
        )
        assert obj2.dec == 90.0

    def test_validation_error_clarity(self):
        """Validation errors clearly indicate field and constraint."""
        class Observation(BaseModel):
            ra: RightAscension
            dec: Declination
            z: Redshift
            dist: Distance

        # Invalid RA
        with pytest.raises(ValidationError) as exc_info:
            Observation(ra=400.0, dec=0.0, z=0.0, dist=0.0)
        error_msg = str(exc_info.value)
        assert "ra" in error_msg.lower() or "right" in error_msg.lower()

        # Invalid declination
        with pytest.raises(ValidationError) as exc_info:
            Observation(ra=180.0, dec=100.0, z=0.0, dist=0.0)
        error_msg = str(exc_info.value)
        assert "dec" in error_msg.lower()

    def test_numerical_precision(self):
        """Types preserve numerical precision."""
        class Observation(BaseModel):
            ra: RightAscension
            z: Redshift

        obs = Observation(ra=123.456789, z=0.123456789)
        assert obs.ra == 123.456789
        assert obs.z == 0.123456789

class TestWindowSize:
    """Test WindowSize validation - PositiveInt that must be odd."""

    def test_window_size_accepts_odd_positive_int(self):
        """WindowSize accepts positive odd integers."""
        class Model(BaseModel):
            window_size: WindowSize

        # Test various odd numbers
        for value in [1, 3, 5, 7, 11, 99, 101, 1001]:
            model = Model(window_size=value)
            assert model.window_size == value

    def test_window_size_rejects_even_positive_int(self):
        """WindowSize rejects even positive integers."""
        class Model(BaseModel):
            window_size: WindowSize

        # Test various even numbers
        for value in [2, 4, 6, 8, 10, 100, 1000]:
            with pytest.raises(ValidationError) as exc_info:
                Model(window_size=value)
            assert "must be odd" in str(exc_info.value)

    def test_window_size_rejects_zero(self):
        """WindowSize rejects zero (not positive)."""
        class Model(BaseModel):
            window_size: WindowSize

        with pytest.raises(ValidationError) as exc_info:
            Model(window_size=0)
        # Could be caught by PositiveInt or by odd validator
        assert "greater than 0" in str(exc_info.value) or "positive" in str(exc_info.value).lower()

    def test_window_size_rejects_negative_odd(self):
        """WindowSize rejects negative odd integers."""
        class Model(BaseModel):
            window_size: WindowSize

        for value in [-1, -3, -5, -99]:
            with pytest.raises(ValidationError) as exc_info:
                Model(window_size=value)
            # Could be caught by PositiveInt or by odd validator
            error_msg = str(exc_info.value).lower()
            assert "positive" in error_msg or "greater than 0" in error_msg or "odd" in error_msg

    def test_window_size_rejects_negative_even(self):
        """WindowSize rejects negative even integers."""
        class Model(BaseModel):
            window_size: WindowSize

        for value in [-2, -4, -10, -100]:
            with pytest.raises(ValidationError):
                Model(window_size=value)

    def test_window_size_rejects_float(self):
        """WindowSize rejects float values."""
        class Model(BaseModel):
            window_size: WindowSize

        with pytest.raises(ValidationError):
            Model(window_size=3.5)

    def test_window_size_rejects_non_numeric_string(self):
        """WindowSize rejects non-numeric string values."""
        class Model(BaseModel):
            window_size: WindowSize

        with pytest.raises(ValidationError):
            Model(window_size="not_a_number")

    def test_window_size_rejects_none(self):
        """WindowSize rejects None."""
        class Model(BaseModel):
            window_size: WindowSize

        with pytest.raises(ValidationError):
            Model(window_size=None)

    def test_window_size_coerces_from_int_string(self):
        """WindowSize coerces numeric strings to int and validates."""
        class Model(BaseModel):
            window_size: WindowSize

        # Pydantic can coerce numeric strings
        model = Model(window_size="5")
        assert model.window_size == 5

    def test_window_size_boundary_values(self):
        """WindowSize accepts boundary odd values."""
        class Model(BaseModel):
            window_size: WindowSize

        # Test very small odd
        model1 = Model(window_size=1)
        assert model1.window_size == 1

        # Test large odd
        model2 = Model(window_size=9999)
        assert model2.window_size == 9999

    def test_window_size_in_model_with_other_fields(self):
        """WindowSize works with other fields in model."""
        class Config(BaseModel):
            name: str
            window_size: WindowSize
            threshold: float

        config = Config(name="test", window_size=7, threshold=0.5)
        assert config.name == "test"
        assert config.window_size == 7
        assert config.threshold == 0.5

    def test_window_size_multiple_fields(self):
        """Multiple WindowSize fields validate independently."""
        class Model(BaseModel):
            size1: WindowSize
            size2: WindowSize

        model = Model(size1=3, size2=11)
        assert model.size1 == 3
        assert model.size2 == 11

    def test_window_size_validation_error_message(self):
        """WindowSize validation error includes clear message."""
        class Model(BaseModel):
            window_size: WindowSize

        with pytest.raises(ValidationError) as exc_info:
            Model(window_size=4)
        
        error = str(exc_info.value)
        assert "window_size" in error.lower() or "must be odd" in error

    def test_window_size_odd_validation_order(self):
        """WindowSize validates odd after positive."""
        class Model(BaseModel):
            window_size: WindowSize

        # -1 fails on PositiveInt constraint
        with pytest.raises(ValidationError):
            Model(window_size=-1)

        # 2 fails on odd constraint
        with pytest.raises(ValidationError) as exc_info:
            Model(window_size=2)
        assert "odd" in str(exc_info.value)


class TestPolynomialOrder:
    """Test PolynomialOrder validation - PositiveInt for polynomial degrees."""

    def test_polynomial_order_accepts_positive_int(self):
        """PolynomialOrder accepts positive integers."""
        class Model(BaseModel):
            order: PolynomialOrder

        # Test various positive values
        for value in [0, 1, 2, 3, 5, 10, 100, 1000]:
            model = Model(order=value)
            assert model.order == value

    def test_polynomial_order_accepts_even_and_odd(self):
        """PolynomialOrder accepts both even and odd (no odd constraint)."""
        class Model(BaseModel):
            order: PolynomialOrder

        # Even
        model1 = Model(order=4)
        assert model1.order == 4

        # Odd
        model2 = Model(order=5)
        assert model2.order == 5

    def test_polynomial_order_rejects_negative(self):
        """PolynomialOrder rejects negative values."""
        class Model(BaseModel):
            order: PolynomialOrder

        for value in [-1, -2, -5, -100]:
            with pytest.raises(ValidationError):
                Model(order=value)

    def test_polynomial_order_rejects_float(self):
        """PolynomialOrder rejects float values."""
        class Model(BaseModel):
            order: PolynomialOrder

        with pytest.raises(ValidationError):
            Model(order=2.5)

    def test_polynomial_order_rejects_none(self):
        """PolynomialOrder rejects None."""
        class Model(BaseModel):
            order: PolynomialOrder

        with pytest.raises(ValidationError):
            Model(order=None)

    def test_polynomial_order_coerces_from_string(self):
        """PolynomialOrder coerces numeric strings to int."""
        class Model(BaseModel):
            order: PolynomialOrder

        model = Model(order="3")
        assert model.order == 3

    def test_polynomial_order_boundary_values(self):
        """PolynomialOrder accepts boundary values."""
        class Model(BaseModel):
            order: PolynomialOrder

        # Minimum positive
        model1 = Model(order=1)
        assert model1.order == 1

        # Large value
        model2 = Model(order=100000)
        assert model2.order == 100000

    def test_polynomial_order_in_model(self):
        """PolynomialOrder works with other fields."""
        class Config(BaseModel):
            name: str
            order: PolynomialOrder
            coefficients: list[float]

        config = Config(
            name="linear",
            order=1,
            coefficients=[1.0, 2.0],
        )
        assert config.order == 1

    def test_polynomial_order_multiple_fields(self):
        """Multiple PolynomialOrder fields validate independently."""
        class Model(BaseModel):
            linear_order: PolynomialOrder
            quadratic_order: PolynomialOrder

        model = Model(linear_order=1, quadratic_order=2)
        assert model.linear_order == 1
        assert model.quadratic_order == 2

    def test_polynomial_order_difference_from_window_size(self):
        """PolynomialOrder and WindowSize differ only in odd constraint."""
        
        class Model(BaseModel):
            window_size: WindowSize
            poly_order: PolynomialOrder

        # poly_order=4 works, but window_size=4 would fail
        model = Model(poly_order=4, window_size=5)
        assert model.poly_order == 4
        assert model.window_size == 5

        # Verify window_size rejects even
        with pytest.raises(ValidationError):
            Model(poly_order=4, window_size=4)


class TestWindowSizeAndPolynomialOrderInteraction:
    """Test interaction between WindowSize and PolynomialOrder."""

    def test_combined_model(self):
        """Model with both WindowSize and PolynomialOrder."""
        class FilterConfig(BaseModel):
            window_size: WindowSize
            polynomial_order: PolynomialOrder
            name: str

        config = FilterConfig(
            window_size=5,
            polynomial_order=2,
            name="savitzky_golay",
        )
        assert config.window_size == 5
        assert config.polynomial_order == 2
        assert config.name == "savitzky_golay"

    def test_window_size_must_be_odd_poly_order_any(self):
        """WindowSize must be odd, but PolynomialOrder can be anything."""
        class Config(BaseModel):
            window_size: WindowSize
            polynomial_order: PolynomialOrder

        # window_size=3 (odd), poly_order=2 (even) - both valid
        config = Config(window_size=3, polynomial_order=2)
        assert config.window_size == 3
        assert config.polynomial_order == 2

    def test_typical_filter_config(self):
        """Typical Savitzky-Golay filter configuration."""
        class SavitzkyGolayFilter(BaseModel):
            window_size: WindowSize  # Must be odd
            polynomial_order: PolynomialOrder  # Typically less than window_size

        # Valid: window=7, order=3
        config = SavitzkyGolayFilter(window_size=7, polynomial_order=3)
        assert config.window_size == 7
        assert config.polynomial_order == 3

        # Invalid: window=6 (even)
        with pytest.raises(ValidationError):
            SavitzkyGolayFilter(window_size=6, polynomial_order=3)

    def test_edge_case_same_values(self):
        """Both can have same numeric value if within constraints."""
        class Model(BaseModel):
            window_size: WindowSize
            polynomial_order: PolynomialOrder

        # Both 5: window_size accepts (odd), poly_order accepts (any positive)
        model = Model(window_size=5, polynomial_order=5)
        assert model.window_size == 5
        assert model.polynomial_order == 5


class TestMiscEdgeCases:
    """Test edge cases for misc module types."""

    def test_large_odd_numbers(self):
        """WindowSize handles very large odd numbers."""
        class Model(BaseModel):
            window_size: WindowSize

        for value in [10001, 100001, 999999]:
            model = Model(window_size=value)
            assert model.window_size == value

    def test_large_numbers_polynomial_order(self):
        """PolynomialOrder handles large numbers."""
        class Model(BaseModel):
            order: PolynomialOrder

        for value in [10000, 100000, 1000000]:
            model = Model(order=value)
            assert model.order == value

    def test_window_size_alternating_validation(self):
        """WindowSize alternates correctly between odd/even."""
        class Model(BaseModel):
            size: WindowSize

        for i in range(1, 20, 2):  # 1, 3, 5, 7, ...
            model = Model(size=i)
            assert model.size == i
            assert model.size % 2 == 1  # Verify it's odd

    def test_polynomial_order_all_positive_integers(self):
        """PolynomialOrder accepts all positive integers."""
        class Model(BaseModel):
            order: PolynomialOrder

        for i in range(1, 21):
            model = Model(order=i)
            assert model.order == i
            assert model.order > 0


NAN = float("nan")
INF = float("inf")


class TestNonFiniteValues:
    """Which types reject NaN and infinity."""

    @pytest.mark.parametrize(
        "type_",
        [Redshift, Distance, Uncertainty, LogProbability, Probability,
         RightAscension, Declination],
    )
    @pytest.mark.parametrize("value", [NAN, INF, -INF])
    def test_rejects_nan_and_infinities(self, type_, value):
        with pytest.raises(ValidationError):
            TypeAdapter(type_).validate_python(value)

    @pytest.mark.parametrize("type_", [Redshift, Distance, Uncertainty])
    def test_nonnegative_types_reject_positive_infinity_explicitly(
        self, type_
    ):
        """`ge=0` alone would admit +inf; `allow_inf_nan=False` stops it."""
        with pytest.raises(ValidationError, match="finite"):
            TypeAdapter(type_).validate_python(INF)

    @pytest.mark.parametrize("type_", [Redshift, Distance, Uncertainty])
    def test_nonnegative_types_still_accept_large_finite_values(self, type_):
        assert TypeAdapter(type_).validate_python(1e300) == 1e300

    @pytest.mark.parametrize("type_", [Redshift, Distance, Uncertainty])
    def test_nonnegative_types_reject_nonfinite_values_in_models(
        self, type_
    ):
        class Model(BaseModel):
            value: type_

        for bad in (NAN, INF, -INF):
            with pytest.raises(ValidationError):
                Model(value=bad)


class TestProbability:
    """Test Probability validation - float in [0, 1]."""

    @pytest.mark.parametrize("value", [0.0, 1e-300, 0.25, 0.5, 0.999, 1.0])
    def test_accepts_values_in_unit_interval(self, value):
        assert TypeAdapter(Probability).validate_python(value) == value

    @pytest.mark.parametrize("value", [-1e-9, -0.1, 1.0000001, 1.5, 100.0])
    def test_rejects_values_outside_unit_interval(self, value):
        with pytest.raises(ValidationError):
            TypeAdapter(Probability).validate_python(value)

    def test_error_messages_name_the_bound(self):
        ta = TypeAdapter(Probability)
        with pytest.raises(ValidationError, match="greater than or equal"):
            ta.validate_python(-0.1)
        with pytest.raises(ValidationError, match="less than or equal"):
            ta.validate_python(1.1)

    def test_coerces_int_and_numeric_string(self):
        ta = TypeAdapter(Probability)
        assert ta.validate_python(1) == 1.0
        assert isinstance(ta.validate_python(1), float)
        assert ta.validate_python("0.5") == 0.5

    def test_rejects_non_numeric_string_and_none(self):
        ta = TypeAdapter(Probability)
        for bad in ("high", None):
            with pytest.raises(ValidationError):
                ta.validate_python(bad)

    def test_in_model(self):
        class Model(BaseModel):
            p: Probability

        assert Model(p=0.3).p == 0.3
        with pytest.raises(ValidationError):
            Model(p=2.0)


class TestLogProbability:
    """Test LogProbability validation - finite float in (-inf, 0]."""

    @pytest.mark.parametrize("value", [0.0, -1e-9, -1.0, -50.0, -1e300])
    def test_accepts_nonpositive_finite_values(self, value):
        assert TypeAdapter(LogProbability).validate_python(value) == value

    @pytest.mark.parametrize("value", [1e-9, 0.5, 1.0, 100.0])
    def test_rejects_positive_values(self, value):
        with pytest.raises(ValidationError):
            TypeAdapter(LogProbability).validate_python(value)

    def test_rejects_negative_infinity(self):
        """log(0) = -inf is not representable as a `LogProbability`."""
        with pytest.raises(ValidationError, match="finite"):
            TypeAdapter(LogProbability).validate_python(-INF)

    def test_is_log_of_a_probability(self):
        import math

        ta = TypeAdapter(LogProbability)
        for p in (1.0, 0.5, 1e-10):
            assert ta.validate_python(math.log(p)) == math.log(p)

    def test_rejects_none_and_non_numeric(self):
        ta = TypeAdapter(LogProbability)
        for bad in (None, "x"):
            with pytest.raises(ValidationError):
                ta.validate_python(bad)


class TestUncertainty:
    """Test Uncertainty validation - finite float in [0, inf)."""

    @pytest.mark.parametrize("value", [0.0, 1e-300, 0.01, 1.0, 1e12])
    def test_accepts_nonnegative_finite_values(self, value):
        assert TypeAdapter(Uncertainty).validate_python(value) == value

    @pytest.mark.parametrize("value", [-1e-12, -0.1, -1.0])
    def test_rejects_negative_values(self, value):
        with pytest.raises(ValidationError, match="greater than or equal"):
            TypeAdapter(Uncertainty).validate_python(value)

    def test_not_bounded_above_by_one(self):
        """Unlike `Probability`, uncertainties may exceed 1."""
        assert TypeAdapter(Uncertainty).validate_python(5.0) == 5.0

    def test_coerces_int_and_numeric_string(self):
        ta = TypeAdapter(Uncertainty)
        assert ta.validate_python(2) == 2.0
        assert ta.validate_python("0.25") == 0.25

    def test_rejects_none_and_non_numeric(self):
        ta = TypeAdapter(Uncertainty)
        for bad in (None, "x"):
            with pytest.raises(ValidationError):
                ta.validate_python(bad)


class TestBooleanInput:
    """`bool` is a subclass of `int`, so every numeric type admits it."""

    @pytest.mark.parametrize(
        "type_",
        [
            Redshift, Distance, Uncertainty, Probability, RightAscension,
            Declination,
        ],
    )
    def test_true_is_coerced_to_one(self, type_):
        assert TypeAdapter(type_).validate_python(True) == 1.0
import pytest
from pydantic import TypeAdapter, ValidationError

from quasar_typing.literals import (
    BalmerSeriesTemplateName,
    HostGalaxyTemplateName,
    JSONExt,
    LawName,
    LineType,
    MapName,
    ModelName,
    ParameterName,
    TemplateName,
)


@pytest.mark.parametrize("alias", [ModelName, ParameterName, TemplateName])
class TestNonEmptyStringNames:
    """Tests for the free-form name types that must be non-empty."""

    def test_accepts_non_empty_string(self, alias):
        """A non-empty string is returned unchanged in content."""
        assert TypeAdapter(alias).validate_python("gaussian") == "gaussian"

    def test_rejects_empty_string(self, alias):
        """An empty string is rejected."""
        with pytest.raises(ValidationError, match="non-empty string"):
            TypeAdapter(alias).validate_python("")


@pytest.mark.parametrize("alias", [ModelName, ParameterName])
def test_uncoerced_names_reject_non_string(alias):
    """ModelName and ParameterName do not stringify their input."""
    with pytest.raises(ValidationError):
        TypeAdapter(alias).validate_python(1)


class TestTemplateName:
    """Tests for TemplateName's string normalization."""

    def test_coerces_non_string(self):
        """TemplateName stringifies its input before validating."""
        assert TypeAdapter(TemplateName).validate_python(1) == "1"

    def test_normalizes_case_and_whitespace(self):
        """TemplateName strips and lowercases before validating."""
        result = TypeAdapter(TemplateName).validate_python("  BC2003  ")
        assert result == "bc2003"

    def test_rejects_whitespace_only(self):
        """Whitespace-only input normalizes to empty and is rejected."""
        with pytest.raises(ValidationError, match="non-empty string"):
            TypeAdapter(TemplateName).validate_python("   ")


@pytest.mark.parametrize(
    ("alias", "valid", "invalid"),
    [
        (JSONExt, ".json", ".txt"),
        (JSONExt, ".yml", "json"),
        (MapName, "sfd", "planck"),
        (MapName, "csfd", "sfd2"),
        (LawName, "ccm89", "ccm"),
        (LawName, "o94", "f99"),
        (LineType, "n", "x"),
        (LineType, "b", "narrow"),
        (BalmerSeriesTemplateName, "sh1995", "sh2000"),
        (HostGalaxyTemplateName, "bc2003", "bc2004"),
    ],
)
class TestRemainingLiterals:
    """Tests for the literal types not covered in test_literals.py."""

    def test_accepts_valid_value(self, alias, valid, invalid):
        """The listed value is accepted."""
        assert TypeAdapter(alias).validate_python(valid) == valid

    def test_normalizes_valid_value(self, alias, valid, invalid):
        """Case and surrounding whitespace are normalized."""
        result = TypeAdapter(alias).validate_python(f"  {valid.upper()} ")
        assert result == valid

    def test_rejects_invalid_value(self, alias, valid, invalid):
        """A value outside the literal set is rejected."""
        with pytest.raises(ValidationError):
            TypeAdapter(alias).validate_python(invalid)

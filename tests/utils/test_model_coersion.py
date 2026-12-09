"""
Tests for ``model_coersion_*``.

The coersion validates dicts as a pydantic model or dataclass, so a bad dict
reports the failing field instead of one flat message. Instances and
non-dicts pass through for the following ``isinstance`` check to judge.
"""

import os
import subprocess
import sys
import textwrap
from collections import OrderedDict
from typing import Annotated, Any

import pytest
from pydantic import BaseModel, TypeAdapter, ValidationError

from quasar_typing.utils import (
    coersion,
    isinstance_validator_lazy,
    model_coersion_func,
    model_coersion_func_lazy,
    model_coersion_validator,
    model_coersion_validator_lazy,
)
from quasar_typing.utils.core import _SchemaMarker
from tests.utils.deferred_targets import Item, Rec

TARGETS = "tests.utils.deferred_targets"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

GOOD = {Item: {"name": "a", "value": 1.0}, Rec: {"n": 3}}


def _subprocess(code: str) -> str:
    out = subprocess.run(
        [sys.executable, "-c", textwrap.dedent(code)],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": ROOT},
        check=False,
    )
    assert out.returncode == 0, out.stderr
    return out.stdout.strip()


@pytest.mark.parametrize("cls", [Item, Rec])
class TestModelCoersionFunc:
    """Works the same for a BaseModel and a pydantic dataclass."""

    def test_dict_builds_the_instance(self, cls):
        out = model_coersion_func(cls)(GOOD[cls])
        assert type(out) is cls

    def test_dict_subclass_is_coerced(self, cls):
        out = model_coersion_func(cls)(OrderedDict(GOOD[cls]))
        assert type(out) is cls

    def test_instance_keeps_identity(self, cls):
        instance = cls(**GOOD[cls])
        assert model_coersion_func(cls)(instance) is instance

    @pytest.mark.parametrize("value", [None, 5, "x", [1], (1, 2), object()])
    def test_non_dicts_pass_through(self, cls, value):
        assert model_coersion_func(cls)(value) is value

    def test_invalid_dict_raises_a_validation_error(self, cls):
        with pytest.raises(ValidationError):
            model_coersion_func(cls)({})

    def test_invalid_field_is_located(self, cls):
        field = next(iter(GOOD[cls]))
        bad = {**GOOD[cls], field: object()}
        with pytest.raises(ValidationError) as exc:
            model_coersion_func(cls)(bad)
        assert exc.value.errors()[0]["loc"] == (field,)

    def test_adapter_is_built_on_first_dict_and_reused(
        self, cls, monkeypatch,
    ):
        built = []
        real = coersion.type_adapter_func

        def spy(t):
            built.append(t)
            return real(t)

        monkeypatch.setattr(coersion, "type_adapter_func", spy)
        func = model_coersion_func(cls)
        assert built == []

        func(cls(**GOOD[cls]))
        func("not a dict")
        assert built == []

        func(GOOD[cls])
        func(GOOD[cls])
        assert built == [cls]


class TestModelCoersionLazy:
    def test_nothing_is_imported_until_the_first_value(self):
        out = _subprocess(f"""
        import sys
        from quasar_typing.utils import model_coersion_func_lazy
        func = model_coersion_func_lazy("{TARGETS}", "Item")
        before = "{TARGETS}" in sys.modules
        func({{"name": "a", "value": 1}})
        print(before, "{TARGETS}" in sys.modules)
        """)
        assert out == "False True"

    def test_lazy_matches_eager(self):
        lazy = model_coersion_func_lazy(TARGETS, "Item")
        assert lazy(GOOD[Item]) == model_coersion_func(Item)(GOOD[Item])
        item = Item(**GOOD[Item])
        assert lazy(item) is item

    def test_unknown_target_reports_the_name(self):
        func = model_coersion_func_lazy(TARGETS, "Missing")
        with pytest.raises(Exception, match="Missing"):
            func({})


class TestModelCoersionValidator:
    def test_returns_a_schema_generator(self):
        assert isinstance(model_coersion_validator(Item), _SchemaMarker)
        assert isinstance(
            model_coersion_validator_lazy(TARGETS, "Item"),
            _SchemaMarker,
        )

    @pytest.mark.parametrize("cls", [Item, Rec])
    def test_end_to_end_with_isinstance(self, cls):
        adapter = TypeAdapter(
            Annotated[
                Any,
                model_coersion_validator_lazy(TARGETS, cls.__name__),
                isinstance_validator_lazy(TARGETS, cls.__name__),
            ]
        )
        instance = cls(**GOOD[cls])
        assert adapter.validate_python(instance) is instance
        assert type(adapter.validate_python(GOOD[cls])) is cls
        for bad in (None, 5, "x", [1]):
            with pytest.raises(ValidationError, match="Expected an instance"):
                adapter.validate_python(bad)

    def test_bad_dict_is_located_inside_a_model(self):
        T = Annotated[
            Any,
            model_coersion_validator_lazy(TARGETS, "Item"),
            isinstance_validator_lazy(TARGETS, "Item"),
        ]

        class M(BaseModel):
            item: T

        with pytest.raises(ValidationError) as exc:
            M(item={"name": "a", "value": "x"})
        assert [e["loc"] for e in exc.value.errors()] == [("item", "value")]

    def test_models_stay_complete_and_import_nothing(self):
        out = _subprocess(f"""
        import sys
        from typing import Annotated, Any
        from pydantic import BaseModel
        from quasar_typing.utils import (
            isinstance_validator_lazy, model_coersion_validator_lazy,
        )
        T = Annotated[
            Any,
            model_coersion_validator_lazy("{TARGETS}", "Item"),
            isinstance_validator_lazy("{TARGETS}", "Item"),
        ]
        class M(BaseModel):
            x: T
        print(M.__pydantic_complete__, "{TARGETS}" in sys.modules)
        """)
        assert out == "True False"

"""
Tests for ``schema_validator`` and ``schema_validator_lazy``.

The lazy generator defers the real schema of a type until the first
validation. These tests pin both halves of that contract: the module is not
imported when a class is defined, and once built, the errors look exactly as
if the class itself had been used as the annotation.

Laziness is checked in fresh subprocesses because ``sys.modules`` is
process-global.
"""

import os
import subprocess
import sys
import textwrap
from typing import Annotated, Any

import pytest
from pydantic import (
    AfterValidator,
    BaseModel,
    Field,
    TypeAdapter,
    ValidationError,
)
from pydantic.dataclasses import dataclass

from quasar_typing.utils import (
    schema_validator,
    schema_validator_lazy,
)
from tests.utils.deferred_targets import Item, Other, Rec

TARGETS = "tests.utils.deferred_targets"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

ItemLazy = Annotated[Any, schema_validator_lazy(TARGETS, "Item")]
OtherLazy = Annotated[Any, schema_validator_lazy(TARGETS, "Other")]
RecLazy = Annotated[Any, schema_validator_lazy(TARGETS, "Rec")]


def _errors(model: type[BaseModel], **kwargs: Any) -> list[tuple]:
    """Return ``(loc, type)`` for every error raised by ``model``."""
    try:
        model(**kwargs)
    except ValidationError as exc:
        return [(e["loc"], e["type"]) for e in exc.errors()]
    return []


def _subprocess(code: str) -> str:
    """Run ``code`` in a fresh interpreter from the package root."""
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


class TestLaziness:
    """The target module is not imported when a class is defined."""

    PRELUDE = f"""
        import sys
        from typing import Annotated, Any
        from pydantic import BaseModel
        from pydantic.dataclasses import dataclass
        from quasar_typing.utils import schema_validator_lazy
        T = Annotated[Any, schema_validator_lazy("{TARGETS}", "Item")]
    """

    def test_model_definition_does_not_import(self):
        out = _subprocess(self.PRELUDE + f"""
        class M(BaseModel):
            x: T
        print("{TARGETS}" in sys.modules, M.__pydantic_complete__)
        """)
        assert out == "False False"

    def test_dataclass_definition_does_not_import(self):
        out = _subprocess(self.PRELUDE + f"""
        @dataclass
        class D:
            x: T
        print("{TARGETS}" in sys.modules, D.__pydantic_complete__)
        """)
        assert out == "False False"

    def test_nested_models_stay_incomplete(self):
        out = _subprocess(self.PRELUDE + f"""
        class Inner(BaseModel):
            x: T
        class Outer(BaseModel):
            inner: Inner
        print("{TARGETS}" in sys.modules, Outer.__pydantic_complete__)
        """)
        assert out == "False False"

    def test_first_validation_imports_and_completes_the_parent(self):
        out = _subprocess(self.PRELUDE + f"""
        class Inner(BaseModel):
            x: T
        class Outer(BaseModel):
            inner: Inner
        try:
            Outer(inner={{"x": 5}})
        except Exception:
            pass
        print("{TARGETS}" in sys.modules, Outer.__pydantic_complete__)
        """)
        assert out == "True True"

    def test_importing_the_helpers_does_not_import_pydantic(self):
        out = _subprocess("""
        import sys
        import quasar_typing.utils
        print("pydantic" in sys.modules)
        """)
        assert out == "False"

    def test_schema_validator_eager_imports_nothing_extra(self):
        out = _subprocess(f"""
        import sys
        from quasar_typing.utils import schema_validator_lazy
        schema_validator_lazy("{TARGETS}", "Item")
        print("{TARGETS}" in sys.modules)
        """)
        assert out == "False"


class TestParityWithEagerAnnotation:
    """Errors and schemas match an annotation written with the class."""

    def test_error_locations_match(self):
        class Eager(BaseModel):
            meta: Item
            metas: list[Item] = []
            d: dict[str, Item] = {}

        class Lazy(BaseModel):
            meta: ItemLazy
            metas: list[ItemLazy] = []
            d: dict[str, ItemLazy] = {}

        cases = [
            {"meta": 5},
            {"meta": {"name": 1}},
            {"meta": {}},
            {"meta": 5, "metas": [1, "a"]},
            {"meta": 5, "d": {"k": 3}},
            {},
        ]
        for kw in cases:
            assert _errors(Lazy, **kw) == _errors(Eager, **kw), kw

    def test_messages_match(self):
        class Eager(BaseModel):
            meta: Item

        class Lazy(BaseModel):
            meta: ItemLazy

        with pytest.raises(ValidationError) as a:
            Eager(meta={"name": "n", "value": "x"})
        with pytest.raises(ValidationError) as b:
            Lazy(meta={"name": "n", "value": "x"})
        assert str(a.value).replace("Eager", "M") == (
            str(b.value).replace("Lazy", "M")
        )

    def test_union_labels_match(self):
        class Eager(BaseModel):
            either: Item | Other | None = None

        class Lazy(BaseModel):
            either: ItemLazy | OtherLazy | None = None

        assert _errors(Lazy, either=7) == _errors(Eager, either=7)

    def test_json_schema_matches(self):
        class Eager(BaseModel):
            meta: Item

        class Lazy(BaseModel):
            meta: ItemLazy

        assert (
            Lazy.model_json_schema()["properties"]["meta"]
            == Eager.model_json_schema()["properties"]["meta"]
        )

    def test_instances_keep_identity(self):
        class Lazy(BaseModel):
            meta: ItemLazy

        item = Item(name="a", value=1)
        assert Lazy(meta=item).meta is item

    def test_dicts_are_coerced(self):
        class Lazy(BaseModel):
            meta: ItemLazy

        assert Lazy(meta={"name": "a", "value": 1}).meta == Item(
            name="a", value=1
        )

    def test_serialises(self):
        class Lazy(BaseModel):
            meta: ItemLazy

        out = Lazy(meta=Item(name="a", value=1))
        assert out.model_dump() == {"meta": {"name": "a", "value": 1.0}}
        assert '"name":"a"' in out.model_dump_json()

    def test_dataclass_target(self):
        @dataclass
        class Eager:
            r: Rec

        @dataclass
        class Lazy:
            r: RecLazy

        for obj in (5, {"n": "x"}):
            with pytest.raises(ValidationError) as a:
                Eager(obj)
            with pytest.raises(ValidationError) as b:
                Lazy(obj)
            assert [e["loc"] for e in a.value.errors()] == [
                e["loc"] for e in b.value.errors()
            ]

    def test_dataclass_definition_is_incomplete_until_used(self):
        @dataclass
        class Lazy:
            r: RecLazy

        assert Lazy(Rec(n=1)).r == Rec(n=1)


class TestRebuildPaths:
    """Every route that builds a schema later resolves the real type."""

    def test_model_rebuild(self):
        class Lazy(BaseModel):
            meta: ItemLazy

        assert Lazy.__pydantic_complete__ is False
        Lazy.model_rebuild()
        assert Lazy.__pydantic_complete__ is True

    def test_subclass_of_incomplete_model(self):
        class Base(BaseModel):
            meta: ItemLazy

        class Sub(Base):
            extra: int = 1

        item = Item(name="a", value=1)
        assert Sub(meta=item, extra=2).extra == 2

    def test_type_adapter_validates_immediately(self):
        ta = TypeAdapter(ItemLazy)
        item = Item(name="a", value=1)
        assert ta.validate_python(item) is item
        with pytest.raises(ValidationError):
            ta.validate_python(5)

    def test_json_schema_triggers_the_build(self):
        class Lazy(BaseModel):
            meta: ItemLazy

        assert "Item" in str(Lazy.model_json_schema())

    def test_bad_target_raises_on_first_use(self):
        Bad = Annotated[Any, schema_validator_lazy(TARGETS, "Missing")]

        class Lazy(BaseModel):
            meta: Bad

        with pytest.raises(Exception, match="Missing"):
            Lazy(meta=1)


class TestChaining:
    """Other markers compose with the deferred schema, in any order."""

    @pytest.fixture
    def seen(self):
        return []

    def _after(self, seen):
        def func(value):
            seen.append(value)
            return value
        return AfterValidator(func)

    def test_after_validator_follows(self, seen):
        class Lazy(BaseModel):
            meta: Annotated[
                Any,
                schema_validator_lazy(TARGETS, "Item"),
                self._after(seen),
            ]

        item = Item(name="a", value=1)
        Lazy(meta=item)
        assert seen == [item]

    def test_after_validator_may_precede(self, seen):
        class Lazy(BaseModel):
            meta: Annotated[
                Any,
                self._after(seen),
                schema_validator_lazy(TARGETS, "Item"),
            ]

        item = Item(name="a", value=1)
        Lazy(meta=item)
        assert seen == [item]

    def test_after_validator_sees_a_validated_instance(self):
        def check(value):
            assert isinstance(value, Item)
            if value.value < 0:
                raise ValueError("value must be >= 0")
            return value

        class Lazy(BaseModel):
            meta: Annotated[
                Any,
                schema_validator_lazy(TARGETS, "Item"),
                AfterValidator(check),
            ]

        assert Lazy(meta={"name": "a", "value": 1}).meta.value == 1
        with pytest.raises(ValidationError, match="value must be >= 0"):
            Lazy(meta={"name": "a", "value": -1})

    def test_chained_error_location_is_the_field(self):
        class Lazy(BaseModel):
            meta: Annotated[
                Any,
                schema_validator_lazy(TARGETS, "Item"),
                AfterValidator(lambda v: v),
            ]

        assert _errors(Lazy, meta=5) == [(("meta",), "model_type")]

    def test_field_metadata_reaches_the_json_schema(self):
        class Lazy(BaseModel):
            meta: Annotated[
                Any,
                schema_validator_lazy(TARGETS, "Item"),
                Field(description="my meta"),
            ]

        prop = Lazy.model_json_schema()["properties"]["meta"]
        assert prop["description"] == "my meta"

    def test_still_lazy_when_chained(self):
        out = _subprocess(f"""
        import sys
        from typing import Annotated, Any
        from pydantic import AfterValidator, BaseModel
        from quasar_typing.utils import schema_validator_lazy
        class M(BaseModel):
            x: Annotated[Any, schema_validator_lazy("{TARGETS}", "Item"),
                         AfterValidator(lambda v: v)]
        print("{TARGETS}" in sys.modules)
        """)
        assert out == "False"


class TestEagerSchemaValidator:
    """``schema_validator(t)`` is equivalent to annotating with ``t``."""

    def test_matches_the_plain_annotation(self):
        class Eager(BaseModel):
            meta: Item

        class Marked(BaseModel):
            meta: Annotated[Any, schema_validator(Item)]

        for kw in ({"meta": 5}, {"meta": {"name": 1}}, {}):
            assert _errors(Marked, **kw) == _errors(Eager, **kw)

    def test_accepts_instances(self):
        ta = TypeAdapter(Annotated[Any, schema_validator(Item)])
        item = Item(name="a", value=1)
        assert ta.validate_python(item) is item


class TestFallbackContexts:
    """Where a schema cannot be postponed the type stays lazy."""

    def test_validate_call_decoration_does_not_import(self):
        out = _subprocess(f"""
        import sys
        from typing import Annotated, Any
        from pydantic import validate_call
        from quasar_typing.utils import schema_validator_lazy
        T = Annotated[Any, schema_validator_lazy("{TARGETS}", "Item")]
        @validate_call
        def f(x: T): return x
        print("{TARGETS}" in sys.modules)
        """)
        assert out == "False"

    def test_validate_call_validates_on_first_call(self):
        from pydantic import validate_call

        @validate_call
        def f(x: ItemLazy):
            return x

        item = Item(name="a", value=1)
        assert f(item) is item
        assert f({"name": "a", "value": 1}) == item
        with pytest.raises(ValidationError) as exc:
            f({"name": "a", "value": "x"})
        # ``validate_call`` itself prefixes the argument position.
        assert exc.value.errors()[0]["loc"][-1] == "value"

    def test_validate_call_in_a_circular_import(self):
        """The target may be defined in a module that is still importing."""
        out = _subprocess("""
        import sys, types
        from typing import Annotated, Any
        from pydantic import validate_call
        from quasar_typing.utils import schema_validator_lazy
        mod = types.ModuleType("circ")
        sys.modules["circ"] = mod  # partially initialised
        T = Annotated[Any, schema_validator_lazy("circ", "Later")]
        @validate_call
        def f(x: T): return x
        print("ok")
        """)
        assert out == "ok"

    def test_type_adapter_falls_back(self):
        ta = TypeAdapter(ItemLazy)
        item = Item(name="a", value=1)
        assert ta.validate_python(item) is item
        with pytest.raises(ValidationError) as exc:
            ta.validate_python({"name": "a", "value": "x"})
        assert exc.value.errors()[0]["loc"] == ("value",)


class TestNestedContexts:
    """The innermost build decides, even inside an outer rebuild."""

    def test_validate_call_decorated_during_a_rebuild(self):
        """A rebuild imports a module that decorates with validate_call."""
        out = _subprocess("""
        import sys
        from typing import Annotated, Any
        from pydantic import BaseModel
        from quasar_typing.utils import schema_validator_lazy

        T = Annotated[
            Any, schema_validator_lazy("tests.utils.deferred_late", "Late"),
        ]

        class M(BaseModel):
            x: T

        print(M(x={"a": 1}).x.a)
        """)
        assert out == "1"

    def test_decorated_function_validates_after_import(self):
        from tests.utils.deferred_late import Late, echo

        assert echo({"a": 2}) == Late(a=2)


class TestPinnedPydanticFrames:
    """
    Guard the stack inspection against pydantic upgrades.

    If pydantic renames the functions that start a schema build, the class
    definition check silently flips and the lazy types would import
    eagerly. These tests fail first.
    """

    def test_class_definition_is_detected(self):
        seen: list[str] = []
        from pydantic import GetPydanticSchema

        from quasar_typing.utils.core import _build_context

        def probe(source, handler):
            seen.append(_build_context())
            return handler(int)

        marker = Annotated[Any, GetPydanticSchema(probe)]

        class M(BaseModel):
            x: marker

        @dataclass
        class D:
            x: marker

        M.model_rebuild(force=True)
        TypeAdapter(marker)
        assert seen == ["define", "define", "rebuild", "other"]

    def test_dataclass_rebuild_is_detected(self):
        from pydantic import GetPydanticSchema
        from pydantic.dataclasses import rebuild_dataclass

        from quasar_typing.utils.core import _build_context

        seen: list[str] = []

        def probe(source, handler):
            seen.append(_build_context())
            return handler(int)

        marker = Annotated[Any, GetPydanticSchema(probe)]

        @dataclass
        class D:
            x: marker

        rebuild_dataclass(D, force=True)
        assert seen == ["define", "rebuild"]

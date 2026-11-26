"""
Guard the public surface of ``quasar_typing.utils``.

The package re-exports its helpers through a ``LazyImporter``, whose name
table is written by hand. Renaming or moving a helper without updating the
table only fails when somebody imports the old name, so these tests check
the table against the submodules directly.
"""

import importlib
import inspect

import pytest

from quasar_typing import utils

SUBMODULES = ("core", "coersion", "validation")
# Public definitions that are deliberately not re-exported.
NOT_EXPORTED: set[str] = set()


def _table() -> dict[str, list[str]]:
    return utils._import_structure


class TestExportTable:
    """``_import_structure`` agrees with the submodules."""

    @pytest.mark.parametrize(
        ("module", "name"),
        [(m, n) for m, names in _table().items() for n in names],
    )
    def test_listed_name_exists_in_its_submodule(self, module, name):
        mod = importlib.import_module(f"quasar_typing.utils.{module}")
        assert hasattr(mod, name), f"{module} has no {name}"

    @pytest.mark.parametrize(
        ("module", "name"),
        [(m, n) for m, names in _table().items() for n in names],
    )
    def test_listed_name_is_importable_from_the_package(self, module, name):
        assert getattr(utils, name) is getattr(
            importlib.import_module(f"quasar_typing.utils.{module}"), name
        )

    @pytest.mark.parametrize("module", SUBMODULES)
    def test_every_public_definition_is_listed(self, module):
        mod = importlib.import_module(f"quasar_typing.utils.{module}")
        defined = {
            name
            for name, obj in vars(mod).items()
            if not name.startswith("_")
            and (inspect.isfunction(obj) or inspect.isclass(obj))
            and getattr(obj, "__module__", None) == mod.__name__
        }
        assert defined - set(_table()[module]) - NOT_EXPORTED == set()

    def test_no_name_is_listed_twice(self):
        names = [n for names in _table().values() for n in names]
        assert len(names) == len(set(names))

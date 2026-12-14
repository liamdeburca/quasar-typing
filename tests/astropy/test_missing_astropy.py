import importlib
import importlib.util
import sys

import pytest


def test_import_without_astropy_raises(monkeypatch):
    """Importing quasar_typing.astropy fails clearly if astropy is absent."""
    real_find_spec = importlib.util.find_spec

    def fake_find_spec(name, *args, **kwargs):
        if name == "astropy":
            return None
        return real_find_spec(name, *args, **kwargs)

    monkeypatch.setattr(importlib.util, "find_spec", fake_find_spec)
    # monkeypatch restores the real module (a LazyImporter) afterwards,
    # and removes any partial entry left by the failed import.
    monkeypatch.delitem(sys.modules, "quasar_typing.astropy", raising=False)

    with pytest.raises(ImportError, match="requires astropy"):
        importlib.import_module("quasar_typing.astropy")

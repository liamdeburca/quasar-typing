"""
Guard the lazy-import contract of the quasar_typing package.

Every subpackage defers its heavy third-party dependency until a value is
actually validated, so that importing an annotation costs nothing. These
tests run each import in a fresh subprocess, because ``sys.modules`` is
process-global and an earlier test would otherwise mask a regression.

A failure here means some module regained an eager top-level import of a
heavy dependency.
"""

import os
import subprocess
import sys
from importlib.util import find_spec

import pytest

# (module to import, dependency that must NOT be imported as a result)
IMPORT_CASES = [
    ("quasar_typing", "numpy"),
    ("quasar_typing", "scipy"),
    ("quasar_typing", "astropy"),
    ("quasar_typing", "pandas"),
    ("quasar_typing.errors", "numpy"),
    ("quasar_typing.numpy", "numpy"),
    ("quasar_typing.numpy.array", "numpy"),
    ("quasar_typing.numpy.array_types", "numpy"),
    ("quasar_typing.numpy.coords_tuple", "numpy"),
    ("quasar_typing.numpy.coords_tuple", "astropy"),
    ("quasar_typing.numpy.random", "numpy"),
    ("quasar_typing.numpy.validators", "numpy"),
    ("quasar_typing.scipy", "scipy"),
    ("quasar_typing.scipy", "numpy"),
    ("quasar_typing.scipy.sparse", "scipy"),
    ("quasar_typing.scipy.stats", "scipy"),
    ("quasar_typing.scipy.optimize", "scipy"),
    ("quasar_typing.astropy", "astropy"),
    ("quasar_typing.astropy", "numpy"),
    ("quasar_typing.astropy.units", "astropy"),
    ("quasar_typing.astropy.table", "astropy"),
    ("quasar_typing.astropy.fits", "astropy"),
    ("quasar_typing.astropy.coordinates", "astropy"),
    ("quasar_typing.astropy.modeling", "astropy"),
    ("quasar_typing.astropy.cosmology", "astropy"),
    ("quasar_typing.pandas", "pandas"),
    ("quasar_typing.matplotlib", "matplotlib"),
    ("quasar_typing.pathlib", "numpy"),
    ("quasar_typing.literals", "numpy"),
    ("quasar_typing.string_selections", "numpy"),
]


def _package_under_test() -> str:
    """Return the path of the quasar_typing actually being imported."""
    import quasar_typing

    return quasar_typing.__file__ or "<unknown>"


def _run(code: str) -> str:
    """
    Execute `code` in a fresh interpreter and return its stdout.

    Parameters
    ----------
    code : str
        Source to run. It should print the result being asserted on.

    Returns
    -------
    str
        Stripped stdout of the subprocess.

    Raises
    ------
    AssertionError
        If the subprocess exits non-zero.
    """
    # Hand the child this process's import path, so the test works
    # whether the package is installed, on PYTHONPATH, or injected into
    # sys.path by pytest's rootdir handling.
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(p for p in sys.path if p)

    proc = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        timeout=120,
        env=env,
        check=False,
    )
    assert proc.returncode == 0, (
        f"subprocess failed:\n{proc.stdout}\n{proc.stderr}"
    )
    return proc.stdout.strip()


@pytest.mark.parametrize(("module", "dep"), IMPORT_CASES)
def test_import_does_not_load_dependency(module, dep):
    """Importing `module` must not pull `dep` into sys.modules."""
    if find_spec(dep) is None:
        pytest.skip(f"{dep} is not installed")

    loaded = _run(
        "import sys\n"
        f"import {module}\n"
        f"print({dep!r} in sys.modules)\n"
    )
    assert loaded == "False", (
        f"importing {module} eagerly imported {dep}; a top-level "
        f"`import {dep}` has crept back in.\n"
        f"Package under test: {_package_under_test()}\n"
        "(If that path is in site-packages rather than this repo's src/, "
        "you are testing a stale non-editable install -- run with "
        "PYTHONPATH=src, as tox does, or pip install -e .)"
    )


# Resolving an exported name must also stay cheap: the lazy subpackages
# hand back marker classes whose validators import the dependency only
# when a value is validated.
#
# quasar_typing.scipy is excluded for numpy because OptimizeResultType
# carries an @validate_call __init__, whose pydantic schema is built at
# class-definition time and resolves FloatVector/FloatMatrix. See
# test_optimize_result_type_is_the_known_numpy_exception below.
RESOLVE_CASES = [
    ("quasar_typing.numpy", "numpy"),
    ("quasar_typing.scipy", "scipy"),
    ("quasar_typing.astropy", "astropy"),
    ("quasar_typing.astropy", "numpy"),
    ("quasar_typing.pathlib", "numpy"),
]


@pytest.mark.parametrize(("module", "dep"), RESOLVE_CASES)
def test_resolving_every_name_does_not_load_dependency(module, dep):
    """Touching every exported name must not pull `dep` into sys.modules."""
    if find_spec(dep) is None:
        pytest.skip(f"{dep} is not installed")

    loaded = _run(
        "import sys\n"
        f"import {module} as m\n"
        "import ast, pathlib\n"
        "src = pathlib.Path(m.__file__).read_text()\n"
        "names = []\n"
        "for node in ast.walk(ast.parse(src)):\n"
        "    t = node.target if isinstance(node, ast.AnnAssign) else None\n"
        "    if t is not None and getattr(t, 'id', None) =="
        " '_import_structure':\n"
        "        for v in node.value.values:\n"
        "            names += [e.value for e in v.elts]\n"
        "assert names, 'no _import_structure found'\n"
        "for n in names:\n"
        "    if n == 'OptimizeResultType':\n"
        "        continue\n"
        "    getattr(m, n)\n"
        f"print({dep!r} in sys.modules)\n"
    )
    assert loaded == "False", (
        f"resolving the exported names of {module} imported {dep}.\n"
        f"Package under test: {_package_under_test()}"
    )


def test_optimize_result_type_is_the_known_numpy_exception():
    """
    Document that OptimizeResultType still imports numpy on access.

    Its ``__init__`` is decorated with ``@validate_call``, and pydantic
    builds that schema when the class is defined, which resolves the
    ``FloatVector``/``FloatMatrix`` annotations and therefore imports
    numpy. scipy, which used to be imported too, is now deferred.

    If this ever starts reporting ``numpy=False``, the deferral was
    improved and ``RESOLVE_CASES`` above should gain
    ``("quasar_typing.scipy", "numpy")``.
    """
    if find_spec("numpy") is None:
        pytest.skip("numpy is not installed")

    out = _run(
        "import sys\n"
        "import quasar_typing.scipy as s\n"
        "_ = s.OptimizeResultType\n"
        "print('numpy=%s scipy=%s' % ("
        "'numpy' in sys.modules, 'scipy' in sys.modules))\n"
    )
    assert out == "numpy=True scipy=False", out


def test_validation_imports_the_dependency_on_demand():
    """The dependency must load when a value is finally validated."""
    if find_spec("numpy") is None:
        pytest.skip("numpy is not installed")

    out = _run(
        "import sys\n"
        "from pydantic import TypeAdapter\n"
        "import quasar_typing.numpy as n\n"
        "T = n.FloatVector\n"
        "before = 'numpy' in sys.modules\n"
        "TypeAdapter(T).validate_python([1.0, 2.0])\n"
        "print('%s %s' % (before, 'numpy' in sys.modules))\n"
    )
    assert out == "False True", out


# (module, dependency its guard checks for)
GUARD_CASES = [
    ("quasar_typing.numpy", "numpy"),
    ("quasar_typing.scipy", "scipy"),
    ("quasar_typing.astropy", "astropy"),
    ("quasar_typing.pandas", "pandas"),
    ("quasar_typing.h5py", "h5py"),
    ("quasar_typing.matplotlib", "matplotlib"),
    ("quasar_typing.emcee", "emcee"),
    ("quasar_typing.dynesty", "dynesty"),
    ("quasar_typing.cachetools", "cachetools"),
]


@pytest.mark.parametrize(("module", "dep"), GUARD_CASES)
def test_missing_dependency_raises_import_error(module, dep):
    """
    Each subpackage fails fast with ImportError when its dep is absent.

    The guard uses find_spec rather than importing the dependency, so it
    is simulated here by making find_spec report the dependency missing.
    """
    out = _run(
        "import importlib.util as iu\n"
        "_real = iu.find_spec\n"
        f"iu.find_spec = lambda n, *a, **k: None if n == {dep!r}"
        " else _real(n, *a, **k)\n"
        "try:\n"
        f"    import {module}\n"
        "    print('NO-ERROR')\n"
        "except ImportError as exc:\n"
        "    print('ImportError:%s' % exc)\n"
    )
    assert out.startswith("ImportError:"), out
    assert dep in out, out

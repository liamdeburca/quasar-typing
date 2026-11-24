#!/usr/bin/env python3
"""
Measure the import cost of every public type in quasar_typing.

The package defers its heavy third-party dependencies (numpy, scipy,
astropy, pandas, ...) so that importing an annotation costs nothing and
the dependency loads only when a value is validated. This script
quantifies that, name by name.

Public names are discovered statically, by parsing each module for its
``_import_structure`` dict (the lazy re-export map used by the
subpackages) and its ``__all__`` list. Nothing is imported during
discovery, so the inventory itself is free.

Each name is then measured in a *fresh subprocess*, because
``sys.modules`` is process-global: once one name has pulled numpy in,
every later name in the same process would look free. Three phases are
timed separately, which is what makes the deferral visible:

1. ``import <module>``        -- the containing package
2. ``getattr(module, name)``  -- resolving the name, which triggers the
                                 lazy submodule import
3. ``TypeAdapter(obj)``       -- building the pydantic schema, which is
                                 usually where the heavy dependency
                                 finally loads

After each phase the script records which heavy dependencies are present
in ``sys.modules``, so a name that loads numpy merely to be *referenced*
stands out from one that loads it only when a schema is built.

Examples
--------
Run the full sweep, three repeats per name, taking the best time::

    python .scripts/import_times.py

Only the numpy subpackage, with every name listed::

    python .scripts/import_times.py --module quasar_typing.numpy --top 0

Machine-readable output for diffing between branches::

    python .scripts/import_times.py --json > before.json

Notes
-----
Run this against the source tree you mean to measure. With a
non-editable install, ``import quasar_typing`` resolves to the copy in
site-packages, so prefer ``PYTHONPATH=src`` (as tox sets) or an editable
install. The script prints which copy it measured.
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import pathlib
import subprocess
import sys
from dataclasses import dataclass, field

HEAVY_DEPS = (
    "numpy",
    "scipy",
    "pandas",
    "astropy",
    "h5py",
    "emcee",
    "dynesty",
    "cachetools",
)

# Phase-3 schema building needs pydantic; everything else is stdlib.
CHILD_TEMPLATE = """\
import json, sys, time

HEAVY = {heavy!r}


def loaded():
    return sorted(d for d in HEAVY if d in sys.modules)


out = {{}}
t = time.perf_counter()
import {module} as _m
out["import_ms"] = (time.perf_counter() - t) * 1000
out["after_import"] = loaded()

t = time.perf_counter()
_obj = getattr(_m, {name!r})
out["access_ms"] = (time.perf_counter() - t) * 1000
out["after_access"] = loaded()

try:
    from pydantic import TypeAdapter

    t = time.perf_counter()
    TypeAdapter(_obj)
    out["schema_ms"] = (time.perf_counter() - t) * 1000
    out["schema_ok"] = True
except Exception as exc:
    out["schema_ms"] = None
    out["schema_ok"] = False
    out["schema_error"] = type(exc).__name__
out["after_schema"] = loaded()

print(json.dumps(out))
"""


@dataclass
class Result:
    """Timings and dependency footprint for one public name."""

    module: str
    name: str
    import_ms: float | None = None
    access_ms: float | None = None
    schema_ms: float | None = None
    after_import: list[str] = field(default_factory=list)
    after_access: list[str] = field(default_factory=list)
    after_schema: list[str] = field(default_factory=list)
    schema_ok: bool = False
    schema_error: str | None = None
    skipped: str | None = None

    @property
    def total_ms(self) -> float:
        """Combined cost of importing, accessing and schema-building."""
        return sum(
            v or 0.0 for v in (self.import_ms, self.access_ms, self.schema_ms)
        )

    @property
    def deps_on_access(self) -> list[str]:
        """Heavy dependencies loaded merely by referencing the name."""
        return self.after_access

    @property
    def deps_added_by_schema(self) -> list[str]:
        """Heavy dependencies that only appear once a schema is built."""
        return [d for d in self.after_schema if d not in self.after_access]


def discover(src: pathlib.Path) -> list[tuple[str, str]]:
    """
    Find every public (module, name) pair without importing anything.

    A module exposing ``_import_structure`` is a lazy re-exporting
    package: its names are reached through the package itself, and the
    submodules it names are skipped so each name is measured once, by
    the path callers actually use.

    A module declaring neither ``_import_structure`` nor ``__all__``
    falls back to its top-level public class definitions, so modules
    like ``quasar_typing.errors`` are still covered rather than
    silently omitted.

    Parameters
    ----------
    src : pathlib.Path
        The ``src`` directory containing the ``quasar_typing`` package.

    Returns
    -------
    list of (str, str)
        Importable module path and public attribute name, sorted.
    """
    root = src / "quasar_typing"
    structures: dict[str, dict[str, list[str]]] = {}
    alls: dict[str, list[str]] = {}
    classes: dict[str, list[str]] = {}

    for path in sorted(root.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        rel = path.relative_to(src).with_suffix("")
        parts = list(rel.parts)
        if parts[-1] == "__init__":
            parts.pop()
        dotted = ".".join(parts)

        tree = ast.parse(path.read_text())
        classes[dotted] = [
            node.name
            for node in tree.body
            if isinstance(node, ast.ClassDef)
            and not node.name.startswith("_")
        ]
        for node in ast.walk(tree):
            if isinstance(node, ast.AnnAssign):
                target = node.target
            elif isinstance(node, ast.Assign) and node.targets:
                target = node.targets[0]
            else:
                continue
            ident = getattr(target, "id", None)

            if ident == "_import_structure" and isinstance(
                node.value, ast.Dict
            ):
                structures[dotted] = {
                    key.value: [e.value for e in val.elts]
                    for key, val in zip(node.value.keys, node.value.values)
                }
            elif ident == "__all__" and isinstance(
                node.value, (ast.List, ast.Tuple)
            ):
                alls[dotted] = [
                    e.value
                    for e in node.value.elts
                    if isinstance(e, ast.Constant)
                ]

    # Submodules reachable through a parent's lazy re-export map are
    # measured via the parent, not directly.
    covered: set[str] = set()
    for pkg, mapping in structures.items():
        for submodule in mapping:
            covered.add(f"{pkg}.{submodule}")

    pairs: set[tuple[str, str]] = set()
    for pkg, mapping in structures.items():
        for names in mapping.values():
            for name in names:
                pairs.add((pkg, name))
    for module, names in alls.items():
        if module in covered:
            continue
        for name in names:
            pairs.add((module, name))
    for module, names in classes.items():
        if module in covered or module in structures or module in alls:
            continue
        for name in names:
            pairs.add((module, name))

    return sorted(pairs)


def measure(
    module: str,
    name: str,
    repeat: int,
    env: dict[str, str],
) -> Result:
    """
    Time one public name in fresh subprocesses, keeping the best run.

    Parameters
    ----------
    module : str
        Importable module path, e.g. ``"quasar_typing.numpy"``.
    name : str
        Public attribute to resolve, e.g. ``"FloatVector"``.
    repeat : int
        How many subprocesses to run; the fastest is reported, which
        filters out scheduler noise.
    env : dict of str
        Environment for the child, carrying the import path.

    Returns
    -------
    Result
        Timings, or a populated ``skipped`` field if the module could
        not be imported at all (typically an absent optional
        dependency).
    """
    code = CHILD_TEMPLATE.format(heavy=HEAVY_DEPS, module=module, name=name)
    best: Result | None = None

    for _ in range(repeat):
        proc = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=300,
            env=env,
            check=False,
        )
        if proc.returncode != 0:
            reason = (proc.stderr or "").strip().splitlines()
            return Result(
                module=module,
                name=name,
                skipped=reason[-1] if reason else "failed",
            )
        payload = json.loads(proc.stdout)
        candidate = Result(module=module, name=name, **payload)
        if best is None or candidate.total_ms < best.total_ms:
            best = candidate

    assert best is not None
    return best


def _fmt(value: float | None) -> str:
    """Render a millisecond value, or a dash when unavailable."""
    return "-" if value is None else f"{value:7.1f}"


def report(results: list[Result], top: int) -> None:
    """
    Print the per-module table and the summary.

    Parameters
    ----------
    results : list of Result
        Measurements to display.
    top : int
        Show only the `top` slowest names per module; 0 shows all.
    """
    measured = [r for r in results if r.skipped is None]
    skipped = [r for r in results if r.skipped is not None]

    by_module: dict[str, list[Result]] = {}
    for item in measured:
        by_module.setdefault(item.module, []).append(item)

    print(f"{len(measured)} public names measured", end="")
    if skipped:
        print(f", {len(skipped)} skipped", end="")
    print("\n")

    header = (
        f"  {'name':30s} {'import':>8s} {'access':>8s} "
        f"{'schema':>8s} {'total':>8s}  deps"
    )
    for module in sorted(by_module):
        rows = sorted(
            by_module[module], key=lambda r: r.total_ms, reverse=True
        )
        shown = rows if top <= 0 else rows[:top]
        print(f"{module}  ({len(rows)} names)")
        print(header)
        for row in shown:
            on_access = ",".join(row.deps_on_access) or "-"
            by_schema = ",".join(row.deps_added_by_schema) or "-"
            note = f"access:{on_access}  schema:+{by_schema}"
            if not row.schema_ok:
                note += f"  [no schema: {row.schema_error}]"
            print(
                f"  {row.name:30s} {_fmt(row.import_ms)} "
                f"{_fmt(row.access_ms)} {_fmt(row.schema_ms)} "
                f"{_fmt(row.total_ms)}  {note}"
            )
        if top > 0 and len(rows) > top:
            print(f"  ... {len(rows) - top} more (use --top 0 to see all)")
        print()

    eager = [r for r in measured if r.deps_on_access]
    print("summary")
    print(f"  names whose mere reference loads a heavy dep: {len(eager)}")
    for row in sorted(eager, key=lambda r: r.total_ms, reverse=True):
        print(
            f"    {row.module}.{row.name} -> "
            f"{','.join(row.deps_on_access)}"
        )
    if not eager:
        print("    none -- every name is free to reference")

    no_schema = [r for r in measured if not r.schema_ok]
    if no_schema:
        print(f"  names with no pydantic schema: {len(no_schema)}")
        for row in no_schema:
            print(f"    {row.module}.{row.name} ({row.schema_error})")

    if measured:
        slowest = max(measured, key=lambda r: r.total_ms)
        print(
            f"  slowest overall: {slowest.module}.{slowest.name} "
            f"at {slowest.total_ms:.1f} ms"
        )
    if skipped:
        print(f"  skipped {len(skipped)}:")
        for row in skipped:
            print(f"    {row.module}.{row.name}: {row.skipped}")


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, run the sweep and print the report."""
    here = pathlib.Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--src",
        type=pathlib.Path,
        default=here / "src",
        help="source directory holding quasar_typing (default: ../src)",
    )
    parser.add_argument(
        "--module",
        action="append",
        default=None,
        help="restrict to this module path; repeatable",
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=3,
        help="subprocesses per name, best time wins (default: 3)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=8,
        help="slowest N names per module, 0 for all (default: 8)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit raw measurements as JSON instead of a table",
    )
    args = parser.parse_args(argv)

    if not (args.src / "quasar_typing").is_dir():
        parser.error(f"no quasar_typing package under {args.src}")

    pairs = discover(args.src)
    if args.module:
        wanted = set(args.module)
        pairs = [p for p in pairs if p[0] in wanted]
    if not pairs:
        parser.error("no public names matched")

    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        [str(args.src), *(p for p in sys.path if p)]
    )

    if not args.json:
        probe = subprocess.run(
            [
                sys.executable,
                "-c",
                "import quasar_typing; print(quasar_typing.__file__)",
            ],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        print(f"measuring: {probe.stdout.strip() or '<import failed>'}")
        print(f"repeat={args.repeat}, {len(pairs)} names\n")

    results = [
        measure(module, name, args.repeat, env) for module, name in pairs
    ]

    if args.json:
        print(
            json.dumps(
                [
                    {
                        "module": r.module,
                        "name": r.name,
                        "import_ms": r.import_ms,
                        "access_ms": r.access_ms,
                        "schema_ms": r.schema_ms,
                        "total_ms": r.total_ms,
                        "deps_on_access": r.deps_on_access,
                        "deps_added_by_schema": r.deps_added_by_schema,
                        "schema_ok": r.schema_ok,
                        "skipped": r.skipped,
                    }
                    for r in results
                ],
                indent=2,
            )
        )
    else:
        report(results, args.top)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

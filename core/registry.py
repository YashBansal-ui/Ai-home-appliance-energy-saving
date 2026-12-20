"""
Finds analysis functions for the Analysis Lab page.

Any public function whose FIRST parameter is called `data` in the packages below is listed.
Add your own by dropping a .py file into my_functions/ (see my_functions/example_functions.py).
"""
from __future__ import annotations
import importlib
import inspect
import pkgutil
import sys
import numpy as np
import pandas as pd

PACKAGES = ["analysis", "my_functions"]          # folders that are scanned
HIDE = {"get_appliance_columns"}                 # helpers that are not useful as results

REGISTRY: dict = {}


def discover() -> dict:
    """(Re)scan the packages. Safe to call repeatedly (used by the 'Rescan' button)."""
    importlib.invalidate_caches()
    REGISTRY.clear()
    for pkg_name in PACKAGES:
        pkg = importlib.import_module(pkg_name)
        for m in sorted(pkgutil.iter_modules(pkg.__path__), key=lambda x: x.name):
            modname = f"{pkg_name}.{m.name}"
            try:
                mod = importlib.reload(sys.modules[modname]) if modname in sys.modules else importlib.import_module(modname)
            except Exception as ex:               # a broken file must not break the website
                REGISTRY[f"⚠ {modname}"] = _broken(ex)
                continue
            mod.__dict__.setdefault("pd", pd)     # in case you forget the imports
            mod.__dict__.setdefault("np", np)
            for fname, fn in inspect.getmembers(mod, inspect.isfunction):
                if fn.__module__ != modname or fname.startswith("_") or fname in HIDE:
                    continue
                params = list(inspect.signature(fn).parameters)
                if params and params[0] == "data":
                    REGISTRY[f"{fname}   ({pkg_name})"] = fn
    return REGISTRY


def _broken(ex):
    def f(data=None):
        raise ex
    return f


discover()

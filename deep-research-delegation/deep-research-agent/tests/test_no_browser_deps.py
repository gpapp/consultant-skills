"""Guard: importing deepresearch must not pull in the removed browser stack."""

import importlib
import pkgutil
import sys

import deepresearch


def test_importing_deepresearch_does_not_import_browser_deps():
    forbidden = {"playwright", "bs4", "lxml", "markdownify"}
    before = set(sys.modules)
    for info in pkgutil.walk_packages(deepresearch.__path__, prefix="deepresearch."):
        importlib.import_module(info.name)
    newly_imported = set(sys.modules) - before
    offenders = sorted({m for m in newly_imported if m.split(".")[0] in forbidden})
    assert not offenders, f"importing deepresearch pulled in forbidden modules: {offenders}"
"""Smoke test: mọi module của gói đều import được."""

import importlib

import pytest

MODULES = ["params", "instance", "model", "split", "evaluate", "simulation", "ga"]


@pytest.mark.parametrize("name", MODULES)
def test_import(name: str) -> None:
    importlib.import_module(f"uavaoi.{name}")

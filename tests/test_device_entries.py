"""Regression tests for old and current Home Assistant registry semantics."""

import unittest
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

MODULE = Path(__file__).resolve().parents[1] / "custom_components" / "listing_homeassistant"
iter_devices = run_path(str(MODULE / "device_entries.py"))["iter_devices"]


class ModernRegistry:
    def __init__(self, items):
        self.items = items

    def __iter__(self):
        return iter(self.items)

    def values(self):
        raise AssertionError("Using deprecated mapping API")


class DeviceEntriesTest(unittest.TestCase):
    def test_modern_and_legacy(self):
        entries = [SimpleNamespace(id="a"), SimpleNamespace(id="b")]
        for registry in (ModernRegistry(entries), {e.id: e for e in entries}):
            self.assertEqual(list(iter_devices(registry)), entries)

    def test_empty(self):
        for registry in (ModernRegistry([]), {}):
            self.assertEqual(list(iter_devices(registry)), [])

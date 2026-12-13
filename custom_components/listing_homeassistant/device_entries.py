"""Iterate Home Assistant device registries across supported releases."""

from collections.abc import Iterable, Iterator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.helpers.device_registry import DeviceEntry


def iter_devices(devices: Iterable) -> Iterator["DeviceEntry"]:
    """Yield entries without using deprecated mapping methods on modern HA."""
    for entry in devices:
        if isinstance(entry, str):
            # Legacy registries iterate over IDs and expose entries as values.
            yield from devices.values()
            return
        yield entry

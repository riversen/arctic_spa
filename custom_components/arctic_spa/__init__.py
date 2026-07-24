"""The Arctic Spa integration."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, Platform, EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant, Event
from homeassistant.exceptions import ConfigEntryNotReady

from .coordinator import ArcticSpaCoordinator
from .spa_client import ArcticSpaClient

_LOGGER = logging.getLogger(__name__)

# The coordinator lives on entry.runtime_data; this alias documents that.
ArcticSpaConfigEntry = ConfigEntry

PLATFORMS: list[Platform] = [
    Platform.CLIMATE,
    Platform.SENSOR,
    Platform.BINARY_SENSOR,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.LIGHT,
    Platform.NUMBER,
    Platform.BUTTON,
    Platform.DATE,
]


async def async_setup_entry(hass: HomeAssistant, entry: ArcticSpaConfigEntry) -> bool:
    host = entry.data[CONF_HOST]
    client = ArcticSpaClient(host)

    if not await client.async_start():
        # Tidy up the client's background task and session, then let HA retry
        # setup with backoff rather than leaving the integration dead.
        await client.async_stop()
        raise ConfigEntryNotReady(f"Cannot connect to Arctic Spa at {host}")

    coordinator = ArcticSpaCoordinator(hass, client, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator

    async def _async_shutdown(event: Event) -> None:
        await coordinator.async_shutdown()

    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _async_shutdown)
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ArcticSpaConfigEntry) -> bool:
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.async_shutdown()
    return unload_ok

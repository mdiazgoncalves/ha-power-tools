"""HA Power Tools."""

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry
from homeassistant.helpers.event import async_track_time_interval

from .const import MODE, REPORT
from .repairs import reconcile

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Apply configured acknowledgement policy and track future repairs."""
    last_error = False

    @callback
    def apply(_now=None) -> None:
        nonlocal last_error
        try:
            reconcile(issue_registry.async_get(hass), entry.options, HA_VERSION)
        except (AttributeError, KeyError, RuntimeError, TypeError, ValueError):
            if not last_error:
                _LOGGER.exception("Could not reconcile administrative repairs")
            last_error = True
        else:
            last_error = False

    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    if entry.options.get(MODE, REPORT) != REPORT:
        apply()
        entry.async_on_unload(
            async_track_time_interval(hass, apply, timedelta(minutes=5))
        )
    return True


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the integration to apply options and cancel old callbacks."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Home Assistant invokes registered unload callbacks."""
    return True

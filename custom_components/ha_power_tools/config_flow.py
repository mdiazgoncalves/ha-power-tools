"""Config and options flows for HA Power Tools."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

from .const import DOMAIN, MODE, MODES, OPTION_IDS, REPORT, DISMISS, RESTORE


class PowerToolsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up a single local integration instance."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Install without changing system settings."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            return self.async_create_entry(
                title="HA Power Tools",
                data={},
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({}),
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Expose the available administrative tools."""
        return PowerToolsOptionsFlow()


class PowerToolsOptionsFlow(config_entries.OptionsFlow):
    """Configure independent administrative tools."""

    async def async_step_init(self, user_input=None):
        """Display the available tools."""
        return self.async_show_menu(
            step_id="init",
            menu_options=[
                "administrative_warnings",
            ],
        )

    async def async_step_administrative_warnings(self, user_input=None):
        """Select the administrative warning mode."""
        current_mode = self.config_entry.options.get(MODE, REPORT)

        return self.async_show_menu(
            step_id="administrative_warnings",
            menu_options=list(MODES),
            description_placeholders={
                "current_mode": current_mode.capitalize(),
            },
        )

    async def async_step_report(self, user_input=None):
        """Configure report-only mode."""
        return self._warning_options(REPORT, user_input)

    async def async_step_dismiss(self, user_input=None):
        """Configure warning acknowledgement."""
        return self._warning_options(DISMISS, user_input)

    async def async_step_restore(self, user_input=None):
        """Configure warning restoration."""
        return self._warning_options(RESTORE, user_input)

    def _warning_options(self, mode, user_input=None):
        """Configure selected warnings for the chosen mode."""
        options = self.config_entry.options

        if user_input is not None:
            return self.async_create_entry(
                title="",
                data={
                    **options,
                    **user_input,
                    MODE: mode,
                },
            )

        fields = {
            vol.Required(key, default=options.get(key, False)): bool
            for key in OPTION_IDS
        }

        return self.async_show_form(
            step_id=mode,
            data_schema=vol.Schema(fields),
        )

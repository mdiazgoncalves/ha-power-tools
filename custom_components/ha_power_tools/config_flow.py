"""Config and options flows for HA Power Tools."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import DOMAIN, MODE, MODES, OPTION_IDS, REPORT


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
    """Configure independent administrative tools in one form."""

    async def async_step_init(self, user_input=None):
        """Show compact administrative tool settings."""
        options = self.config_entry.options

        if user_input is not None:
            warnings = user_input["administrative_warnings"]
            selected = set(warnings["warnings"])

            return self.async_create_entry(
                title="",
                data={
                    **options,
                    MODE: warnings[MODE],
                    **{key: key in selected for key in OPTION_IDS},
                },
            )

        mode = options.get(MODE, REPORT)

        warning_choices = [
            {"value": "unsupported_os", "label": "Unsupported operating system"},
            {"value": "unsupported_software", "label": "Unsupported software"},
        ]

        mode_choices = [
            {"value": "report", "label": "Leave unchanged"},
            {"value": "dismiss", "label": "Dismiss (hide from Repairs)"},
            {"value": "restore", "label": "Restore (show in Repairs)"},
        ]

        fields = {
            vol.Required(
                "warnings",
                default=[
                    key for key in OPTION_IDS
                    if options.get(key) is True
                ],
            ): SelectSelector(
                SelectSelectorConfig(
                    options=warning_choices,
                    multiple=True,
                    mode=SelectSelectorMode.DROPDOWN,
                    translation_key="warning_types",
                )
            ),
            vol.Required(
                MODE,
                default=mode if mode in MODES else REPORT,
            ): SelectSelector(
                SelectSelectorConfig(
                    options=mode_choices,
                    mode=SelectSelectorMode.DROPDOWN,
                    translation_key="warning_mode",
                )
            ),
        }

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required("administrative_warnings"): section(
                    vol.Schema(fields),
                    {"collapsed": False},
                ),
            }),
        )

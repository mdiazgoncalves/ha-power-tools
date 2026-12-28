"""Config and options flows for HA Power Tools."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

from .const import DOMAIN, MODE, MODES, OPTION_IDS, REPORT


class PowerToolsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Set up a single local integration instance."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Install in read-only mode."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="HA Power Tools", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Expose warning acknowledgement options."""
        return PowerToolsOptionsFlow()


class PowerToolsOptionsFlow(config_entries.OptionsFlow):
    """Configure the narrowly scoped repair acknowledgement."""

    async def async_step_init(self, user_input=None):
        """Select warnings and the action to apply."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        options = self.config_entry.options
        fields = {vol.Required(MODE, default=options.get(MODE, REPORT)): vol.In(MODES)}
        fields.update({
            vol.Required(key, default=options.get(key, False)): bool
            for key in OPTION_IDS
        })
        return self.async_show_form(step_id="init", data_schema=vol.Schema(fields))

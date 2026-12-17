"""Seletor do celular a procurar."""
from homeassistant.components.select import SelectEntity
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.restore_state import RestoreEntity

from .button import hub_device
from .const import DOMAIN, HUB, SIGNAL_PHONES


async def async_setup_entry(hass, entry, async_add_entities):
    if hass.data[DOMAIN][entry.entry_id].is_hub:
        async_add_entities([PhoneSelect(hass)])


class PhoneSelect(SelectEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_name = "Celular"
    _attr_icon = "mdi:cellphone-search"

    def __init__(self, hass) -> None:
        self.hass = hass
        self._attr_unique_id = f"{DOMAIN}_hub_select"
        self._attr_device_info = hub_device()

    def _titulos(self) -> list[str]:
        d = self.hass.data[DOMAIN]
        return sorted(p.entry.title for k, p in d.items() if k not in (HUB, "alvo"))

    async def async_added_to_hass(self) -> None:
        old = await self.async_get_last_state()
        if old and old.state in self._titulos():
            self.hass.data[DOMAIN]["alvo"] = old.state
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_PHONES, self.async_write_ha_state))
        self.hass.data[DOMAIN].setdefault("alvo", (self._titulos() or [None])[0])

    @property
    def options(self) -> list[str]:
        return self._titulos()

    @property
    def current_option(self):
        alvo = self.hass.data[DOMAIN].get("alvo")
        return alvo if alvo in self._titulos() else (self._titulos() or [None])[0]

    async def async_select_option(self, option: str) -> None:
        self.hass.data[DOMAIN]["alvo"] = option
        self.async_write_ha_state()

"""Botões tocar/parar."""
from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.entity import DeviceInfo

from .const import DOMAIN, HUB


async def async_setup_entry(hass, entry, async_add_entities):
    phone = hass.data[DOMAIN][entry.entry_id]
    ents = [FindButton(phone, True), FindButton(phone, False)]
    if phone.is_hub:
        ents += [SelectedButton(hass, True), SelectedButton(hass, False)]
    async_add_entities(ents)


class FindButton(ButtonEntity):
    _attr_has_entity_name = True

    def __init__(self, phone, ring: bool) -> None:
        self.phone, self._ring = phone, ring
        e = phone.entry
        self._attr_unique_id = f"{e.entry_id}_{'ring' if ring else 'stop'}"
        self._attr_name = "Tocar" if ring else "Parar"
        self._attr_icon = "mdi:cellphone-sound" if ring else "mdi:cellphone-off"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, e.entry_id)}, name=e.title)

    async def async_press(self) -> None:
        self.phone.ring() if self._ring else self.phone.stop()


def hub_device() -> DeviceInfo:
    return DeviceInfo(identifiers={(DOMAIN, "hub")}, name="Achar Celular")


class SelectedButton(ButtonEntity):
    """Toca/para o celular escolhido no seletor."""
    _attr_has_entity_name = True

    def __init__(self, hass, ring: bool) -> None:
        self.hass, self._ring = hass, ring
        self._attr_unique_id = f"{DOMAIN}_hub_{'ring' if ring else 'stop'}"
        self._attr_name = "Tocar" if ring else "Parar"
        self._attr_icon = "mdi:cellphone-sound" if ring else "mdi:cellphone-off"
        self._attr_device_info = hub_device()

    async def async_press(self) -> None:
        data = self.hass.data[DOMAIN]
        phones = [p for k, p in data.items() if k not in (HUB, "alvo")]
        alvo = data.get("alvo") or (phones[0].entry.title if phones else None)
        for phone in phones:
            if not self._ring:
                phone.stop()
            elif phone.entry.title == alvo:
                phone.ring()

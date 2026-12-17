"""Sensores de sinal e proximidade."""
import time

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval
from datetime import timedelta

from .const import CONF_UUID, DOMAIN, LEVELS

SUMIU_APOS = 60  # s sem ouvir o sinal => "Fora de alcance"


async def async_setup_entry(hass, entry, async_add_entities):
    phone = hass.data[DOMAIN][entry.entry_id]
    if entry.data.get(CONF_UUID):
        async_add_entities([RssiSensor(phone), ProximitySensor(phone)])


class _Base(SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, phone, key: str, name: str) -> None:
        self.phone = phone
        e = phone.entry
        self._attr_unique_id = f"{e.entry_id}_{key}"
        self._attr_name = name
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, e.entry_id)}, name=e.title)

    async def async_added_to_hass(self) -> None:
        self.phone.listeners.append(self.async_write_ha_state)
        self.async_on_remove(lambda: self.phone.listeners.remove(self.async_write_ha_state))
        self.async_on_remove(async_track_time_interval(
            self.hass, lambda _n: self.async_write_ha_state(), timedelta(seconds=10)))

    @property
    def _visto(self) -> bool:
        p = self.phone
        return p.rssi is not None and p.last_seen is not None and time.monotonic() - p.last_seen < SUMIU_APOS


class RssiSensor(_Base):
    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_native_unit_of_measurement = "dBm"

    def __init__(self, phone) -> None:
        super().__init__(phone, "rssi", "Sinal Bluetooth")

    @property
    def native_value(self):
        return self.phone.rssi if self._visto else None


class ProximitySensor(_Base):
    _attr_icon = "mdi:thermometer"

    def __init__(self, phone) -> None:
        super().__init__(phone, "proximidade", "Proximidade")

    @property
    def native_value(self) -> str:
        if not self._visto:
            return "Fora de alcance"
        for limite, nome in LEVELS:
            if self.phone.rssi >= limite:
                return nome
        return "Gelado"

"""Achar Celular: toca o celular e mede a proximidade pelo sinal Bluetooth."""
from __future__ import annotations

import asyncio
import logging
import time

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback

from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import (CONF_NOTIFY, CONF_PLATFORM, CONF_UUID, DOMAIN, HUB, PLATFORMS,
                    RING_INTERVAL, RING_REPEATS, SIGNAL_PHONES)

_LOGGER = logging.getLogger(__name__)
APPLE = 0x004C


class Phone:
    """Estado de um celular acompanhado."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.rssi: int | None = None
        self.last_seen: float | None = None
        self.listeners: list = []
        self._task: asyncio.Task | None = None

    @property
    def ringing(self) -> bool:
        return self._task is not None and not self._task.done()

    @callback
    def _notify_listeners(self) -> None:
        for cb in list(self.listeners):
            cb()

    async def _ring_loop(self) -> None:
        service = self.entry.data[CONF_NOTIFY]
        android = self.entry.data[CONF_PLATFORM] == "android"
        try:
            for _ in range(RING_REPEATS):
                if android:
                    data = {"message": "TTS", "data": {
                        "tts_text": "Estou aqui! Estou aqui!",
                        "media_stream": "alarm_stream_max",
                        "ttl": 0, "priority": "high"}}
                else:
                    data = {"title": "Achar celular", "message": "Estou aqui!",
                            "data": {"push": {"interruption-level": "critical",
                                              "sound": {"name": "default", "critical": 1, "volume": 1.0}}}}
                await self.hass.services.async_call("notify", service, data, blocking=False)
                await asyncio.sleep(RING_INTERVAL)
        finally:
            self._notify_listeners()

    @callback
    def ring(self) -> None:
        self.stop()
        self._task = self.hass.async_create_task(self._ring_loop())
        self._notify_listeners()

    @callback
    def stop(self) -> None:
        if self._task and not self._task.done():
            self._task.cancel()
        self._task = None
        self._notify_listeners()

    @callback
    def on_advert(self, info, _change) -> None:
        uuid = self.entry.data.get(CONF_UUID, "").replace("-", "").lower()
        raw = info.manufacturer_data.get(APPLE)
        if not uuid or not raw or len(raw) < 18 or raw[0] != 0x02 or raw[1] != 0x15:
            return
        if raw[2:18].hex() != uuid:
            return
        self.rssi = info.rssi
        self.last_seen = time.monotonic()
        self._notify_listeners()


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    phone = Phone(hass, entry)
    data = hass.data.setdefault(DOMAIN, {})
    data[entry.entry_id] = phone
    # os controles gerais (seletor + Tocar/Parar) ficam com a primeira entrada carregada
    phone.is_hub = HUB not in data
    if phone.is_hub:
        data[HUB] = entry.entry_id
    if entry.data.get(CONF_UUID):
        entry.async_on_unload(bluetooth.async_register_callback(
            hass, phone.on_advert,
            bluetooth.BluetoothCallbackMatcher(manufacturer_id=APPLE),
            bluetooth.BluetoothScanningMode.ACTIVE))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_dispatcher_send(hass, SIGNAL_PHONES)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    phone: Phone = hass.data[DOMAIN].pop(entry.entry_id)
    phone.stop()
    if hass.data[DOMAIN].get(HUB) == entry.entry_id:
        hass.data[DOMAIN].pop(HUB)
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    async_dispatcher_send(hass, SIGNAL_PHONES)
    return ok

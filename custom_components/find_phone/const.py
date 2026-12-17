"""Constantes do Achar Celular."""
DOMAIN = "find_phone"
CONF_NOTIFY = "notify_service"
CONF_PLATFORM = "platform"
CONF_UUID = "ble_uuid"
PLATFORMS = ["button", "select", "sensor"]
SIGNAL_PHONES = "find_phone_phones_changed"
HUB = "hub"
RING_REPEATS = 6
RING_INTERVAL = 6
# faixas de RSSI (dBm) -> nível de proximidade
LEVELS = [(-55, "Quentíssimo"), (-67, "Quente"), (-78, "Morno"), (-90, "Frio")]

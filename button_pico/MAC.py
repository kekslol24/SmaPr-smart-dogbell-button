import network
import ubinascii

# WLAN-Interface initialisieren
wlan = network.WLAN(network.STA_IF)
wlan.active(True)

# MAC-Adresse abrufen (Rohdaten)
mac_raw = wlan.config('mac')

# In lesbares Hex-Format umwandeln
mac_readable = ubinascii.hexlify(mac_raw, ':').decode()

print(f"Die MAC-Adresse deines Pico W ist: {mac_readable}")
import machine
import time
import network
from umqtt.simple import MQTTClient

# --- KONFIGURATION ---
WIFI_SSID = "Sunrise_4732868" #Dict aus mehreren Netzen der ZHAW
# WIFI_PASS = "th5sQZ7pd6JP"
WIFI_PASS = "npbzuy7jbepynyeR"
MQTT_BROKER = "192.168.1.147"

CLIENT_ID = "PicoDogBell_Keks_01"
TOPIC = b"dogbell/button/press"

# # --- KONFIGURATION_HOTSPOT ---
# WIFI_SSID = "LAPTOP-D2IMLEV3"
# WIFI_PASS = "488-nQ52"
# MQTT_BROKER = "160.85.247.244"
# CLIENT_ID = "PicoDogBell_01"
# TOPIC = b"dogbell/button/press"

# NEU: Die Zugangsdaten aus deiner .env Datei
MQTT_USER = "button"
MQTT_PASS = "button123"
TOPIC = b"dogbell/button/press"  # NEU: Angepasstes Topic

# --- HARDWARE SETUP ---
send_pin = machine.Pin(15, machine.Pin.OUT)
receive_pin = machine.Pin(14, machine.Pin.IN)
led = machine.Pin("LED", machine.Pin.OUT)

# --- FUNKTIONEN ---
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASS)
    print("Verbinde mit WLAN...")
    while not wlan.isconnected():
        time.sleep(1)
    print("WLAN steht! IP:", wlan.ifconfig()[0])

def get_reading():
    send_pin.value(0)
    time.sleep_us(100)
    start = time.ticks_us()
    send_pin.value(1)
    timeout = 0
    while receive_pin.value() == 0 and timeout < 3000:
        timeout += 1
    return time.ticks_diff(time.ticks_us(), start)

# --- START-UP ---
connect_wifi()

print(f"Versuche Broker {MQTT_BROKER} zu erreichen...")
# NEU: Wir übergeben user und password an den MQTTClient
client = MQTTClient(
    client_id=CLIENT_ID, 
    server=MQTT_BROKER, 
    user=MQTT_USER, 
    password=MQTT_PASS,
    port=1883, 
    keepalive=60
)

try:
    client.connect()
    print("ERFOLG: MQTT Broker verbunden!")
except Exception as e:
    print(f"MQTT Verbindung fehlgeschlagen. Fehler: {e}")

# --- KALIBRIERUNG ---
print("System startet... Bitte Box NICHT berühren!")
time.sleep(2)
baseline = sum(get_reading() for _ in range(50)) / 50
print(f"Kalibrierung fertig. Basiswert: {baseline:.2f}")

print("Stabilisierung...")
time.sleep(2)
get_reading()

cooldown_ms = 5000
last_trigger_time = time.ticks_ms()

print("DogBell ist scharf und sendet Signale!")

# --- HAUPTSCHLEIFE ---
while True:
    val = get_reading()
    current_time = time.ticks_ms()
    
    # Empfindlichkeit: 1.2 bedeutet 20% über dem Basiswert
    # Das hilft, damit es durch den Karton besser reagiert.
    is_touched = val > (baseline * 1.5)
    
    if is_touched and (time.ticks_diff(current_time, last_trigger_time) > cooldown_ms):
        print(f"Bling! Berührung durch Karton (Wert: {val})")
        
        led.value(1)
        
        # MQTT Nachricht senden
        try:
            client.publish(TOPIC, b"ON")
            print("MQTT Signal: ON gesendet")
        except:
            print("Fehler beim Senden")
            
        last_trigger_time = current_time
        
        # 5 Sekunden Sperre
        time.sleep(5)
        
        led.value(0)
        
        # Optional: Reset-Signal senden
        try:
            client.publish(TOPIC, b"OFF")
        except:
            pass
            
        print("Bereit für die nächste Berührung...")
    
    time.sleep_ms(5)
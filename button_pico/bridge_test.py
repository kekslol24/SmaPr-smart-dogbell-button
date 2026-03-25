import machine
import time
import network
import urequests # NEU: Für den Web-Aufruf

WIFI_SSID = "LAPTOP-D2IMLEV3"
WIFI_PASS = "488-nQ52"

# Die IP deines Laptops im Hotspot-Netzwerk 
# (Standard bei Windows Mobile Hotspot ist meistens 192.168.137.1)
PC_BRIDGE_URL = "http://192.168.137.2:8080"

# --- HARDWARE SETUP ---
send_pin = machine.Pin(15, machine.Pin.OUT)
receive_pin = machine.Pin(14, machine.Pin.IN)
led = machine.Pin("LED", machine.Pin.OUT)

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WIFI_SSID, WIFI_PASS)
    print("Verbinde mit WLAN...")
    while not wlan.isconnected():
        time.sleep(1)
    print("WLAN steht! IP:", wlan.ifconfig()[0])
    # NEU: Das Gateway ist meistens die IP deines Laptops
    print("Gateway (Laptop IP):", wlan.ifconfig()[2]) 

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

print("System startet... Bitte Box NICHT berühren!")
time.sleep(2)
baseline = sum(get_reading() for _ in range(50)) / 50
print(f"Kalibrierung fertig. Basiswert: {baseline:.2f}")

cooldown_ms = 5000
last_trigger_time = time.ticks_ms()

print("DogBell ist scharf!")

while True:
    val = get_reading()
    current_time = time.ticks_ms()
    
    if val > (baseline * 1.2) and (time.ticks_diff(current_time, last_trigger_time) > cooldown_ms):
        print(f"Bling! Berührung erkannt (Wert: {val})")
        led.value(1)
        
        # --- NEU: Signal an die Laptop-Brücke senden ---
        try:
            print("Sende Signal an Laptop-Brücke...")
            response = urequests.get(PC_BRIDGE_URL)
            response.close() # Wichtig, um Speicher freizugeben
            print("Laptop hat Signal empfangen!")
        except Exception as e:
            print(f"Konnte Laptop nicht erreichen: {e}")
            
        last_trigger_time = current_time
        time.sleep(5)
        led.value(0)
        print("Bereit...")
        
    time.sleep_ms(5)
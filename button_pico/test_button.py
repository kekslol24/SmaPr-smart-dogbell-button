import machine
import time

# --- HARDWARE SETUP ---
# Sende-Pin (GP15) und Empfangs-Pin (GP14)
# --- HARDWARE SETUP NEU ---
send_pin = machine.Pin(15, machine.Pin.OUT)    # Schickt den Strom
receive_pin = machine.Pin(14, machine.Pin.IN) # Misst die Zeit
led = machine.Pin("LED", machine.Pin.OUT)      # Die Onboard-LED zur Kontrolle

def get_reading():
    """Misst die Ladezeit des Pins (Kapazität)."""
    send_pin.value(0)
    time.sleep_us(100)
    start = time.ticks_us()
    send_pin.value(1)
    timeout = 0
    # Warten bis Pin auf HIGH geht oder Timeout erreicht
    while receive_pin.value() == 0 and timeout < 2000:
        timeout += 1
    return time.ticks_diff(time.ticks_us(), start)

# --- KALIBRIERUNG ---
print("System startet... Bitte nichts berühren!")
time.sleep(1)
baseline = sum(get_reading() for _ in range(50)) / 50
print(f"Kalibrierung fertig. Basiswert: {baseline:.2f}")

# NEU: Kurze Pause und eine Blind-Messung, um Geister-Signale zu löschen
print("Stabilisierung...")
time.sleep(5) 
get_reading() 

# Den Timer erst JETZT auf die aktuelle Zeit setzen
last_trigger_time = time.ticks_ms()

print("DogBell ist scharf!")
# --- VARIABLEN FÜR DIE LOGIK ---
cooldown_ms = 5000  # 5 Sekunden in Millisekunden
last_trigger_time = 0


while True:
    val = get_reading()
    current_time = time.ticks_ms()
    
    # Berührung erkannt? (Wir nehmen Faktor 1.5 über Basiswert)
    is_touched = val > baseline * 1.5
    
    # Prüfen, ob berührt UND ob die 5 Sekunden um sind
    if is_touched and (time.ticks_diff(current_time, last_trigger_time) > cooldown_ms):
        print(f"Bling! Berührung erkannt (Wert: {val})")
        
        # 1. Aktion: LED für 5 Sekunden an
        led.value(1)
        
        # 2. Zeitstempel merken
        last_trigger_time = current_time
        
        # 3. Die 5 Sekunden "Sperre" abwarten
        # Während dieser Zeit reagiert der Pico auf nichts anderes
        time.sleep(5)
        
        # 4. Nach 5 Sekunden LED aus und bereit für Neues
        led.value(0)
        print("Bereit für die nächste Berührung...")
    
    # Kurze Pause für die Stabilität
    time.sleep_ms(2)
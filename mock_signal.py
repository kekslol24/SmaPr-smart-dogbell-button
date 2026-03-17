import time
import paho.mqtt.client as mqtt

# --- KONFIGURATION ---
MQTT_BROKER = "192.168.1.50" # Die IP deines Brokers
TOPIC = "pico/touch"
CLIENT_ID = "PC_Mock_Sender"

# --- MOCK GENERATOR ---
def start_pc_mock():
    # Client erstellen
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=CLIENT_ID)
    
    try:
        print(f"Verbinde mit Broker: {MQTT_BROKER}...")
        client.connect(MQTT_BROKER, 1883, 60)
        
        # Startet den Netzwerk-Loop im Hintergrund
        client.loop_start()

        while True:
            # 1. Berührung simulieren
            print("[PC-MOCK] Sende: ON")
            client.publish(TOPIC, "ON")
            time.sleep(0.5)
            
            # 2. Loslassen simulieren
            print("[PC-MOCK] Sende: OFF")
            client.publish(TOPIC, "OFF")
            
            print("Warte 3 Sekunden...")
            time.sleep(3)
            
    except Exception as e:
        print(f"Fehler: {e}")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    start_pc_mock()
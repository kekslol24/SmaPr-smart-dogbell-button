import time
import paho.mqtt.client as mqtt
from dotenv import load_dotenv
import os

# Lädt die .env Datei, falls sie lokal existiert
load_dotenv()

# --- VARIABLEN LADEN (Mit Fallback-Werten wie im Screenshot) ---
MQTT_BROKER = os.environ.get("MQTT_HOST", "160.85.247.244")
PORT = int(os.environ.get("MQTT_PORT", 1883))

# Bei User/Passwort und Topic machen wir das genauso
USER = os.environ.get("MQTT_USER")
PASS = os.environ.get("MQTT_PASS")
TOPIC = os.environ.get("MQTT_TOPIC", "dogbell/button/press")

CLIENT_ID = "pc_mock_sender" 

# --- MOCK GENERATOR ---
def start_pc_mock():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=CLIENT_ID)
    
    # Authentifizierung mit Benutzername und Passwort
    if USER and PASS:
        client.username_pw_set(username=USER, password=PASS)
    
    try:
        print(f"Verbinde mit Broker: {MQTT_BROKER} auf Port {PORT}...")
        client.connect(MQTT_BROKER, PORT, 60)
        
        client.loop_start()

        while True:
            print("[PC-MOCK] Sende: ON")
            client.publish(TOPIC, "ON")
            time.sleep(0.5)
            
            print("[PC-MOCK] Sende: OFF")
            client.publish(TOPIC, "OFF")
            
            print("Warte 3 Sekunden...")
            time.sleep(3)
            
    except Exception as e:
        print(f"Fehler beim Verbinden: {e}")
    finally:
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    start_pc_mock()
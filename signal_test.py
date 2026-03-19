import paho.mqtt.client as mqtt

client = mqtt.Client()
client.username_pw_set("button", "button123")
client.connect("160.85.120.43", 1883)

# Nachricht empfangen
client.subscribe("dogbell/button/press")
client.on_message = lambda c, u, msg: print(f"{msg.topic}: {msg.payload.decode()}")
client.loop_forever()
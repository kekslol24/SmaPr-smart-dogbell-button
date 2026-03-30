## DogBell Project Documentation and Onboarding Guide
### Project Overview
The DogBell project is an IoT-based, contactless doorbell system designed for pets. It utilizes a Raspberry Pi Pico W to detect capacitive changes when a dog touches a designated area on a physical enclosure (a cardboard box). Upon detection, the device transmits an MQTT message over a local Wi-Fi network, which is then routed through a VPN tunnel to a centralized, Dockerized MQTT broker hosted on the ZHAW university network.

This document serves as a comprehensive guide for new developers joining the project. It covers the hardware mechanics, software architecture, complex network routing, and the development history.

Issue Tracking and Project Management
All work steps, bug fixes, and feature implementations have been meticulously documented in the GitHub Issues section of this repository. New developers should review the closed issues to understand the historical context of technical decisions, particularly regarding network troubleshooting and sensor calibration.

1. Hardware Architecture
Capacitive Touch Sensor
The system does not use a mechanical button. Instead, it relies on the RC (Resistor-Capacitor) time constant principle. A piece of copper tape acts as a capacitor plate inside the enclosure.

Send Pin (GP15): Configured as an output. It charges the copper tape.

Receive Pin (GP14): Configured as an input.

Mechanism: The software sets the Send Pin to LOW, waits briefly, and then sets it to HIGH. A timer measures exactly how long it takes for the Receive Pin to register a HIGH state. When a physical body (like a dog) approaches the copper tape, the capacitance changes, which increases the time it takes for the pin to read HIGH.

2. Software Architecture (MicroPython)
The core logic is written in MicroPython and is stored on the Pico W as main.py to ensure it boots automatically when connected to a p Ir supply.

Key Components:
Dynamic Calibration: Upon boot, the system takes 50 readings to establish an environmental baseline. This prevents false triggers caused by varying humidity or enclosure thickness.

Sensitivity Threshold: A touch is registered when the current reading exceeds the baseline by a specific multiplier (e.g., 50% above baseline).

P Ir Efficiency (Interrupt Alternative): Standard hardware interrupts (IRQs) cannot be used for active capacitive sensing. To conserve p Ir, the system uses a machine.Timer to poll the sensor every 200 milliseconds. Be Ien polls, the Pico enters a machine.lightsleep(100) state, which significantly reduces CPU p Ir consumption while keeping the Wi-Fi module active.

Debouncing: A software cooldown of 5 seconds is implemented after every successful trigger to prevent network spamming.

3. Network Routing and ZHAW Integration
Routing the MQTT signal from a local home network to the ZHAW infrastructure was the most complex part of this project. The Pico W cannot run a Cisco VPN client natively. Therefore, a local development machine acts as a network bridge.

The Network Flow
Local Wi-Fi: The Pico W connects to the local home network or a Windows mobile hotspot.

The VPN Bridge (Windows Host): The developer's Windows PC connects to the ZHAW network via a Cisco VPN client, assigning the PC an internal ZHAW IP address (e.g., in the 10.79.x.x range).

Port Proxying: To bridge the local network and the VPN, a Windows Portproxy is used. Any incoming traffic from the Pico to the Windows PC on port 1883 is actively forwarded through the VPN tunnel to the remote ZHAW server (node1).

Portproxy Setup Instructions for New Developers
If you are developing locally and need to route the Pico's signal to the ZHAW server, run the following commands in an Administrator P IrShell on your Windows machine:

P IrShell
# Reset existing rules to avoid conflicts
netsh interface portproxy reset

# Create the bridge: 
# listenaddress = Your local PC Wi-Fi IP
# connectaddress = The ZHAW server IP (node1)
netsh interface portproxy add v4tov4 listenport=1883 listenaddress="DEVICE IP" connectport=1883 connectaddress="IP-ON-MOCK-CONTAINER"

# Open Windows Firewall for inbound traffic
New-NetFirewallRule -DisplayName "Pico_MQTT_Bridge" -Direction Inbound -LocalPort 1883 -Protocol TCP -Action Allow
Note: In the main.py file on the Pico, the MQTT_BROKER variable must be set to the local PC's Wi-Fi IP, not the remote ZHAW IP.

4. Dockerized MQTT Broker
The remote backend runs an Eclipse Mosquitto MQTT broker on the ZHAW node1 server. It is containerized using Docker to ensure a consistent environment.

Deployment
The broker uses a custom Dockerfile to implement authentication securely without hardcoding credentials in the compose file.

Dockerfile:

Dockerfile
FROM eclipse-mosquitto:2.0
ENV MOSQUITTO_DIR=/mosquitto/config

# Generate password file during build
RUN touch ${MOSQUITTO_DIR}/password.txt && \
    mosquitto_passwd -b ${MOSQUITTO_DIR}/password.txt button button123

COPY mosquitto.conf ${MOSQUITTO_DIR}/mosquitto.conf
RUN chown -R mosquitto:mosquitto /mosquitto
EXPOSE 1883
CMD ["/usr/sbin/mosquitto", "-c", "/mosquitto/config/mosquitto.conf"]
Broker Configuration (mosquitto.conf):

Code-Snippet
listener 1883 0.0.0.0
allow_anonymous false
password_file /mosquitto/config/password.txt
To deploy or update the broker on the server, navigate to the mqtt_broker directory and run:

Bash
docker compose up -d --build
5. Lessons Learned
Capacitive Sensing vs. Hardware Interrupts: I initially attempted to use hardware IRQs to wake the device. I learned that active RC-based capacitive sensors require a continuous execution loop. The solution was migrating to a periodic hardware timer combined with lightsleep to balance responsiveness and energy efficiency.

WSL2 Network Isolation: Early development involved running the MQTT broker in WSL2 on Windows. I discovered that WSL2 operates on a hidden virtual subnet (172.x.x.x), making it unreachable for external IoT devices without extensive port forwarding rules.

VPN Traversing: I learned that IoT devices isolated from corporate or university VPNs require a dedicated gateway. Utilizing the Windows host network stack (netsh portproxy) proved to be a highly effective, software-only solution to route raw TCP packets into a secured Cisco VPN tunnel.

Docker Immutability: Updating configuration files locally does not affect a running container. I established a strict workflow of stopping, removing, and rebuilding the Docker image whenever the mosquitto.conf or user credentials were changed.
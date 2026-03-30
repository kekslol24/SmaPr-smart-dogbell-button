## DogBell Project Documentation and Onboarding Guide
### Project Overview
The DogBell project is an IoT-based, contactless doorbell system designed for pets. It utilizes a Raspberry Pi Pico W to detect capacitive changes when a dog touches a designated area on a physical device. Upon detection, the device transmits an MQTT message to a centralized, Dockerized MQTT broker hosted on the ZHAW university network.

This document serves as a comprehensive guide for new developers joining the project. It covers the hardware mechanics, software architecture, complex network routing, and the development history.

### Issue Tracking and Project Management
All work steps, bug fixes, and feature implementations have been meticulously documented in the GitHub Issues section of this repository. New developers should review the closed issues to understand the historical context of technical decisions, particularly regarding network troubleshooting and sensor calibration.

### Hardware Architecture
- Capacitive Touch Sensor:
    The system does not use a mechanical button. Instead, it relies on the RC (Resistor-Capacitor) time constant principle. A paperclip acts as a capacitor.

- Send Pin (GP15): Configured as an output. It charges the paperclip.

- Receive Pin (GP14): Configured as an input.

Mechanism: The software sets the Send Pin to LOW, waits briefly, and then sets it to HIGH. A timer measures exactly how long it takes for the Receive Pin to register a HIGH state. When a physical body approaches the paperclip, the capacitance changes, which increases the time it takes for the pin to read HIGH.

### Software Architecture (MicroPython)
The core logic is written in MicroPython and is stored on the Pico W as main.py to ensure it boots automatically when connected to a power supply.

#### Key Components:

- Dynamic Calibration: Upon boot, the system takes 50 readings to establish an environmental baseline. This prevents false triggers caused by varying humidity or enclosure thickness. (still not entirely reliable see #10)

- Sensitivity Threshold: A touch is registered when the current reading exceeds the baseline by a specific multiplier (right now it is set to 50% above baseline).

<<<<<<< HEAD
- Power Constraints (No IRQ): Standard hardware interrupts cannot be used for this type of active capacitive sensing since the microcontroller must actively drive the charge cycles. Currently, there is no power-saving workaround implemented. The Pico must remain awake to continuously poll the sensor. (see #11)
=======
Power Constraints (No IRQ): Standard hardware interrupts cannot be used for this type of active capacitive sensing since the microcontroller must actively drive the charge cycles. Currently, there is no power-saving workaround implemented. The Pico must remain awake to continuously poll the sensor. (see Issue #11)
>>>>>>> 10c9285f8caf9efea70dafee0191386e680a8c82

- Debouncing: A software cooldown of 5 seconds is implemented after every successful trigger to prevent network spamming.

### Network Routing and WSL2 Integration

Routing the MQTT signal from the local Wi-Fi network to the local WSL2 infrastructure requires a network bridge, as the WSL2 container operates on a different internal virtual subnet than the Windows host.

#### The Network Flow:

- Local Wi-Fi: The Pico W connects to the local home network or a Windows mobile hotspot.

- Local Broker: The developer's PC hosts a Docker container running an MQTT Broker locally within an Ubuntu WSL2 environment.

- Port Proxying: To bridge the local network into the subsystem, a Windows Portproxy is used. Any incoming traffic from the Pico to the Windows PC on port 1883 is actively forwarded through the tunnel to the WSL2 container.

If you are developing locally and need to route the Pico's signal to the WSL2 subsystem, run the following commands in an Administrator PowerShell on your Windows machine:

### Reset existing rules to avoid conflicts
netsh interface portproxy reset

## Create the bridge:
``` powershell
# Reset existing rules to avoid conflicts
netsh interface portproxy reset

# Create the bridge: 
# listenaddress = Your local PC Wi-Fi IP
# connectaddress = The WSL2 container IP
netsh interface portproxy add v4tov4 listenport=1883 listenaddress="DEVICE IP" connectport=1883 connectaddress="IP-ON-WSL-CONTAINER"

# Open Windows Firewall for inbound traffic
New-NetFirewallRule -DisplayName "Pico_MQTT_Bridge" -Direction Inbound -LocalPort 1883 -Protocol TCP -Action Allow
``` 

### Dockerized MQTT Broker
To understand the Docker setup, visit the MQTT repository of @gschwfa1.

### Lessons Learned

Capacitive Sensing vs. Hardware Interrupts: I initially attempted to use hardware IRQs to wake the device. I learned that active RC-based capacitive sensors require a continuous execution loop. Because the microcontroller must actively drive the charge cycles, the Pico must remain fully awake to poll the sensor, making hardware IRQs and deep sleep states incompatible with this specific hardware setup.

WSL2 Network Isolation: Early development involved running the MQTT broker in WSL2 on Windows. I discovered that WSL2 operates on a hidden virtual subnet (172.x.x.x), making it unreachable for external IoT devices on the local network without explicit port forwarding rules.

Host-to-Subsystem Routing: Since the Pico was connecting to a local WSL container rather than a remote university server, I learned how to utilize the Windows host network stack (netsh portproxy). This proved to be a highly effective solution to route raw TCP packets from the local Wi-Fi network directly into the isolated WSL2 environment.

### Deployment and Usage

To run the sensor logic on your hardware, you need to prepare the microcontroller before the system can operate:

Install MicroPython: Download the latest MicroPython .uf2 firmware file specifically for the Raspberry Pi Pico W. Hold down the BOOTSEL button on the Pico while plugging it into your PC via USB, and drag the firmware file onto the mounted drive.

Upload the Code: Use an IDE like Thonny or a tool like mpremote to connect to the Pico W. Upload the main.py script directly to the root directory of the microcontroller. Because the file is named main.py, the script will automatically execute whenever the Pico W is connected to a power supply.

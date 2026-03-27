FROM eclipse-mosquitto:2.0

# Umgebungsvariablen
ENV MOSQUITTO_DIR=/mosquitto/config

# Passwort-Datei mit deinem User erstellen
RUN touch ${MOSQUITTO_DIR}/password.txt && \
    mosquitto_passwd -b ${MOSQUITTO_DIR}/password.txt button button123

# Config kopieren
COPY mosquitto.conf ${MOSQUITTO_DIR}/mosquitto.conf

# Rechte an den internen mosquitto-user vergeben
RUN chown -R mosquitto:mosquitto /mosquitto

EXPOSE 1883

# Startbefehl
CMD ["/usr/sbin/mosquitto", "-c", "/mosquitto/config/mosquitto.conf"]
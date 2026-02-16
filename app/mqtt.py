import paho.mqtt.client as mqtt
import json
import os
import logging

# Configuration
BROKER = os.getenv("MQTT_BROKER", "localhost")
PORT = int(os.getenv("MQTT_PORT", 1883))
TOPIC = os.getenv("MQTT_TOPIC", "chargepilot/telemetry")

logger = logging.getLogger("uvicorn")

class MQTTClient:
    def __init__(self, on_message_callback):
        self.client = mqtt.Client()
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.callback = on_message_callback

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info("✅ Connected to MQTT Broker!")
            client.subscribe(TOPIC)
        else:
            logger.error(f"Failed to connect, return code {rc}")

    def on_message(self, client, userdata, msg):
        try:
            payload = msg.payload.decode()
            # Parse strictly to ensure it's valid JSON before passing it on
            data = json.loads(payload)
            self.callback(data)
        except Exception as e:
            logger.error(f"Error processing MQTT message: {e}")

    def start(self):
        logger.info(f"Connecting to MQTT Broker at {BROKER}:{PORT}...")
        try:
            self.client.connect(BROKER, PORT, 60)
            self.client.loop_start() # Runs in background thread
        except Exception as e:
            logger.error(f"Could not connect to MQTT: {e}")

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()
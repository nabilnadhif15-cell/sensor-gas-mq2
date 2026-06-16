import paho.mqtt.client as mqtt
import json
import os
from datetime import datetime

# ================= KONFIGURASI =================
BROKER_IP = "192.168.1.225"        # IP VM Ubuntu
PORT = 1883
TOPIC_GAS = "sensor/gas"
FILE_JSON = "data_gas.json"
# =================================================

def save_to_json(data):
    if os.path.exists(FILE_JSON):
        with open(FILE_JSON, 'r') as f:
            try:
                all_data = json.load(f)
            except:
                all_data = []
    else:
        all_data = []
    
    all_data.append(data)
    
    with open(FILE_JSON, 'w') as f:
        json.dump(all_data, f, indent=2)
    
    return len(all_data)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[✓] Terhubung ke MQTT Broker!")
        client.subscribe(TOPIC_GAS)
        print(f"[✓] Subscribe ke topik: {TOPIC_GAS}")
    else:
        print(f"[✗] Gagal terhubung, kode: {rc}")

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        
        sensor_id = payload.get("sensor_id", "ESP32_MQ2")
        ppm = payload.get("ppm", 0)
        status = payload.get("status", "unknown")
        
        data_entry = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "sensor_id": sensor_id,
            "ppm": ppm,
            "status": status
        }
        
        total = save_to_json(data_entry)
        
        print(f"[→] Data: {ppm} ppm | Status: {status} | Total: {total}")
        
    except Exception as e:
        print(f"[✗] Error: {e}")

print("="*50)
print("  MQTT SUBSCRIBER - SENSOR GAS MQ-2")
print("="*50)
print(f"MQTT Broker: {BROKER_IP}:{PORT}")
print(f"Topik: {TOPIC_GAS}")
print(f"File output: {FILE_JSON}")
print("-"*50)

client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION1)
client.on_connect = on_connect
client.on_message = on_message

try:
    client.connect(BROKER_IP, PORT, 60)
    client.loop_forever()
except Exception as e:
    print(f"[✗] Error: {e}")
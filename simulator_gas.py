import paho.mqtt.client as mqtt
import random
import time
import json
from datetime import datetime

# ================= KONFIGURASI =================
BROKER_IP = "192.168.1.225"              # broker di VM yang sama
PORT = 1883
TOPIC_GAS = "sensor/gas"
CLIENT_ID = "simulator_gas_001"
INTERVAL = 3  # detik

# ================= THRESHOLD =================
THRESHOLD_WARNING = 400   # ppm
THRESHOLD_DANGER = 800    # ppm

# ================= VARIABEL SIMULASI =================
gas_level = 200   # ppm awal
trend = 1         # arah perubahan

# ================= FUNGSI SIMULASI =================
def generate_gas_value():
    global gas_level, trend
    
    trend += random.uniform(-0.3, 0.3)
    if trend > 2: trend = 2
    if trend < -2: trend = -2
    
    noise = random.uniform(-15, 15)
    gas_level += trend + (noise / 10)
    
    if gas_level < 50:
        gas_level = 50
        trend = abs(trend)
    elif gas_level > 1500:
        gas_level = 1500
        trend = -abs(trend)
    
    if random.random() < 0.02:
        gas_level += random.uniform(100, 300)
    
    return round(gas_level, 1)

def get_status(ppm):
    if ppm >= THRESHOLD_DANGER:
        return "danger"
    elif ppm >= THRESHOLD_WARNING:
        return "warning"
    else:
        return "safe"

def get_status_emoji(status):
    if status == "danger":
        return "🔴"
    elif status == "warning":
        return "🟡"
    else:
        return "🟢"

# ================= MQTT CALLBACK =================
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[✓] Terhubung ke MQTT Broker!")
        print(f"    Broker: {BROKER_IP}:{PORT}")
        print(f"    Topik : {TOPIC_GAS}")
    else:
        print(f"[✗] Gagal terhubung, kode: {rc}")

def on_publish(client, userdata, mid):
    print(f"[✓] Data terkirim (ID: {mid})")

# ================= MAIN PROGRAM =================
def main():
    print("\n" + "="*55)
    print("  🌫️  SIMULATOR SENSOR GAS MQ-2 (Python)")
    print("="*55)
    print(f"   Broker MQTT : {BROKER_IP}:{PORT}")
    print(f"   Topik       : {TOPIC_GAS}")
    print(f"   Interval    : {INTERVAL} detik")
    print("   Tekan Ctrl+C untuk berhenti")
    print("-"*55)
    
    client = mqtt.Client(client_id=CLIENT_ID, callback_api_version=mqtt.CallbackAPIVersion.VERSION1)
    client.on_connect = on_connect
    client.on_publish = on_publish
    
    try:
        client.connect(BROKER_IP, PORT, 60)
        client.loop_start()
        
        counter = 0
        while True:
            counter += 1
            ppm = generate_gas_value()
            status = get_status(ppm)
            emoji = get_status_emoji(status)
            
            payload = {
                "sensor_id": "SIMULATOR_MQ2",
                "ppm": ppm,
                "status": status,
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "type": "simulator"
            }
            
            client.publish(TOPIC_GAS, json.dumps(payload))
            
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {emoji} Gas: {ppm:.1f} ppm | Status: {status.upper()} | #{counter}")
            
            if status == "danger":
                print("  ⚠️" * 10)
                print("  🚨 PERINGATAN! KADAR GAS BERBAHAYA! 🚨")
                print("  ⚠️" * 10)
            elif status == "warning":
                print("  ⚡ Kadar gas mulai meningkat, waspada!")
            
            time.sleep(INTERVAL)
            
    except KeyboardInterrupt:
        print("\n\n[⏹️] Simulator dihentikan oleh user")
        client.loop_stop()
        client.disconnect()
    except Exception as e:
        print(f"\n[✗] ERROR: {e}")
        print(f"[!] Pastikan MQTT Broker berjalan di {BROKER_IP}:{PORT}")

if __name__ == "__main__":
    main()
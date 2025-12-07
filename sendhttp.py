# behavior_to_http.py (ĐÃ CẬP NHẬT)
import requests
import json
import time
import os

# --- CẤU HÌNH ---
THINGSBOARD_HOST = 'smartaqua.icclab.site'
SEND_INTERVAL = 2

# === THAY ĐỔI 1: Cấu hình cho nhiều bể ===
TANKS_CONFIG = [
    {
        "id": "AIBOX_Simu",
        "token": "gq59JtrOlEfKl3dgyHIQ", # <-- THAY TOKEN BỂ 1
        "status_file": "live_behavior_status_tank.json"
    }
]

STATE_MAP = {'none_low': 0, 'weak': 1, 'strong': 2, 'no_fish': -1}

# --- HÀM ĐỌC DỮ LIỆU (Đã sửa để nhận tên file) ---
def read_behavior_status(status_file_path):
    try:
        if os.path.exists(status_file_path) and os.path.getsize(status_file_path) > 0:
            with open(status_file_path, 'r') as f:
                return json.load(f)
        return None
    except Exception as e:
        print(f"[DATA] Lỗi khi đọc file {status_file_path}: {e}")
        return None

# --- HÀM GỬI DỮ LIỆU (Đã sửa để nhận cấu hình bể) ---
def send_behavior_data_http(tank_config):
    tank_id = tank_config["id"]
    token = tank_config["token"]
    status_file = tank_config["status_file"]

    status_data = read_behavior_status(status_file)
    if status_data is None:
        print(f"[{tank_id}] Không có dữ liệu trạng thái mới, bỏ qua.")
        return

    predicted_class = status_data.get('predicted_class', 'unknown')
    confidence = status_data.get('confidence', 0.0)
    behavior_state_value = STATE_MAP.get(predicted_class, -1)

    telemetry_payload = {
        'behavior_class': predicted_class,
        'confidence': round(confidence * 100, 2),
        'behavior_state': behavior_state_value
    }

    url = f"https://{THINGSBOARD_HOST}/api/v1/{token}/telemetry"
    headers = {'Content-Type': 'application/json'}

    try:
        print(f"[{tank_id}] Đang gửi dữ liệu: {telemetry_payload}")
        response = requests.post(url, headers=headers, data=json.dumps(telemetry_payload), timeout=10)
        if response.status_code == 200:
            print(f"[{tank_id}] Gửi dữ liệu thành công!")
        else:
            print(f"[{tank_id}] Gửi dữ liệu thất bại. Status: {response.status_code}, Response: {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"[{tank_id}] Lỗi kết nối đến ThingsBoard: {e}")

# --- VÒNG LẶP CHÍNH (Đã sửa để lặp qua các bể) ---
if __name__ == "__main__":
    print("--- Multi-Tank Behavior to HTTP Service Started ---")
    try:
        while True:
            print(f"\n--- Bắt đầu chu kỳ gửi dữ liệu cho tất cả các bể ---")
            for tank in TANKS_CONFIG:
                send_behavior_data_http(tank)
            
            print(f"--- Chu kỳ hoàn tất. Chờ {SEND_INTERVAL} giây... ---")
            time.sleep(SEND_INTERVAL)
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting...")
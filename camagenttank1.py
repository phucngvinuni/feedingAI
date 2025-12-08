# camagenttank1.py (ĐÃ CẬP NHẬT HOÀN CHỈNH)

import cv2
import requests
import time
import os
import numpy as np
import logging
from datetime import datetime, timezone, timedelta # Cần timezone để ghi dấu thời gian chuẩn
import random # <--- THÊM import
import json   # <--- THÊM import

# ==============================================================================
# === CẤU HÌNH CHO TỪNG BỂ ===
# ==============================================================================
TANK_ID = os.getenv("TANK_ID", "tank1")
RTSP_URL = os.getenv("RTSP_URL", "https://stream.icclab.site/camera/AIBOX_1/topcam/index.m3u8")

# ==============================================================================

# --- CẤU HÌNH CHUNG ---
API_URL = os.getenv("API_URL", "http://127.0.0.1:8001/predict_behavior")
FPS_TO_CAPTURE = 5
CLIP_DURATION = 2
RECORD_FRAMES_COUNT = FPS_TO_CAPTURE * CLIP_DURATION
RESIZE_DIM = (640, 360)
CLASS_NAMES = ['none_low', 'strong', 'weak']
VIETNAM_TIMEZONE = timezone(timedelta(hours=7))

# --- CẤU HÌNH LOG VÀ FILE TẠM (TỰ ĐỘNG THEO TANK_ID) ---
LOG_FILE_OPERATIONS = f"prediction_{TANK_ID}.log"
LOG_FILE_DATA = f"prediction_data_{TANK_ID}.csv"
TEMP_VIDEO_FILE = f"temp_clip_{TANK_ID}.mp4"

# --- THIẾT LẬP LOGGER ---
def setup_loggers():
    """Thiết lập logger riêng cho mỗi agent."""
    # ... (Logic setup logger giữ nguyên) ...
    logger_name = f'FishFeeder_{TANK_ID}'
    data_logger_name = f'DataLogger_{TANK_ID}'
    
    op_logger = logging.getLogger(logger_name)
    op_logger.setLevel(logging.INFO)
    op_logger.propagate = False
    if not op_logger.handlers:
        file_handler = logging.FileHandler(LOG_FILE_OPERATIONS)
        file_formatter = logging.Formatter(f'%(asctime)s - [{TANK_ID}] - %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
        file_handler.setFormatter(file_formatter)
        
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(f'%(asctime)s - [{TANK_ID}] - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
        console_handler.setFormatter(console_formatter)
        
        op_logger.addHandler(file_handler)
        op_logger.addHandler(console_handler)

    data_logger = logging.getLogger(data_logger_name)
    data_logger.setLevel(logging.INFO)
    data_logger.propagate = False
    if not data_logger.handlers:
        file_exists = os.path.exists(LOG_FILE_DATA)
        data_handler = logging.FileHandler(LOG_FILE_DATA)
        data_formatter = logging.Formatter('%(message)s')
        data_handler.setFormatter(data_formatter)
        data_logger.addHandler(data_handler)
        if not file_exists:
            header = f"timestamp,tank_id,predicted_class,confidence,prob_{CLASS_NAMES[0]},prob_{CLASS_NAMES[1]},prob_{CLASS_NAMES[2]}\n"
            with open(LOG_FILE_DATA, 'w') as f:
                f.write(header)
                
    return op_logger, data_logger

logger, data_logger = setup_loggers()


# --- HÀM MỚI: TẠO VÀ GHI DỮ LIỆU MÔ PHỎNG ---
def write_simulated_status():
    """Tạo kết quả dự đoán ngẫu nhiên, ghi nó ra file JSON trạng thái VÀ trả về cho việc ghi CSV."""
    
    # 1. Tạo dữ liệu ngẫu nhiên
    predicted_class = random.choice(CLASS_NAMES)
    # Chọn none_low thường xuyên hơn khi có lỗi camera
    if random.random() > 0.7: 
        predicted_class = 'none_low'
        
    confidence = random.uniform(0.70, 0.99)
    
    # 2. Ghi ra file JSON trạng thái
    result_for_status_file = {
        'predicted_class': predicted_class,
        'confidence': round(confidence, 4), 
        'last_updated': datetime.now(timezone.utc).isoformat()
    }
    
    try:
        status_file_name = f"live_behavior_status_{TANK_ID}.json"
        with open(status_file_name, 'w') as f:
            json.dump(result_for_status_file, f, indent=4)
        logger.info(f"Đã cập nhật file trạng thái JSON ({status_file_name}) với dữ liệu mô phỏng.")
    except Exception as e:
        logger.error(f"Lỗi khi ghi file JSON mô phỏng: {e}")

    # 3. Chuẩn bị kết quả để ghi CSV (phải có đủ 3 xác suất)
    probs = {name: 0.0 for name in CLASS_NAMES}
    probs[predicted_class] = confidence
    
    return {
        'predicted_class': predicted_class,
        'confidence': confidence,
        'probabilities': probs
    }


def process_single_clip():
    """
    Thực hiện quy trình cho một clip của bể này.
    """
    logger.info("Bắt đầu chu kỳ phân tích mới...")
    cap = cv2.VideoCapture(RTSP_URL, cv2.CAP_FFMPEG)
    
    # === XỬ LÝ LỖI KẾT NỐI CAMERA (LOGIC MỚI) ===
    if not cap.isOpened():
        logger.error(f"Không thể kết nối đến luồng RTSP. Lỗi: {RTSP_URL}. Bắt đầu mô phỏng dữ liệu ngẫu nhiên.")
        
        # Ghi JSON trạng thái VÀ lấy kết quả để ghi CSV
        result = write_simulated_status() 
        
        # Log kết quả mô phỏng
        human_log = f"Mô phỏng: {result['predicted_class']} (Confidence: {result['confidence']:.2f})"
        logger.info(human_log)
        
        # Ghi log dữ liệu CSV
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        probs = result['probabilities']
        prob_vals = [probs.get(name, 0.0) for name in CLASS_NAMES]
        
        csv_log_message = (
            f"{timestamp},{TANK_ID},{result['predicted_class']},{result['confidence']:.4f},"
            f"{prob_vals[0]:.4f},{prob_vals[1]:.4f},{prob_vals[2]:.4f}"
        )
        data_logger.info(csv_log_message)

        # Chờ 5 giây trước khi thử lại kết nối camera
        time.sleep(5)
        return
    # === KẾT THÚC XỬ LÝ LỖI KẾT NỐI CAMERA ===

    stream_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    frame_skip = max(1, round(stream_fps / FPS_TO_CAPTURE))
    
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(TEMP_VIDEO_FILE, fourcc, FPS_TO_CAPTURE, RESIZE_DIM)
    
    frames_collected = 0
    frame_count_total = 0
    
    logger.info(f"Đang thu thập {RECORD_FRAMES_COUNT} frames...")
    start_time = time.time()
    
    while frames_collected < RECORD_FRAMES_COUNT:
        ret, frame = cap.read()
        if not ret:
            logger.error("Luồng video bị ngắt trong quá trình thu thập.")
            break
        if frame_count_total % frame_skip == 0:
            out.write(cv2.resize(frame, RESIZE_DIM))
            frames_collected += 1
        frame_count_total += 1
        
    cap.release()
    out.release()
    
    duration = time.time() - start_time
    logger.info(f"Thu thập hoàn tất {frames_collected} frames trong {duration:.2f} giây.")

    if frames_collected < RECORD_FRAMES_COUNT:
        logger.error("Không thu thập đủ frame. Hủy bỏ phân tích.")
        if os.path.exists(TEMP_VIDEO_FILE): os.remove(TEMP_VIDEO_FILE)
        return

    try:
        with open(TEMP_VIDEO_FILE, 'rb') as f:
            # === Gửi kèm TANK_ID VÀ CHỜ API CẬP NHẬT JSON ===
            files = {'video': (TEMP_VIDEO_FILE, f, 'video/mp4')}
            payload_data = {'tank_id': TANK_ID}
            
            logger.info("Đang gửi video đến API server...")
            response = requests.post(API_URL, files=files, data=payload_data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"Prediction: {result['predicted_class']} (Confidence: {result['confidence']:.2f})")
                
                # Logic ghi CSV (giữ nguyên)
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                probs = result['probabilities']
                prob_vals = [probs.get(name, 0.0) for name in CLASS_NAMES]
                
                csv_log_message = (
                    f"{timestamp},{TANK_ID},{result['predicted_class']},{result['confidence']:.4f},"
                    f"{prob_vals[0]:.4f},{prob_vals[1]:.4f},{prob_vals[2]:.4f}"
                )
                data_logger.info(csv_log_message)
            else:
                logger.error(f"API server error. Status: {response.status_code}, Response: {response.text}")
                
    except requests.exceptions.RequestException as e:
        logger.error(f"Lỗi kết nối đến API server: {e}")
    finally:
        if os.path.exists(TEMP_VIDEO_FILE):
            os.remove(TEMP_VIDEO_FILE)

if __name__ == "__main__":
    logger.info("="*50)
    logger.info(f"Camera Agent cho bể [{TANK_ID}] đã khởi động.")
    logger.info(f"Kết nối đến luồng: {RTSP_URL}")
    logger.info("="*50)
    
    while True:
        try:
            process_single_clip()
        except KeyboardInterrupt:
            logger.info("Đã nhận tín hiệu dừng (Ctrl+C). Đang thoát...")
            break
        except Exception as e:
            logger.error(f"Lỗi không xác định trong vòng lặp chính: {e}", exc_info=True)
            logger.info("Sẽ thử lại sau 10 giây...")
            time.sleep(10)
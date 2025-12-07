from flask import Flask, request, jsonify
from flask_cors import CORS
import tensorflow as tf
import numpy as np
import cv2
import os
import werkzeug.utils 
import json
from datetime import datetime, timezone, timedelta

# --- CẤU HÌNH ---
MODEL_PATH = "fish_feeding_cnnlstm_best.keras"
IMG_SIZE = (224, 224)
NUM_FRAMES_PER_CLIP = 8
FRAME_STEP = 2
CLASS_NAMES = ['none_low', 'strong', 'weak']
UPLOAD_FOLDER = 'uploads'
VIETNAM_TIMEZONE = timezone(timedelta(hours=7))

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# =================================================================================
# === CẤU HÌNH GPU MEMORY GROWTH (CHỈ CẤP PHÁT BỘ NHỚ KHI CẦN) ===
# =================================================================================
def setup_gpu_memory():
    """Thiết lập cấp phát bộ nhớ động cho TensorFlow để tránh chiếm dụng toàn bộ VRAM."""
    gpus = tf.config.list_physical_devices('GPU')
    if gpus:
        try:
            # Cho phép cấp phát bộ nhớ động
            tf.config.experimental.set_memory_growth(gpus[0], True)
            print("GPU Memory Growth đã được bật.")
        except RuntimeError as e:
            # Lỗi nếu đã khởi tạo thiết bị
            print(f"Lỗi cấu hình Memory Growth: {e}")
            
setup_gpu_memory()
# =================================================================================


# ---------------------------------------------------------------------------------
# --- Tải mô hình một lần duy nhất khi server khởi động ---
# ---------------------------------------------------------------------------------
print("--- [Vision API] Đang tải mô hình AI...")

model = None 

try:
    gpu_devices = tf.config.list_physical_devices('GPU')
    
    if gpu_devices:
        print(f"Tìm thấy GPU: {gpu_devices[0].name}. Đang tải mô hình lên thiết bị /GPU:0...")
        
        # Ép buộc tải mô hình lên thiết bị /GPU:0
        with tf.device('/GPU:0'): 
            model = tf.keras.models.load_model(MODEL_PATH)
            
        print("--- [Vision API] Mô hình đã được tải lên GPU thành công! (Chỉ chiếm VRAM cần thiết) ---")
        
    else:
        print("Không tìm thấy GPU. Sử dụng CPU để tải mô hình.")
        model = tf.keras.models.load_model(MODEL_PATH)
        print("--- [Vision API] Mô hình được tải lên CPU. ---")
        
except Exception as e:
    print(f"!!! LỖI QUAN TRỌNG KHI TẢI MÔ HÌNH: {e}")
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        print("--- [Vision API] Đã tải mô hình lên CPU làm dự phòng. ---")
    except Exception as e_cpu:
        print(f"Lỗi dự phòng (CPU): {e_cpu}")
        model = None

if model is not None:
    print("--- [Vision API] Mô hình đã sẵn sàng! ---")
else:
    print("!!! KHÔNG THỂ TẢI MÔ HÌNH. KIỂM TRA FILE MODEL VÀ CẤU HÌNH TF/KERAS. !!!")
# ---------------------------------------------------------------------------------


# --- Khởi tạo Flask App ---
app = Flask(__name__)
CORS(app)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- Hàm tiền xử lý ---
def preprocess_video(video_path):
    cap = cv2.VideoCapture(video_path)
    frames = []
    try:
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        needed_frames = NUM_FRAMES_PER_CLIP * FRAME_STEP
        
        if total_frames < needed_frames: 
            return None
        
        start_pos = (total_frames - needed_frames) // 2
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_pos)
        
        for _ in range(NUM_FRAMES_PER_CLIP):
            ret, frame = cap.read()
            if not ret: return None
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, IMG_SIZE)
            frames.append(frame)
            for _ in range(FRAME_STEP - 1):
                cap.read()
    finally:
        cap.release()
    video_clip = np.array(frames, dtype="float32")
    return np.expand_dims(video_clip, axis=0)

# --- Endpoint dự đoán ---
@app.route('/predict_behavior', methods=['POST'])
def predict_behavior():
    if model is None:
        return jsonify({'error': 'Model not loaded or failed to initialize'}), 503
        
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400

    tank_id = request.form.get('tank_id', 'unknown_tank')
    print(f"--- [Vision API] Nhận được yêu cầu cho bể: {tank_id} ---")

    status_file_name = f"live_behavior_status_{tank_id}.json"

    file = request.files['video']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file:
        filename = f"{tank_id}_{werkzeug.utils.secure_filename(file.filename)}"
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(video_path)
        
        now_vn = datetime.now(VIETNAM_TIMEZONE)
        current_hour = now_vn.hour
        is_feeding_time = True 

        result_for_response = {}

        if not is_feeding_time:
            # ... (Logic ngoài giờ cho ăn) ...
            pass
        else:
            print(f"--- [Vision API] [{tank_id}] Trong giờ cho ăn. Chạy model...")
            try:
                video_batch = preprocess_video(video_path)
                
                if video_batch is None:
                    if os.path.exists(video_path): os.remove(video_path)
                    return jsonify({'error': 'Video is too short or corrupted'}), 400
                
                # THỰC HIỆN DỰ ĐOÁN
                predictions = model.predict(video_batch, verbose=1) 
                
                probabilities = predictions[0]
                predicted_class_index = np.argmax(probabilities)
                
                result_for_response = {
                    'predicted_class': CLASS_NAMES[predicted_class_index],
                    'confidence': float(probabilities[predicted_class_index]),
                    'probabilities': {name: float(prob) for name, prob in zip(CLASS_NAMES, probabilities)},
                    'last_updated': datetime.now(timezone.utc).isoformat()
                }
            except Exception as e:
                # Xóa file nếu có lỗi
                if os.path.exists(video_path): os.remove(video_path)
                print(f"Lỗi dự đoán: {e}")
                return jsonify({'error': f'An error occurred: {str(e)}'}), 500

        # Lưu trạng thái vào file tương ứng
        result_for_status_file = {k: v for k, v in result_for_response.items() if k != 'probabilities'}
        with open(status_file_name, 'w') as f:
            json.dump(result_for_status_file, f, indent=4)
        print(f"--- [Vision API] [{tank_id}] Đã cập nhật trạng thái -> {status_file_name} ---")

        os.remove(video_path)
        return jsonify(result_for_response), 200

    return jsonify({'error': 'Unknown error'}), 500

if __name__ == '__main__':
    if model is None:
        print("!!! KHÔNG THỂ KHỞI ĐỘNG SERVER. LỖI MÔ HÌNH. !!!")
    else:
        app.run(host='0.0.0.0', port=8001, debug=False)
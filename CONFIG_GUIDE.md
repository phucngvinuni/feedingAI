# 🔧 HƯỚNG DẪN CẤU HÌNH - MOBINET AI

> **Dễ dàng:** Chỉ cần sửa file `.env`, không cần động vào code!

---

## 📝 CẤU HÌNH NHANH (3 bước)

### Bước 1: Tạo file .env

```bash
# Copy file mẫu
cp .env.example .env

# Hoặc tạo mới
nano .env
```

### Bước 2: Sửa các thông tin cần thiết

```bash
nano .env
```

**Các thông số QUAN TRỌNG cần sửa:**

```env
# 1. SỐ LƯỢNG BỂ
NUM_TANKS=2

# 2. CAMERA BỂ 1
TANK1_ID=tank1
TANK1_NAME=Bể số 1
TANK1_RTSP_URL=rtsp://your-camera-1-url

# 3. CAMERA BỂ 2
TANK2_ID=tank2
TANK2_NAME=Bể số 2
TANK2_RTSP_URL=rtsp://your-camera-2-url

# 4. THINGSBOARD
THINGSBOARD_HOST=your-thingsboard-server.com
DEVICE_TOKEN_TANK1=abc123xyz...
DEVICE_TOKEN_TANK2=def456uvw...
```

### Bước 3: Khởi động hệ thống

```bash
docker-compose -f docker-compose.ghcr.yml up -d
```

**✅ Xong! Hệ thống tự đọc config từ file .env**

---

## 🎯 CẤU HÌNH CHI TIẾT

### 1️⃣ Cấu hình Camera RTSP

```env
# Bể 1
TANK1_ID=tank1                    # ID bể (tùy chỉnh)
TANK1_NAME=Bể nuôi tôm số 1       # Tên bể (hiển thị)
TANK1_RTSP_URL=rtsp://192.168.1.100:554/stream1

# Bể 2
TANK2_ID=tank2
TANK2_NAME=Bể nuôi cá số 2
TANK2_RTSP_URL=rtsp://192.168.1.101:554/stream1
```

**Lấy RTSP URL từ đâu?**
- Camera IP: Xem hướng dẫn camera (thường là `rtsp://IP:554/...`)
- Camera RTSP stream service: URL được cung cấp
- Test URL: `ffmpeg -i "RTSP_URL" -frames:v 1 test.jpg`

---

### 2️⃣ Cấu hình ThingsBoard

```env
# Server
THINGSBOARD_HOST=demo.thingsboard.io        # Hoặc IP server của bạn
THINGSBOARD_PORT=443                        # 443 (HTTPS) hoặc 80 (HTTP)
THINGSBOARD_PROTOCOL=https                  # https hoặc http

# Device tokens (lấy từ ThingsBoard Dashboard)
DEVICE_TOKEN_TANK1=YOUR_TOKEN_HERE          # Token của device bể 1
DEVICE_TOKEN_TANK2=YOUR_TOKEN_HERE          # Token của device bể 2
```

**Lấy Device Token:**
1. Đăng nhập ThingsBoard: https://demo.thingsboard.io
2. Vào **Devices** → Chọn device
3. Copy **Access Token**

---

### 3️⃣ Cấu hình Camera Settings

```env
# FPS và clip duration
FPS_TO_CAPTURE=5           # Số frames/giây (thấp hơn = tiết kiệm CPU)
CLIP_DURATION=2            # Độ dài clip (giây)

# Resize video (tiết kiệm bandwidth)
RESIZE_WIDTH=640           # Width (pixel)
RESIZE_HEIGHT=360          # Height (pixel)
```

**Khuyến nghị:**
- FPS_TO_CAPTURE: 5 (đủ để phát hiện)
- CLIP_DURATION: 2 (tối ưu cho model)
- RESIZE: 640x360 (cân bằng chất lượng/tốc độ)

---

### 4️⃣ Cấu hình GPU

```env
# GPU device (nếu có nhiều GPU)
CUDA_VISIBLE_DEVICES=0     # 0 = GPU đầu tiên, 1 = GPU thứ hai

# Memory growth
TF_FORCE_GPU_ALLOW_GROWTH=true   # Cấp phát RAM động
```

---

### 5️⃣ Cấu hình Advanced

```env
# Logging
LOG_LEVEL=INFO             # DEBUG, INFO, WARNING, ERROR

# ThingsBoard
SEND_INTERVAL=10           # Gửi data mỗi X giây

# RTSP Retry
RTSP_RETRY_TIMES=5         # Số lần thử lại khi mất kết nối
RTSP_RETRY_DELAY=5         # Đợi X giây giữa các lần retry
```

---

## 📊 THÊM BỂ MỚI (Nếu có 3, 4, 5... bể)

### Bước 1: Thêm config vào .env

```env
NUM_TANKS=3

# Thêm bể 3
TANK3_ID=tank3
TANK3_NAME=Bể số 3
TANK3_RTSP_URL=rtsp://192.168.1.102:554/stream1
DEVICE_TOKEN_TANK3=xyz789abc...
```

### Bước 2: Thêm service vào docker-compose.ghcr.yml

```yaml
  # CAMERA AGENT TANK 3
  cam-agent-tank3:
    image: ghcr.io/your-github-username/mobinet-client:latest
    container_name: cam_agent_tank3
    
    volumes:
      - ./logs:/app/logs
      - ./camagenttank3.py:/app/camagenttank3.py:ro
      - ./live_behavior_status_tank3.json:/app/live_behavior_status_tank3.json
    
    env_file:
      - .env
    
    environment:
      - TANK_ID=${TANK3_ID}
      - API_URL=http://${VISION_API_HOST}:${VISION_API_PORT}/predict_behavior
      - RTSP_URL=${TANK3_RTSP_URL}
      - FPS_TO_CAPTURE=${FPS_TO_CAPTURE:-5}
      - CLIP_DURATION=${CLIP_DURATION:-2}
    
    depends_on:
      vision-api:
        condition: service_healthy
    
    command: python camagenttank3.py
    restart: unless-stopped
```

### Bước 3: Copy file agent

```bash
cp camagenttank1.py camagenttank3.py
# File này sẽ tự đọc config từ environment variables
```

---

## ✅ KIỂM TRA CẤU HÌNH

### Test RTSP URL:

```bash
# Test với ffmpeg
ffmpeg -i "$TANK1_RTSP_URL" -frames:v 1 test.jpg

# Test với VLC
vlc "$TANK1_RTSP_URL"
```

### Test ThingsBoard connection:

```bash
curl -X POST \
  "https://$THINGSBOARD_HOST/api/v1/$DEVICE_TOKEN_TANK1/telemetry" \
  -H "Content-Type: application/json" \
  -d '{"test": "hello"}'
```

### Xem config hiện tại:

```bash
# Xem environment variables trong container
docker exec cam_agent_tank1 env | grep TANK
```

---

## 🔄 UPDATE CẤU HÌNH

```bash
# 1. Sửa file .env
nano .env

# 2. Restart services để áp dụng
docker-compose -f docker-compose.ghcr.yml restart

# Hoặc restart từng service
docker-compose -f docker-compose.ghcr.yml restart cam-agent-tank1
```

---

## 📋 CHECKLIST

- [ ] File `.env` đã tạo (copy từ `.env.example`)
- [ ] RTSP URLs đã cập nhật và test được
- [ ] ThingsBoard tokens đã có
- [ ] Số lượng bể (`NUM_TANKS`) đúng
- [ ] Đã test RTSP với ffmpeg/VLC
- [ ] Services đã restart sau khi sửa config

---

## 💡 TIPS

### Tip 1: Backup config
```bash
cp .env .env.backup
```

### Tip 2: Dùng biến cho nhiều bể
```bash
# Nếu có 10 bể, tạo loop
for i in {3..10}; do
  echo "TANK${i}_ID=tank${i}" >> .env
  echo "TANK${i}_RTSP_URL=rtsp://192.168.1.$((100+i)):554/stream1" >> .env
done
```

### Tip 3: Validate config
```bash
# Check syntax
docker-compose -f docker-compose.ghcr.yml config

# Check environment
docker-compose -f docker-compose.ghcr.yml run --rm cam-agent-tank1 env
```

---

## ❓ XỬ LÝ SỰ CỐ

### Lỗi: Container không đọc được .env
```bash
# Đảm bảo file .env ở cùng thư mục docker-compose.ghcr.yml
ls -la .env

# Restart services
docker-compose -f docker-compose.ghcr.yml down
docker-compose -f docker-compose.ghcr.yml up -d
```

### Lỗi: RTSP URL không kết nối được
```bash
# Test trực tiếp
ffmpeg -i "$TANK1_RTSP_URL" -frames:v 1 test.jpg

# Check network
ping <camera_ip>

# Check logs
docker-compose -f docker-compose.ghcr.yml logs cam-agent-tank1
```

---

**🎉 Giờ khách hàng có thể tự config mà không cần sửa code!**

Mobinet AI Team  
Version 3.0 - December 7, 2025

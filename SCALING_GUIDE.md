# HƯỚNG DẪN MỞ RỘNG HỆ THỐNG (SCALING GUIDE)

Hướng dẫn này giúp bạn mở rộng hệ thống AI Fish Feeding từ 2 bể lên 3, 4 hay nhiều hơn.

---

## 📋 Mục Lục
1. [Thêm Bể Thứ 3](#thêm-bể-thứ-3)
2. [Thêm Bể Thứ 4 và Nhiều Hơn](#thêm-bể-thứ-4-và-nhiều-hơn)
3. [Kiểm Tra Trạng Thái](#kiểm-tra-trạng-thái)
4. [Xử Lý Sự Cố](#xử-lý-sự-cố)

---

## 1️⃣ Thêm Bể Thứ 3

### Bước 1: Cập nhật file `.env`

Mở file `.env` và thêm cấu hình cho bể 3:

```bash
# Tăng số bể từ 2 lên 3
NUM_TANKS=3

# Thêm cấu hình cho Tank 3
TANK3_ID=tank3
TANK3_RTSP_URL=rtsp://10.7.0.5:8554/camtop3
TANK3_STATUS_FILE=live_behavior_status_tank3.json
DEVICE_TOKEN_TANK3=YOUR_THINGSBOARD_TOKEN_TANK3
```

**Lưu ý:**
- Thay `YOUR_THINGSBOARD_TOKEN_TANK3` bằng Device Token thực từ ThingsBoard
- Đảm bảo RTSP URL chính xác cho camera bể 3

### Bước 2: Thêm Service vào `docker-compose.ghcr.yml`

Thêm service mới cho bể 3 vào file `docker-compose.ghcr.yml`:

```yaml
  cam-agent-tank3:
    image: ghcr.io/${GITHUB_USERNAME}/mobinet-client:latest
    container_name: cam_agent_tank3
    env_file:
      - .env
    environment:
      - TANK_ID=${TANK3_ID:-tank3}
      - RTSP_URL=${TANK3_RTSP_URL}
      - API_URL=http://vision-api:8001/predict_behavior
    volumes:
      - ./camagenttank1.py:/app/camagent.py  # Sử dụng lại file tank1
      - ./live_behavior_status_tank3.json:/app/live_behavior_status_tank3.json
      - ./prediction_data_tank3.csv:/app/prediction_data_tank3.csv
      - ./prediction_tank3.log:/app/prediction_tank3.log
    depends_on:
      - vision-api
    restart: unless-stopped
    networks:
      - mobinet-network
```

### Bước 3: Khởi động lại hệ thống

```bash
# Dừng các container hiện tại
docker-compose -f docker-compose.ghcr.yml down

# Khởi động với cấu hình mới
docker-compose -f docker-compose.ghcr.yml up -d

# Kiểm tra logs
docker-compose -f docker-compose.ghcr.yml logs -f cam-agent-tank3
```

---

## 2️⃣ Thêm Bể Thứ 4 và Nhiều Hơn

Lặp lại các bước trên cho mỗi bể mới:

### File `.env`:
```bash
NUM_TANKS=4  # Tăng số lượng

# Tank 4
TANK4_ID=tank4
TANK4_RTSP_URL=rtsp://10.7.0.6:8554/camtop4
TANK4_STATUS_FILE=live_behavior_status_tank4.json
DEVICE_TOKEN_TANK4=YOUR_THINGSBOARD_TOKEN_TANK4

# Tank 5
TANK5_ID=tank5
TANK5_RTSP_URL=rtsp://10.7.0.7:8554/camtop5
TANK5_STATUS_FILE=live_behavior_status_tank5.json
DEVICE_TOKEN_TANK5=YOUR_THINGSBOARD_TOKEN_TANK5
```

### Thêm service tương ứng vào `docker-compose.ghcr.yml`:
```yaml
  cam-agent-tank4:
    image: ghcr.io/${GITHUB_USERNAME}/mobinet-client:latest
    container_name: cam_agent_tank4
    env_file:
      - .env
    environment:
      - TANK_ID=${TANK4_ID:-tank4}
      - RTSP_URL=${TANK4_RTSP_URL}
      - API_URL=http://vision-api:8001/predict_behavior
    volumes:
      - ./camagenttank1.py:/app/camagent.py
      - ./live_behavior_status_tank4.json:/app/live_behavior_status_tank4.json
      - ./prediction_data_tank4.csv:/app/prediction_data_tank4.csv
      - ./prediction_tank4.log:/app/prediction_tank4.log
    depends_on:
      - vision-api
    restart: unless-stopped
    networks:
      - mobinet-network
```

---

## 3️⃣ Kiểm Tra Trạng Thái

### Kiểm tra tất cả containers đang chạy:
```bash
docker ps
```

Output mẫu:
```
CONTAINER ID   IMAGE                        STATUS          NAMES
a1b2c3d4e5f6   mobinet-vision-api:latest   Up 5 minutes    vision_api
b2c3d4e5f6g7   mobinet-client:latest        Up 5 minutes    cam_agent_tank1
c3d4e5f6g7h8   mobinet-client:latest        Up 5 minutes    cam_agent_tank2
d4e5f6g7h8i9   mobinet-client:latest        Up 5 minutes    cam_agent_tank3
e5f6g7h8i9j0   mobinet-client:latest        Up 5 minutes    cam_agent_tank4
f6g7h8i9j0k1   mobinet-client:latest        Up 5 minutes    http_sender
```

### Kiểm tra logs của tất cả bể:
```bash
# Tất cả logs
docker-compose -f docker-compose.ghcr.yml logs -f

# Logs của bể cụ thể
docker-compose -f docker-compose.ghcr.yml logs -f cam-agent-tank3
docker-compose -f docker-compose.ghcr.yml logs -f cam-agent-tank4
```

### Kiểm tra dữ liệu dự đoán:
```bash
# Liệt kê các file CSV
ls -lh prediction_data_*.csv

# Xem dữ liệu gần nhất của tank3
tail -20 prediction_data_tank3.csv
```

---

## 4️⃣ Xử Lý Sự Cố

### Lỗi: Container không khởi động
```bash
# Kiểm tra logs lỗi
docker logs cam_agent_tank3

# Khởi động lại container cụ thể
docker restart cam_agent_tank3
```

### Lỗi: Không kết nối được RTSP
```bash
# Test RTSP URL từ host machine
ffmpeg -i "rtsp://10.7.0.5:8554/camtop3" -frames:v 1 test_tank3.jpg

# Kiểm tra network trong container
docker exec -it cam_agent_tank3 ping 10.7.0.5
```

### Lỗi: Dữ liệu không gửi lên ThingsBoard
```bash
# Kiểm tra logs của http-sender
docker logs http_sender

# Verify token trong .env
grep "DEVICE_TOKEN_TANK3" .env

# Test API ThingsBoard bằng curl
curl -X POST \
  "https://smartaqua.icclab.site/api/v1/YOUR_TOKEN/telemetry" \
  -H "Content-Type: application/json" \
  -d '{"test": 123}'
```

### Lỗi: GPU không được sử dụng
```bash
# Kiểm tra GPU trong container
docker exec -it vision_api nvidia-smi

# Nếu không thấy GPU, kiểm tra NVIDIA Container Toolkit
nvidia-ctk --version
```

---

## 💡 Best Practices

### 1. **Đặt tên có ý nghĩa**
```bash
TANK3_ID=tank3_farm_north
TANK4_ID=tank4_farm_south
```

### 2. **Backup cấu hình trước khi thay đổi**
```bash
cp .env .env.backup
cp docker-compose.ghcr.yml docker-compose.ghcr.yml.backup
```

### 3. **Giám sát tài nguyên hệ thống**
```bash
# Kiểm tra CPU/RAM usage
docker stats

# Kiểm tra disk space
df -h
```

### 4. **Log rotation** (nếu chạy lâu dài)
Thêm vào crontab để xóa logs cũ:
```bash
# Xóa logs cũ hơn 7 ngày
find . -name "prediction_tank*.log" -mtime +7 -delete
find . -name "prediction_data_tank*.csv" -mtime +30 -delete
```

---

## 📞 Hỗ Trợ Thêm

Nếu gặp khó khăn khi mở rộng hệ thống, vui lòng liên hệ đội kỹ thuật với thông tin:
1. Số lượng bể hiện tại
2. File `.env` (ẩn token)
3. Output của `docker ps` và `docker logs`

---

**🚀 Chúc bạn triển khai thành công!**

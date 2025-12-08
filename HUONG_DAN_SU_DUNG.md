# HƯỚNG DẪN CÀI ĐẶT VÀ SỬ DỤNG HỆ THỐNG PHÂN TÍCH HÀNH VI CÁ

## 📋 MỤC LỤC
1. [Yêu cầu hệ thống](#yêu-cầu-hệ-thống)
2. [Cài đặt ban đầu](#cài-đặt-ban-đầu)
3. [Cấu hình hệ thống](#cấu-hình-hệ-thống)
4. [Khởi động hệ thống](#khởi-động-hệ-thống)
5. [Kiểm tra hoạt động](#kiểm-tra-hoạt-động)
6. [Xử lý sự cố](#xử-lý-sự-cố)
7. [Bảo trì và cập nhật](#bảo-trì-và-cập-nhật)

---

## 🖥️ YÊU CẦU HỆ THỐNG

### Phần cứng tối thiểu:
- **CPU**: 4 cores trở lên (khuyến nghị: 8 cores)
- **RAM**: 8GB trở lên (khuyến nghị: 16GB)
- **Ổ cứng**: 20GB dung lượng trống
- **GPU** (tùy chọn): NVIDIA GPU với CUDA support để tăng tốc xử lý

### Phần mềm bắt buộc:
- **Docker**: Phiên bản 20.10 trở lên
- **Docker Compose**: Phiên bản 2.0 trở lên
- **Hệ điều hành**: Ubuntu 20.04/22.04, CentOS 8, hoặc tương đương

### Kiểm tra Docker đã cài đặt:
```bash
docker --version
docker compose version
```

Nếu chưa có Docker, tham khảo: https://docs.docker.com/engine/install/

---

## 📦 CÀI ĐẶT BAN ĐẦU

> **💡 Lưu ý:** Hệ thống chạy hoàn toàn trên Docker. Bạn CHỈ cần pull images từ GitHub Container Registry!

### Bước 1: Giải nén gói cài đặt (nếu nhận file nén)
```bash
# Nếu nhận file .zip hoặc .tar.gz từ nhà cung cấp
unzip mobinet-customer-package.zip
# hoặc
tar -xzf mobinet-customer-package.tar.gz

# Di chuyển vào thư mục
cd CUSTOMER_PACKAGE
```

**Hoặc nếu nhận riêng từng file:**
```bash
# Tạo thư mục dự án
mkdir -p ~/mobinet-system
cd ~/mobinet-system

# Copy file docker-compose.ghcr.yml vào đây
# (file này nhà cung cấp sẽ gửi cho bạn)
```

### Bước 2: Tạo thư mục lưu trữ
```bash
# Tạo các thư mục lưu dữ liệu
mkdir -p logs uploads

# Tạo files JSON trạng thái (nếu chưa có)
echo '{}' > live_behavior_status_tank1.json
echo '{}' > live_behavior_status_tank2.json
```

---

## ⚙️ CẤU HÌNH HỆ THỐNG

### Bước 1: Tạo file cấu hình .env
```bash
# Tạo file .env với template cơ bản
cat > .env << 'EOF'
# ========================================
# CAMERA CONFIGURATION
# ========================================
RTSP_URL_TANK1=rtsp://admin:password@192.168.1.100:554/stream1
RTSP_URL_TANK2=rtsp://admin:password@192.168.1.101:554/stream1

# Tank IDs
TANK_ID_1=tank_1
TANK_ID_2=tank_2

# ========================================
# API CONFIGURATION
# ========================================
# Vision API URL (không cần thay đổi nếu chạy trên cùng máy)
VISION_API_URL=http://vision_api_server:8001

# HTTP Target URL - Server nhận dữ liệu phân tích
HTTP_TARGET_URL=http://your-server.com:8080/api/behavior

# ========================================
# TIMING CONFIGURATION
# ========================================
# Thời gian chờ giữa các lần phân tích (giây)
ANALYSIS_INTERVAL=30

# Độ dài video ghi lại (giây)
VIDEO_DURATION=10
EOF
```

### Bước 2: Chỉnh sửa cấu hình
Mở file `.env` và điều chỉnh các thông số:

```bash
nano .env
# Hoặc dùng editor khác: vim .env, gedit .env
```

#### 📹 Cấu hình Camera RTSP

**BỂ 1 (Tank 1):**
```env
RTSP_URL_TANK1=rtsp://username:password@192.168.1.100:554/stream1
TANK_ID_1=tank_1
```

**BỂ 2 (Tank 2):**
```env
RTSP_URL_TANK2=rtsp://username:password@192.168.1.101:554/stream2
TANK_ID_2=tank_2
```

**Ví dụ cụ thể:**
```env
# Camera Hikvision
RTSP_URL_TANK1=rtsp://admin:Admin123@192.168.1.100:554/Streaming/Channels/101

# Camera Dahua
RTSP_URL_TANK2=rtsp://admin:password123@192.168.1.101:554/cam/realmonitor?channel=1&subtype=0
```

#### 🌐 Cấu hình API Endpoint
```env
# URL Vision API (không cần thay đổi nếu chạy trên cùng máy)
VISION_API_URL=http://vision_api_server:8001

# URL nhận dữ liệu phân tích (thay bằng server của bạn)
HTTP_TARGET_URL=http://your-server.com:8080/api/behavior
```

#### ⏱️ Cấu hình thời gian
```env
# Thời gian chờ giữa các lần phân tích (giây)
ANALYSIS_INTERVAL=30

# Độ dài video ghi lại (giây)
VIDEO_DURATION=10
```

### Bước 3: Kiểm tra cấu hình
```bash
# Chạy script kiểm tra
bash validate_config.sh

# Output mong muốn:
# ✅ File .env tồn tại
# ✅ RTSP_URL_TANK1 đã được cấu hình
# ✅ RTSP_URL_TANK2 đã được cấu hình
# ✅ Cấu hình hợp lệ!
```

---

## 🚀 KHỞI ĐỘNG HỆ THỐNG

### Cách 1: Khởi động đầy đủ (Khuyến nghị)
```bash
# Tải Docker images từ registry
docker compose -f docker-compose.ghcr.yml pull

# Khởi động tất cả services
docker compose -f docker-compose.ghcr.yml up -d

# Output mong đợi:
# ✔ Container vision_api_server  Healthy
# ✔ Container cam_agent_tank1    Started
# ✔ Container cam_agent_tank2    Started
# ✔ Container http_sender        Started
```

### Cách 2: Khởi động từng bước (Debug)
```bash
# Bước 1: Khởi động Vision API trước
docker compose -f docker-compose.ghcr.yml up -d vision_api_server

# Đợi 30-40 giây để API khởi động
sleep 40

# Bước 2: Kiểm tra Vision API healthy
docker compose -f docker-compose.ghcr.yml ps vision_api_server

# Bước 3: Khởi động các services còn lại
docker compose -f docker-compose.ghcr.yml up -d
```

### Theo dõi quá trình khởi động
```bash
# Xem logs real-time
docker compose -f docker-compose.ghcr.yml logs -f

# Thoát logs: Nhấn Ctrl+C
```

---

## 🔍 KIỂM TRA HOẠT ĐỘNG

### 1. Kiểm tra trạng thái containers
```bash
docker compose -f docker-compose.ghcr.yml ps

# Kết quả mong đợi:
# NAME                STATUS
# vision_api_server   Up (healthy)
# cam_agent_tank1     Up
# cam_agent_tank2     Up
# http_sender         Up
```

### 2. Kiểm tra Vision API
```bash
# Test API endpoint
curl http://localhost:8001/health

# Kết quả mong đợi:
# {
#   "status": "healthy",
#   "model_loaded": true,
#   "message": "Vision API is running"
# }
```

### 3. Xem logs từng service

**Vision API (AI Model):**
```bash
docker logs vision_api_server --tail 50

# Dòng quan trọng:
# ✓ --- [Vision API] Mô hình đã sẵn sàng! ---
# ✓ * Running on http://0.0.0.0:8001
```

**Camera Agent Tank 1:**
```bash
docker logs cam_agent_tank1 --tail 50

# Dòng quan trọng:
# ✓ Đang kết nối với camera...
# ✓ Đang ghi hình... (10 giây)
# ✓ Đã gửi video tới Vision API
```

**Camera Agent Tank 2:**
```bash
docker logs cam_agent_tank2 --tail 50
```

**HTTP Sender:**
```bash
docker logs http_sender --tail 50

# Dòng quan trọng:
# ✓ Đã gửi dữ liệu tới: http://your-server.com:8080/api/behavior
# ✓ Response status: 200
```

### 4. Kiểm tra file dữ liệu
```bash
# Xem file JSON trạng thái bể 1
cat live_behavior_status_tank1.json

# Xem file JSON trạng thái bể 2
cat live_behavior_status_tank2.json

# Xem file CSV dự đoán
head prediction_data_tank1.csv
head prediction_data_tank2.csv
```

---

## 🛠️ XỬ LÝ SỰ CỐ

### Sự cố 1: Container không khởi động
```bash
# Xem lỗi chi tiết
docker compose -f docker-compose.ghcr.yml logs [tên-container]

# Ví dụ:
docker compose -f docker-compose.ghcr.yml logs vision_api_server
```

**Nguyên nhân thường gặp:**
- ❌ Cổng 8001 đã được sử dụng → Đổi sang cổng khác trong `docker-compose.ghcr.yml`
- ❌ Thiếu file model → Kiểm tra file `fish_feeding_cnnlstm_best.keras`
- ❌ Không đủ RAM → Tắt các ứng dụng khác

### Sự cố 2: Không kết nối được camera
```bash
# Kiểm tra logs camera agent
docker logs cam_agent_tank1

# Lỗi thường gặp:
# "Connection refused" → Kiểm tra IP camera
# "Authentication failed" → Kiểm tra username/password
# "Timeout" → Kiểm tra mạng
```

**Cách test camera RTSP thủ công:**
```bash
# Cài ffmpeg để test
sudo apt install ffmpeg

# Test RTSP URL
ffmpeg -i "rtsp://user:pass@192.168.1.100:554/stream1" -frames:v 1 test.jpg

# Nếu tạo được file test.jpg → Camera OK
```

### Sự cố 3: Vision API unhealthy
```bash
# Kiểm tra healthcheck
docker inspect vision_api_server | grep -A 10 Health

# Restart Vision API
docker compose -f docker-compose.ghcr.yml restart vision_api_server

# Xem logs khởi động
docker logs -f vision_api_server
```

### Sự cố 4: HTTP Sender không gửi được dữ liệu
```bash
# Kiểm tra HTTP_TARGET_URL trong .env
cat .env | grep HTTP_TARGET_URL

# Test thủ công
curl -X POST http://your-server.com:8080/api/behavior \
  -H "Content-Type: application/json" \
  -d '{"tank_id":"test","behavior":"eating","confidence":0.95}'

# Nếu lỗi → Kiểm tra firewall/network
```

### Lệnh hữu ích khi debug
```bash
# Xem tất cả containers (kể cả stopped)
docker ps -a

# Xem resource usage
docker stats

# Vào trong container để debug
docker exec -it vision_api_server bash

# Restart toàn bộ hệ thống
docker compose -f docker-compose.ghcr.yml restart

# Dừng và xóa tất cả (reset hoàn toàn)
docker compose -f docker-compose.ghcr.yml down
```

---

## 🔄 BẢO TRÌ VÀ CẬP NHẬT

### Dừng hệ thống
```bash
# Dừng tất cả services
docker compose -f docker-compose.ghcr.yml stop

# Dừng và xóa containers (giữ data)
docker compose -f docker-compose.ghcr.yml down

# Xóa hoàn toàn (bao gồm volumes)
docker compose -f docker-compose.ghcr.yml down -v
```

### Cập nhật phiên bản mới
```bash
# Bước 1: Dừng hệ thống
docker compose -f docker-compose.ghcr.yml down

# Bước 2: Tải images mới nhất
docker compose -f docker-compose.ghcr.yml pull

# Bước 3: Khởi động lại
docker compose -f docker-compose.ghcr.yml up -d

# Bước 4: Xác nhận phiên bản mới
docker images | grep mobinet
```

### Backup dữ liệu
```bash
# Backup toàn bộ thư mục
cd ..
tar -czf mobinet-backup-$(date +%Y%m%d).tar.gz CUSTOMER_PACKAGE/

# Backup chỉ logs và data
cd CUSTOMER_PACKAGE
tar -czf data-backup-$(date +%Y%m%d).tar.gz \
  logs/ \
  uploads/ \
  prediction_data_*.csv \
  live_behavior_status_*.json
```

### Xóa logs cũ (tránh đầy ổ cứng)
```bash
# Xóa logs cũ hơn 30 ngày
find logs/ -name "*.log" -mtime +30 -delete

# Xóa video uploads cũ hơn 7 ngày
find uploads/ -name "*.mp4" -mtime +7 -delete

# Truncate Docker logs
docker compose -f docker-compose.ghcr.yml down
rm -f $(docker inspect --format='{{.LogPath}}' vision_api_server)
docker compose -f docker-compose.ghcr.yml up -d
```

### Kiểm tra dung lượng
```bash
# Kiểm tra dung lượng Docker
docker system df

# Dọn dẹp images/containers cũ
docker system prune -a

# Dọn dẹp volumes không dùng
docker volume prune
```

---

## 📊 GIÁM SÁT HỆ THỐNG

### Theo dõi CPU/RAM
```bash
# Xem resource usage real-time
docker stats

# Output:
# CONTAINER           CPU %   MEM USAGE / LIMIT
# vision_api_server   25%     2GB / 8GB
# cam_agent_tank1     5%      200MB / 8GB
```

### Theo dõi logs liên tục
```bash
# Tất cả services
docker compose -f docker-compose.ghcr.yml logs -f

# Chỉ Vision API
docker logs -f vision_api_server

# Chỉ Camera agents
docker logs -f cam_agent_tank1 cam_agent_tank2
```

### Lọc logs theo từ khóa
```bash
# Tìm lỗi
docker compose -f docker-compose.ghcr.yml logs | grep -i error

# Tìm cảnh báo
docker compose -f docker-compose.ghcr.yml logs | grep -i warning

# Lọc theo thời gian
docker logs --since 1h vision_api_server
docker logs --until 2024-12-08T10:00:00 vision_api_server
```

---

## 📞 HỖ TRỢ KỸ THUẬT

### Thông tin liên hệ:
- **Email**: support@mobinet.com
- **Hotline**: 1900-xxxx-xxx
- **Zalo/Telegram**: @mobinet_support

### Trước khi liên hệ, chuẩn bị:
1. File logs: `docker compose -f docker-compose.ghcr.yml logs > full_logs.txt`
2. Thông tin hệ thống: `docker version` và `docker compose version`
3. File cấu hình: `.env` (che username/password nhạy cảm)
4. Output của: `docker compose -f docker-compose.ghcr.yml ps`

### Issues GitHub:
Report bug hoặc request tính năng:
https://github.com/phucngvinuni/mobinet-ltsm/issues

---

## 📝 PHỤ LỤC

### Bảng thông số khuyến nghị

| Số bể cá | CPU     | RAM   | Ổ cứng | ANALYSIS_INTERVAL |
|----------|---------|-------|--------|-------------------|
| 1-2      | 4 cores | 8GB   | 20GB   | 30 giây           |
| 3-5      | 8 cores | 16GB  | 50GB   | 60 giây           |
| 6-10     | 16 cores| 32GB  | 100GB  | 120 giây          |

### Định dạng RTSP URL phổ biến

**Hikvision:**
```
rtsp://username:password@IP:554/Streaming/Channels/101
```

**Dahua:**
```
rtsp://username:password@IP:554/cam/realmonitor?channel=1&subtype=0
```

**TP-Link:**
```
rtsp://username:password@IP:554/stream1
```

**Generic:**
```
rtsp://username:password@IP:554/live/ch0
```

### Exit codes và ý nghĩa

| Exit Code | Ý nghĩa                     | Giải pháp                          |
|-----------|-----------------------------|------------------------------------|
| 0         | Container dừng bình thường  | Không cần xử lý                    |
| 1         | Lỗi runtime                 | Xem logs để biết lỗi cụ thể       |
| 137       | Out of Memory (OOM)         | Tăng RAM hoặc giảm load            |
| 139       | Segmentation fault          | Liên hệ support                    |

---

## ✅ CHECKLIST TRIỂN KHAI

- [ ] Đã cài đặt Docker và Docker Compose
- [ ] Đã giải nén gói CUSTOMER_PACKAGE
- [ ] Đã tạo file `.env` từ `.env.example`
- [ ] Đã cấu hình RTSP URLs cho các camera
- [ ] Đã cấu hình HTTP_TARGET_URL
- [ ] Đã chạy `validate_config.sh` thành công
- [ ] Đã test kết nối camera bằng ffmpeg
- [ ] Đã pull Docker images: `docker compose -f docker-compose.ghcr.yml pull`
- [ ] Đã khởi động hệ thống: `docker compose -f docker-compose.ghcr.yml up -d`
- [ ] Vision API trạng thái `healthy`
- [ ] Camera agents đang ghi hình
- [ ] HTTP Sender đang gửi dữ liệu
- [ ] Đã kiểm tra file outputs (JSON, CSV)

---

**Chúc bạn triển khai thành công! 🎉**

_Phiên bản: 1.0 | Ngày cập nhật: 08/12/2025_

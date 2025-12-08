# 🔧 XỬ LÝ SỰ CỐ THƯỜNG GẶP

## 📋 Mục lục
- [Vision API không khởi động](#vision-api-không-khởi-động)
- [Camera không kết nối](#camera-không-kết-nối)
- [HTTP Sender lỗi](#http-sender-lỗi)
- [Hệ thống chậm/lag](#hệ-thống-chậmlag)
- [Lỗi Out of Memory](#lỗi-out-of-memory)
- [Port conflict](#port-conflict)

---

## Vision API không khởi động

### Triệu chứng
```bash
$ docker compose -f docker-compose.ghcr.yml ps
NAME                STATUS
vision_api_server   Restarting
```

### Chẩn đoán
```bash
# Xem logs lỗi
docker logs vision_api_server 2>&1 | tail -50

# Kiểm tra healthcheck
docker inspect vision_api_server | grep -A 10 Health
```

### Nguyên nhân & Giải pháp

#### ❌ Lỗi: "Model not loaded"
```bash
# Kiểm tra file model tồn tại
ls -lh fish_feeding_cnnlstm_best.keras

# Nếu thiếu → Tải lại model từ gói cài đặt
```

#### ❌ Lỗi: "Port 8001 already in use"
```bash
# Tìm process đang dùng port 8001
sudo lsof -i :8001

# Giết process hoặc đổi port trong docker-compose.ghcr.yml
# ports:
#   - "8002:8001"  # Đổi từ 8001 sang 8002
```

#### ❌ Lỗi: "Cannot allocate memory"
```bash
# Kiểm tra RAM còn trống
free -h

# Giải pháp:
# 1. Tắt các ứng dụng khác
# 2. Thêm swap space
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

#### ❌ Lỗi: "ModuleNotFoundError"
```bash
# Pull lại image mới nhất
docker compose -f docker-compose.ghcr.yml pull vision_api_server
docker compose -f docker-compose.ghcr.yml up -d vision_api_server
```

---

## Camera không kết nối

### Triệu chứng
```bash
$ docker logs cam_agent_tank1
ERROR: Cannot connect to RTSP URL
Connection refused
```

### Chẩn đoán
```bash
# Test RTSP URL thủ công
ffmpeg -i "rtsp://user:pass@IP:554/stream1" -frames:v 1 test.jpg

# Ping camera
ping 192.168.1.100

# Telnet test port RTSP
telnet 192.168.1.100 554
```

### Nguyên nhân & Giải pháp

#### ❌ Sai IP hoặc port
```bash
# Kiểm tra lại IP camera
# Thử truy cập web interface: http://192.168.1.100

# Cập nhật .env với IP đúng
RTSP_URL_TANK1=rtsp://admin:pass@192.168.1.100:554/stream1
```

#### ❌ Sai username/password
```bash
# Test với credentials đúng
ffmpeg -i "rtsp://admin:NewPassword@192.168.1.100:554/stream1" -frames:v 1 test.jpg

# Nếu OK → Cập nhật .env
# Nếu vẫn lỗi → Reset password camera qua web interface
```

#### ❌ Camera tắt hoặc network issue
```bash
# Kiểm tra camera online
ping 192.168.1.100

# Kiểm tra firewall
sudo iptables -L | grep 554
sudo ufw status

# Nếu firewall block → Mở port
sudo ufw allow 554/tcp
```

#### ❌ Timeout kết nối
```bash
# Tăng timeout trong file .py
nano camagenttank1.py

# Tìm dòng:
# cap = cv2.VideoCapture(rtsp_url)

# Thay bằng:
# cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
# cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 10000)  # 10 giây timeout
```

#### ❌ RTSP URL format sai
```bash
# Format đúng cho các hãng phổ biến:

# Hikvision
rtsp://admin:pass@IP:554/Streaming/Channels/101

# Dahua  
rtsp://admin:pass@IP:554/cam/realmonitor?channel=1&subtype=0

# TP-Link
rtsp://admin:pass@IP:554/stream1

# Axis
rtsp://admin:pass@IP:554/axis-media/media.amp

# Foscam
rtsp://admin:pass@IP:554/videoMain
```

---

## HTTP Sender lỗi

### Triệu chứng
```bash
$ docker logs http_sender
ERROR: Failed to send data to http://your-server.com:8080/api/behavior
Connection refused / Timeout
```

### Chẩn đoán
```bash
# Test HTTP endpoint thủ công
curl -v http://your-server.com:8080/api/behavior

# Test với data mẫu
curl -X POST http://your-server.com:8080/api/behavior \
  -H "Content-Type: application/json" \
  -d '{"tank_id":"tank_1","behavior":"eating","confidence":0.95}'
```

### Nguyên nhân & Giải pháp

#### ❌ Server không tồn tại
```bash
# Ping server
ping your-server.com

# Check DNS
nslookup your-server.com

# Giải pháp: Dùng IP thay DNS
HTTP_TARGET_URL=http://192.168.1.200:8080/api/behavior
```

#### ❌ Firewall block
```bash
# Test từ Docker container
docker exec http_sender curl -v http://your-server.com:8080/api/behavior

# Nếu lỗi → Mở firewall trên server đích
# Server side:
sudo ufw allow 8080/tcp
```

#### ❌ SSL/TLS issue (nếu dùng HTTPS)
```bash
# Test không verify SSL
curl -k https://your-server.com:8443/api/behavior

# Nếu OK → Cập nhật code bỏ verify
# Trong sendhttp.py thêm: verify=False
```

#### ❌ API endpoint sai
```bash
# Kiểm tra API documentation của server
# Đảm bảo endpoint nhận POST request
# Đảm bảo Content-Type: application/json

# Test với các endpoint khác nhau
curl -X POST http://your-server.com:8080/behavior
curl -X POST http://your-server.com:8080/api/v1/behavior
```

---

## Hệ thống chậm/lag

### Triệu chứng
- CPU 100%
- Camera agents chậm xử lý
- Response time cao

### Chẩn đoán
```bash
# Kiểm tra resource usage
docker stats

# Kiểm tra disk I/O
iostat -x 1 10

# Kiểm tra network
iftop
```

### Giải pháp

#### 🔧 Giảm tần suất phân tích
```bash
# Trong .env
ANALYSIS_INTERVAL=60  # Tăng từ 30 lên 60 giây
VIDEO_DURATION=5      # Giảm từ 10 xuống 5 giây
```

#### 🔧 Giảm số camera đồng thời
```bash
# Chỉ chạy 1 bể trước
docker compose -f docker-compose.ghcr.yml stop cam_agent_tank2

# Hoặc tắt camera agents, chỉ test API
docker compose -f docker-compose.ghcr.yml stop cam_agent_tank1 cam_agent_tank2
```

#### 🔧 Tối ưu Docker
```bash
# Giới hạn RAM cho container
# Trong docker-compose.ghcr.yml thêm:
# services:
#   vision_api_server:
#     deploy:
#       resources:
#         limits:
#           memory: 4G
#           cpus: '2.0'
```

#### 🔧 Dọn dẹp hệ thống
```bash
# Xóa logs cũ
find logs/ -mtime +7 -delete

# Xóa uploads cũ
find uploads/ -mtime +1 -delete

# Prune Docker
docker system prune -a
```

---

## Lỗi Out of Memory

### Triệu chứng
```bash
$ docker logs vision_api_server
Killed (Exit code 137)
```

### Chẩn đoán
```bash
# Kiểm tra RAM
free -h

# Kiểm tra Docker memory
docker stats --no-stream

# Kiểm tra OOM killer logs
dmesg | grep -i "out of memory"
```

### Giải pháp

#### 🔧 Tăng swap space
```bash
# Tạo 4GB swap
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Permanent: Thêm vào /etc/fstab
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

#### 🔧 Giới hạn memory cho containers
```bash
# Trong docker-compose.ghcr.yml:
services:
  vision_api_server:
    deploy:
      resources:
        limits:
          memory: 3G
        reservations:
          memory: 2G
```

#### 🔧 Tắt services không cần thiết
```bash
# Chỉ chạy Vision API
docker compose -f docker-compose.ghcr.yml up -d vision_api_server

# Dừng camera agents tạm thời
docker compose -f docker-compose.ghcr.yml stop cam_agent_tank1 cam_agent_tank2
```

---

## Port conflict

### Triệu chứng
```bash
ERROR: Bind for 0.0.0.0:8001 failed: port is already allocated
```

### Chẩn đoán
```bash
# Tìm process đang dùng port 8001
sudo lsof -i :8001
# Hoặc
sudo netstat -tulpn | grep 8001
```

### Giải pháp

#### 🔧 Giết process cũ
```bash
# Tìm PID
sudo lsof -i :8001 | grep LISTEN

# Giết process
sudo kill -9 <PID>

# Khởi động lại
docker compose -f docker-compose.ghcr.yml up -d
```

#### 🔧 Đổi port trong docker-compose
```bash
# Edit docker-compose.ghcr.yml
nano docker-compose.ghcr.yml

# Tìm:
# ports:
#   - "8001:8001"

# Đổi thành:
# ports:
#   - "8002:8001"  # Port host:port container

# Cập nhật VISION_API_URL trong .env nếu cần
```

---

## 🆘 Khi mọi cách đều thất bại

### Reset hoàn toàn hệ thống
```bash
# Bước 1: Dừng và xóa tất cả
docker compose -f docker-compose.ghcr.yml down -v

# Bước 2: Xóa images cũ
docker rmi $(docker images | grep mobinet | awk '{print $3}')

# Bước 3: Prune toàn bộ
docker system prune -a --volumes

# Bước 4: Pull lại images mới
docker compose -f docker-compose.ghcr.yml pull

# Bước 5: Khởi động lại
docker compose -f docker-compose.ghcr.yml up -d
```

### Thu thập logs để báo lỗi
```bash
# Tạo file logs đầy đủ
docker compose -f docker-compose.ghcr.yml logs > full_logs.txt

# Thông tin hệ thống
docker version > system_info.txt
docker compose version >> system_info.txt
free -h >> system_info.txt
df -h >> system_info.txt

# Cấu hình
cp .env config_backup.env

# Gửi 3 files này cho support
```

---

## 📞 Liên hệ hỗ trợ

**Email:** support@mobinet.com  
**Hotline:** 1900-xxxx-xxx  
**GitHub Issues:** https://github.com/phucngvinuni/mobinet-ltsm/issues

**Chuẩn bị trước khi liên hệ:**
- [ ] File `full_logs.txt`
- [ ] File `system_info.txt`
- [ ] File `.env` (che password nhạy cảm)
- [ ] Mô tả chi tiết lỗi và các bước đã thử

---

_Cập nhật: 08/12/2025_

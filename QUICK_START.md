# 🚀 QUICK START - HƯỚNG DẪN NHANH

## Triển khai trong 5 phút - CHỈ CẦN DOCKER!

### 1️⃣ Kiểm tra yêu cầu
```bash
docker --version     # Cần >= 20.10
docker compose version  # Cần >= 2.0
```

### 2️⃣ Cấu hình
```bash
# File docker-compose.ghcr.yml đã có sẵn trong thư mục này
# Chỉ cần tạo file .env

# Tạo file .env
nano .env
```

**Paste vào file .env (thay IP/username/password camera):**
```env
RTSP_URL_TANK1=rtsp://admin:Admin123@192.168.1.100:554/stream1
RTSP_URL_TANK2=rtsp://admin:Admin123@192.168.1.101:554/stream1
TANK_ID_1=tank_1
TANK_ID_2=tank_2
VISION_API_URL=http://vision_api_server:8001
HTTP_TARGET_URL=http://your-server.com:8080/api/behavior
ANALYSIS_INTERVAL=30
VIDEO_DURATION=10
```

### 3️⃣ Tải images và khởi động
```bash
# Tải Docker images từ GitHub Container Registry
docker compose -f docker-compose.ghcr.yml pull

# Khởi động hệ thống
docker compose -f docker-compose.ghcr.yml up -d
```

### 4️⃣ Kiểm tra
```bash
# Xem trạng thái
docker compose -f docker-compose.ghcr.yml ps

# Test API
curl http://localhost:8001/health

# Xem logs
docker compose -f docker-compose.ghcr.yml logs -f
```

---

## ✅ Kết quả mong đợi

```
NAME                STATUS
vision_api_server   Up (healthy)  ✅
cam_agent_tank1     Up            ✅
cam_agent_tank2     Up            ✅
http_sender         Up            ✅
```

---

## 🔧 Các lệnh hữu ích

```bash
# Dừng hệ thống
docker compose -f docker-compose.ghcr.yml stop

# Khởi động lại
docker compose -f docker-compose.ghcr.yml restart

# Xem logs service cụ thể
docker logs vision_api_server
docker logs cam_agent_tank1

# Cập nhật phiên bản mới
docker compose -f docker-compose.ghcr.yml pull
docker compose -f docker-compose.ghcr.yml up -d
```

---

## ❓ Gặp vấn đề?

**Camera không kết nối được:**
```bash
# Test RTSP URL thủ công
ffmpeg -i "rtsp://user:pass@192.168.1.100:554/stream1" -frames:v 1 test.jpg
```

**Vision API không healthy:**
```bash
# Xem logs chi tiết
docker logs vision_api_server

# Restart service
docker compose -f docker-compose.ghcr.yml restart vision_api_server
```

**Cần reset hoàn toàn:**
```bash
docker compose -f docker-compose.ghcr.yml down
docker compose -f docker-compose.ghcr.yml up -d
```

---

📖 **Tài liệu chi tiết:** Xem file `HUONG_DAN_SU_DUNG.md`

🆘 **Hỗ trợ:** support@mobinet.com | Hotline: 1900-xxxx-xxx

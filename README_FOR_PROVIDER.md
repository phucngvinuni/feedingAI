# 📦 HƯỚNG DẪN GỬI GÓI CHO KHÁCH HÀNG

## Cách đóng gói và gửi

### Option 1: Gửi file nén (Khuyến nghị)
```bash
# Đóng gói thư mục CUSTOMER_PACKAGE
cd /home/student/Mobinetltsm
tar -czf mobinet-customer-package.tar.gz CUSTOMER_PACKAGE/

# Hoặc dùng zip
zip -r mobinet-customer-package.zip CUSTOMER_PACKAGE/
```

**Gửi file nén cho khách hàng qua:**
- Email (nếu < 25MB)
- Google Drive / Dropbox
- WeTransfer
- FTP server

**File trong gói bao gồm:**
- ✅ `docker-compose.ghcr.yml` - File cấu hình Docker
- ✅ `fish_feeding_cnnlstm_best.keras` - Model AI (bắt buộc)
- ✅ `QUICK_START.md` - Hướng dẫn nhanh 5 phút
- ✅ `HUONG_DAN_SU_DUNG.md` - Hướng dẫn chi tiết đầy đủ
- ✅ `TROUBLESHOOTING.md` - Xử lý sự cố
- ✅ `.env.example` - File cấu hình mẫu (tùy chọn)

### Option 2: Gửi riêng từng file
Nếu khách hàng chỉ cần tối thiểu:

**File bắt buộc (gửi 2 file này):**
1. `docker-compose.ghcr.yml` (2KB)
2. `fish_feeding_cnnlstm_best.keras` (~10MB - model AI)

**File hướng dẫn (gửi thêm):**
3. `QUICK_START.md`
4. `HUONG_DAN_SU_DUNG.md`

---

## Quy trình triển khai cho khách hàng

### 1. Trước khi gửi
- [ ] Đảm bảo Docker images đã push lên GHCR và ở chế độ Public
- [ ] Test pull images: `docker pull ghcr.io/phucngvinuni/mobinet-vision-api:latest`
- [ ] Test pull images: `docker pull ghcr.io/phucngvinuni/mobinet-client:latest`
- [ ] Kiểm tra file model: `ls -lh fish_feeding_cnnlstm_best.keras`

### 2. Gửi gói cho khách hàng
```
Tiêu đề email: [MobiNet] Gói Triển Khai Hệ Thống Phân Tích Hành Vi Cá

Kính gửi Quý khách hàng,

Đính kèm là gói triển khai hệ thống MobiNet - Phân tích hành vi cá thông minh.

📦 Nội dung gói:
- File nén: mobinet-customer-package.tar.gz (hoặc .zip)
- Hướng dẫn nhanh: Xem file QUICK_START.md (triển khai trong 5 phút)
- Hướng dẫn chi tiết: Xem file HUONG_DAN_SU_DUNG.md

🔑 Yêu cầu hệ thống:
- Docker >= 20.10
- Docker Compose >= 2.0
- RAM >= 8GB (khuyến nghị 16GB)
- Ổ cứng >= 20GB trống

🚀 Khởi động nhanh:
1. Giải nén file
2. Tạo file .env (xem hướng dẫn trong QUICK_START.md)
3. Chạy: docker compose -f docker-compose.ghcr.yml pull
4. Chạy: docker compose -f docker-compose.ghcr.yml up -d

📞 Hỗ trợ kỹ thuật:
- Email: support@mobinet.com
- Hotline: 1900-xxxx-xxx

Trân trọng,
MobiNet Team
```

### 3. Hỗ trợ khách hàng sau triển khai

**Câu hỏi thường gặp:**

Q: "Tôi không có file docker-compose.yml?"
A: File tên chính xác là `docker-compose.ghcr.yml`, nằm trong thư mục giải nén.

Q: "Làm sao để tải Docker images?"
A: Chạy lệnh: `docker compose -f docker-compose.ghcr.yml pull`
   Hệ thống tự động tải từ GitHub Container Registry.

Q: "Tôi cần tải gì khác không?"
A: KHÔNG. Chỉ cần Docker và file docker-compose.ghcr.yml. 
   Tất cả code Python, thư viện đã có SẴN trong Docker images.

Q: "Vision API không khởi động?"
A: Xem file TROUBLESHOOTING.md section "Vision API không khởi động"

Q: "Camera không kết nối?"
A: Kiểm tra RTSP URL trong file .env, xem TROUBLESHOOTING.md

---

## Kiểm tra images trên GHCR

```bash
# Kiểm tra images có public không
docker pull ghcr.io/phucngvinuni/mobinet-vision-api:latest
docker pull ghcr.io/phucngvinuni/mobinet-client:latest

# Nếu lỗi "not found" hoặc "unauthorized"
# → Vào GitHub > Packages > Set to Public

# Kiểm tra size
docker images | grep mobinet
# vision-api: ~3.16GB
# client: ~1.42GB
```

---

## Checklist trước khi gửi khách hàng

- [ ] Docker images đã push và public trên GHCR
- [ ] File `docker-compose.ghcr.yml` có image paths đúng
- [ ] File `fish_feeding_cnnlstm_best.keras` có trong gói
- [ ] File hướng dẫn đầy đủ (QUICK_START.md, HUONG_DAN_SU_DUNG.md, TROUBLESHOOTING.md)
- [ ] Test pull images thành công
- [ ] Test triển khai đầy đủ trên máy test

---

## Template .env gửi cho khách hàng

Tạo file `.env.example` để khách hàng dễ copy:

```env
# ========================================
# CAMERA CONFIGURATION
# ========================================
# Thay đổi IP, username, password phù hợp với camera của bạn
RTSP_URL_TANK1=rtsp://admin:password@192.168.1.100:554/stream1
RTSP_URL_TANK2=rtsp://admin:password@192.168.1.101:554/stream1

TANK_ID_1=tank_1
TANK_ID_2=tank_2

# ========================================
# API CONFIGURATION
# ========================================
# Không cần thay đổi nếu chạy trên cùng máy
VISION_API_URL=http://vision_api_server:8001

# Thay bằng URL server của bạn
HTTP_TARGET_URL=http://your-server.com:8080/api/behavior

# ========================================
# TIMING CONFIGURATION
# ========================================
# Thời gian giữa các lần phân tích (giây)
ANALYSIS_INTERVAL=30

# Độ dài video ghi lại (giây)
VIDEO_DURATION=10
```

---

## Cập nhật phiên bản mới

Khi có phiên bản mới:

```bash
# 1. Build và push images mới
docker build -f Dockerfile.api -t ghcr.io/phucngvinuni/mobinet-vision-api:v2.0 .
docker build -f Dockerfile.client -t ghcr.io/phucngvinuni/mobinet-client:v2.0 .
docker push ghcr.io/phucngvinuni/mobinet-vision-api:v2.0
docker push ghcr.io/phucngvinuni/mobinet-client:v2.0

# 2. Cập nhật docker-compose.ghcr.yml với tag mới
# image: ghcr.io/phucngvinuni/mobinet-vision-api:v2.0

# 3. Thông báo khách hàng:
```

**Email thông báo:**
```
Tiêu đề: [MobiNet] Phiên Bản Mới v2.0 - Cập Nhật

Kính gửi Quý khách hàng,

MobiNet v2.0 đã sẵn sàng với các cải tiến:
- Tăng độ chính xác mô hình AI
- Tối ưu hiệu năng
- Sửa lỗi ...

Cách cập nhật (2 phút):
1. Dừng hệ thống: docker compose -f docker-compose.ghcr.yml down
2. Tải phiên bản mới: docker compose -f docker-compose.ghcr.yml pull
3. Khởi động: docker compose -f docker-compose.ghcr.yml up -d

Hoặc tải docker-compose.ghcr.yml mới từ đính kèm.

Trân trọng,
MobiNet Team
```

---

_Tài liệu dành cho nhà cung cấp - Không gửi cho khách hàng_

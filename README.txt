╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║      🚀 MOBINET AI - CUSTOMER PACKAGE v3.0                   ║
║                                                              ║
║      Sử dụng GitHub Container Registry                       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

📅 Ngày: 07/12/2025
📦 Version: 3.0 - GHCR (GitHub Container Registry)
🎯 Mục đích: Khách hàng chỉ cần pull images và chạy

══════════════════════════════════════════════════════════════

📋 NỘI DUNG PACKAGE (13 files):

┌──────────────────────────────────────────────────────────┐
│ 📖 HƯỚNG DẪN (5 files)                                   │
├──────────────────────────────────────────────────────────┤
│ ⭐ README.txt                - Đọc file này đầu tiên!    │
│ ⭐ INSTALL_CUSTOMER.md       - Hướng dẫn cài đặt         │
│ ⭐ CONFIG_GUIDE.md           - Hướng dẫn cấu hình        │
│ ⭐ SCALING_GUIDE.md          - Mở rộng hệ thống (3+ bể)  │
│ ⭐ QUICK_START.txt           - Hướng dẫn nhanh           │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│ 🐳 DOCKER & CONFIG (3 files)                             │
├──────────────────────────────────────────────────────────┤
│ ⭐ docker-compose.ghcr.yml   - File chính để chạy        │
│ ⭐ .env.example              - File config mẫu           │
│ ⭐ validate_config.sh        - Script kiểm tra config    │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│ 🤖 MODEL & CODE (5 files)                                │
├──────────────────────────────────────────────────────────┤
│ ⭐ fish_feeding_cnnlstm_best.keras  - Model AI (15MB)    │
│    camagenttank1.py                  - Config bể 1       │
│    camagenttank2.py                  - Config bể 2       │
│    sendhttp.py                       - ThingsBoard       │
└──────────────────────────────────────────────────────────┘

══════════════════════════════════════════════════════════════

🚀 HƯỚNG DẪN SỬ DỤNG:

Bước 1: Đọc hướng dẫn
─────────────────────────────────────────────────────────────
$ cat INSTALL_CUSTOMER.md        # Hướng dẫn cài đặt
$ cat CONFIG_GUIDE.md            # Hướng dẫn cấu hình

Bước 2: Tạo file config
─────────────────────────────────────────────────────────────
$ cp .env.example .env
$ nano .env

Sửa các giá trị:
  • TANK1_RTSP_URL = URL camera bể 1
  • TANK2_RTSP_URL = URL camera bể 2
  • DEVICE_TOKEN_TANK1 = Token ThingsBoard bể 1
  • DEVICE_TOKEN_TANK2 = Token ThingsBoard bể 2

Bước 2.5: Validate cấu hình (Khuyến nghị)
─────────────────────────────────────────────────────────────
$ chmod +x validate_config.sh
$ ./validate_config.sh

Script này sẽ kiểm tra:
  ✓ File .env có tồn tại không
  ✓ Các biến cấu hình có đầy đủ không
  ✓ RTSP URL có đúng format không
  ✓ Device tokens có hợp lệ không
  ✓ GPU và Docker đã cài đặt chưa

Bước 3: Cài Docker & NVIDIA Toolkit (1 lần duy nhất)
─────────────────────────────────────────────────────────────
Xem chi tiết trong INSTALL_CUSTOMER.md

Bước 4: Pull Docker images
─────────────────────────────────────────────────────────────
$ docker-compose -f docker-compose.ghcr.yml pull

⏱️ Thời gian: 5-10 phút (tải images từ GitHub)

Bước 5: Khởi động hệ thống
─────────────────────────────────────────────────────────────
$ docker-compose -f docker-compose.ghcr.yml up -d

✅ Done! Không cần build gì cả!

══════════════════════════════════════════════════════════════

✨ ƯU ĐIỂM:

✅ Không cần build images (đã build sẵn)
✅ Không cần cài Python/Conda
✅ Không cần cài dependencies
✅ Chỉ cần: Docker + Pull + Run
✅ Cài 10 máy = Pull 10 lần (nhanh!)
✅ Không lo lỗi build
✅ Update dễ dàng: pull và restart

══════════════════════════════════════════════════════════════

📊 SO SÁNH:

Cách cũ (Build local):              Cách mới (Pull GHCR):
───────────────────────────────────────────────────────────
• Build images (10-15p)         →  • Pull images (5p)
• Có thể lỗi dependency         →  • Không lỗi
• Tốn disk (build cache)        →  • Tiết kiệm disk
• 10 máy = 10 lần build         →  • 10 máy = 10 lần pull

══════════════════════════════════════════════════════════════

🔄 QUẢN LÝ:

Khởi động:
$ docker-compose -f docker-compose.ghcr.yml up -d

Dừng:
$ docker-compose -f docker-compose.ghcr.yml down

Xem logs:
$ docker-compose -f docker-compose.ghcr.yml logs -f

Cập nhật (khi có version mới):
$ docker-compose -f docker-compose.ghcr.yml pull
$ docker-compose -f docker-compose.ghcr.yml up -d

══════════════════════════════════════════════════════════════

📞 HỖ TRỢ:

📧 Email: support@mobinet.vn
📱 Hotline: 0123-456-789
📖 Tài liệu: INSTALL_CUSTOMER.md

══════════════════════════════════════════════════════════════

🎉 PACKAGE SẴN SÀNG GỬI KHÁCH HÀNG!

Mobinet AI Team
Version 3.0 - GitHub Container Registry
07/12/2025

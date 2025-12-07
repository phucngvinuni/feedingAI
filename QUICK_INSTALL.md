# 🚀 HƯỚNG DẪN CÀI ĐẶT ĐƠN GIẢN - CHỈ 2 BƯỚC

> **Dành cho:** Người dùng cuối, không cần kiến thức kỹ thuật  
> **Thời gian:** 15-20 phút  
> **Phương pháp:** Docker

---

## ⚡ CHUẨN BỊ

### Bạn cần có:
- ✅ Máy tính với card màn hình NVIDIA (GTX 1060 trở lên)
- ✅ Hệ điều hành Ubuntu 20.04 hoặc 22.04
- ✅ Kết nối Internet
- ✅ File model: `fish_feeding_cnnlstm_best.keras`

---

## 🎯 BƯỚC 1: TẢI CODE

```bash
# Tải code từ GitHub
git clone https://github.com/your-repo/feedingAI.git
cd feedingAI

# Hoặc nếu đã có code, chỉ cần vào thư mục
cd /home/student/feedingAI
```

**Đảm bảo file model tồn tại:**
```bash
ls -lh fish_feeding_cnnlstm_best.keras
```
Nếu thấy file ~30-50MB = OK ✅

---

## 🎯 BƯỚC 2: CHẠY SCRIPT CÀI ĐẶT

### Chỉ cần 1 lệnh:

```bash
chmod +x install_and_run.sh
sudo ./install_and_run.sh
```

**Script này sẽ tự động:**
1. ✅ Kiểm tra GPU NVIDIA
2. ✅ Cài đặt NVIDIA Driver (nếu chưa có)
3. ✅ Cài đặt Docker
4. ✅ Cài đặt NVIDIA Container Toolkit
5. ✅ Build Docker images
6. ✅ Khởi động hệ thống

**⏱️ Thời gian:** 15-20 phút (tùy tốc độ mạng)

---

## ✅ HOÀN TẤT!

### Hệ thống đã chạy khi thấy:

```
╔═══════════════════════════════════════════════════════╗
║            ✅ CÀI ĐẶT HOÀN TẤT!                      ║
╚═══════════════════════════════════════════════════════╝

🎉 Hệ thống AI đang chạy và phát hiện hành vi cá!
```

### Kiểm tra hệ thống:

```bash
# Xem containers đang chạy
docker-compose ps

# Xem logs
docker-compose logs -f

# Kiểm tra API
curl http://localhost:8001/health
```

---

## 📊 XEM KẾT QUẢ

```bash
# Xem dữ liệu real-time bể 1
cat live_behavior_status_tank1.json

# Xem dữ liệu dự đoán
tail -f prediction_data_tank1.csv

# Giám sát GPU
watch -n 1 nvidia-smi
```

---

## 🔄 QUẢN LÝ HỆ THỐNG

### Dừng hệ thống:
```bash
docker-compose down
```

### Khởi động lại:
```bash
docker-compose up -d
```

### Xem logs:
```bash
docker-compose logs -f
```

### Khởi động lại một service:
```bash
docker-compose restart vision-api
```

---

## ❓ GẶP VẤN ĐỀ?

### ❌ Script báo cần khởi động lại máy:
```bash
sudo reboot
# Sau khi khởi động lại, chạy lại script
sudo ./install_and_run.sh
```

### ❌ GPU không hoạt động:
```bash
# Kiểm tra driver
nvidia-smi

# Nếu lỗi, chạy lại script
sudo ./install_and_run.sh
```

### ❌ Port 8001 đã được sử dụng:
```bash
# Tìm và tắt process
sudo lsof -i :8001
sudo kill -9 <PID>

# Khởi động lại
docker-compose up -d
```

### ❌ Không kết nối camera:
```bash
# Kiểm tra network
ping stream.icclab.site

# Kiểm tra URL trong file config
nano camagenttank1.py
# Tìm dòng RTSP_URL và sửa nếu cần
```

---

## 📞 HỖ TRỢ

- 📖 Tài liệu chi tiết: `DEPLOYMENT_GUIDE.md`
- 🐳 Docker guide: `DOCKER_QUICK_START.md`

---

## 💡 LƯU Ý

- ⚠️ **Lần đầu chạy**: Script sẽ cài đặt tất cả, mất ~15-20 phút
- ⚠️ **Lần sau**: Chỉ cần `docker-compose up -d` (tức thì)
- ⚠️ **Cần khởi động lại máy**: Nếu mới cài NVIDIA Driver
- ⚠️ **Đăng xuất/nhập lại**: Sau khi script chạy xong (để áp dụng docker group)

---

**🎉 Vậy là xong! Đơn giản nhỉ?**

**Ngày cập nhật:** 07/12/2025  
**Version:** 2.0 - Simplified for end users
